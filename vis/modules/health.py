"""health — membership, authoring, sync, era progress. Verdict PASS/WATCH/FAIL."""
from ..core import transport as T
from ..core.encoding import (storage_key, account_storage_key, decode_session_validators,
                             era_from_raw)

QUIPSTACY = "1725486ac9f4422efd4e4e09bba38bacc768ce2fa134643da817cfcebf9d3cac"
OLD_5CAMMOM = "169c5c6afec847401cd05b854842421b08de47de444c0a74c1b1ff9500bc4992"
FULL_ERA_POINTS = 72000  # measured eras 103/105 totals


# state_getKeysPaged walk bounds for one era (order VIS-V0.2-3f section 2).  The
# measured chain carries 85 keys under this prefix, so one page answers and the
# ceiling never fires on today's chain; the bounds exist for the day it grows.
ERP_PAGE_SIZE = 100        # unchanged from v0.2-1: the production page request
ERP_PAGE_WALK_MAX = 20     # hard stop = 20 pages (2,000 keys) per era lookup


class ErpKeyAbsent(LookupError):
    """The prefix was walked to exhaustion and no key carries this era.

    A real absence verdict: the node returned a short final page, so every key under
    the prefix has been seen.
    """


class ErpKeyBeyondPagination(LookupError):
    """The page-walk ceiling was hit before the prefix was exhausted.

    NOT an absence verdict — the walk ran out of budget, so a key may still exist
    past page ERP_PAGE_WALK_MAX.  It subclasses LookupError because health.run and
    rewards.run already catch LookupError and must keep their v0.2-3 behavior with no
    change to either caller; what the operator gets instead is a different word in the
    note, so "we did not look far enough" stays distinguishable from "it is not
    there".  Splitting the two needs no new RPC and no wider page — the split lives in
    the message.
    """


def _erp_key_lookup(host, era, page_size=ERP_PAGE_SIZE, max_pages=ERP_PAGE_WALK_MAX):
    """Walk state_getKeysPaged pages until this era's key appears or the prefix ends.

    Returns (key, None) on a hit, (None, "absent") when a short page proves the prefix
    is exhausted, (None, "beyond_pagination") when max_pages is reached first.
    `start` advances to the last key of every full page.  Whether the node treats
    startKey as inclusive or exclusive is deliberately not assumed: pages arrive
    sorted, so the next page's last key is strictly greater than the start we asked
    for, and an inclusive node merely re-shows one boundary key that the next round
    skips past.  A page shorter than page_size is the only terminal signal; anything
    else is bounded by max_pages, which turns a pathological repeat into a capped walk
    instead of a hang.
    """
    prefix = storage_key("Staking", "ErasRewardPoints")
    tail = era.to_bytes(4, "little").hex()
    start = None
    for _ in range(max_pages):
        keys = T.rpc(host, "state_getKeysPaged", [prefix, page_size, start]) or []
        hit = next((k for k in keys if k.lower().endswith(tail)), None)
        if hit is not None:
            return hit, None
        if len(keys) < page_size:
            return None, "absent"
        start = keys[-1]
    return None, "beyond_pagination"


def run(host: str, container: str = "quip-validator") -> dict:
    r = {}
    hd = T.rpc(host, "chain_getHeader")
    r["best"] = int(hd["number"], 16)
    fh = T.rpc(host, "chain_getHeader", [T.rpc(host, "chain_getFinalizedHead")])
    r["finalized"] = int(fh["number"], 16)
    r["lag"] = r["best"] - r["finalized"]
    health = T.rpc(host, "system_health")
    r["peers"] = health.get("peers")
    r["syncing"] = health.get("isSyncing")
    sv = T.rpc(host, "state_getStorage", [storage_key("Session", "Validators")])
    vals = decode_session_validators(sv)
    r["session_validators"] = len(vals)
    r["member"] = QUIPSTACY in [v for v in vals]
    r["alice_present"] = OLD_5CAMMOM in vals
    ce = T.rpc(host, "state_getStorage", [storage_key("Staking", "CurrentEra")])
    r["era"] = era_from_raw(ce) if ce else None
    try:
        _, rows = _erp_for(host, r["era"])
        ours = [p for w, p in rows if w == QUIPSTACY]
        r["era_points_ours"] = ours[0] if ours else 0
        r["era_progress_pct"] = round(sum(p for _, p in rows) / FULL_ERA_POINTS * 100, 1)
        r["era_rank"] = sorted(rows, key=lambda x: -x[1]).index((QUIPSTACY, ours[0])) + 1 if ours else None
    except Exception as e:
        r["era_points_ours"] = None
        r["era_note"] = f"ERP decode: {e}"
    hits = T.ssh_run(host, f"docker logs {container} --since 15m 2>&1 | grep -c Prepared")
    r["authored_15m"] = int(hits or 0)
    st = T.ssh_run(host, f"docker inspect --format '{{{{.State.Status}}}} {{{{.RestartCount}}}}' {container}")
    parts = st.split()
    r["container"] = parts[0] if parts else "unknown"
    try:
        r["restarts"] = int(parts[1])
    except Exception:
        r["restarts"] = None
    r["verdict"] = _verdict(r)
    return r


def _erp_for(host, era):
    from ..core.encoding import decode_era_reward_points
    kk, stop = _erp_key_lookup(host, era)
    if kk is None:
        if stop == "beyond_pagination":
            raise ErpKeyBeyondPagination(
                f"era {era} ERP key beyond pagination cap "
                f"({ERP_PAGE_WALK_MAX} pages x {ERP_PAGE_SIZE} keys) — prefix not "
                f"exhausted, absence NOT established")
        raise ErpKeyAbsent(f"era {era} ERP key absent")
    v = T.rpc(host, "state_getStorage", [kk])
    if not v:
        raise LookupError(f"era {era} ERP value empty")
    return decode_era_reward_points(v)


def _verdict(r):
    if not r["member"] or r["container"] != "running":
        return "FAIL"
    if r["syncing"] or r["lag"] > 30 or r["peers"] < 5 or r.get("restarts"):
        return "WATCH"
    if r["authored_15m"] < 10:
        return "WATCH"
    return "PASS"
