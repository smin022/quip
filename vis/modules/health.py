"""health — membership, authoring, sync, era progress. Verdict PASS/WATCH/FAIL."""
from ..core import transport as T
from ..core.encoding import (storage_key, account_storage_key, decode_session_validators,
                             era_from_raw)

QUIPSTACY = "1725486ac9f4422efd4e4e09bba38bacc768ce2fa134643da817cfcebf9d3cac"
OLD_5CAMMOM = "169c5c6afec847401cd05b854842421b08de47de444c0a74c1b1ff9500bc4992"
FULL_ERA_POINTS = 72000  # measured eras 103/105 totals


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
    prefix = storage_key("Staking", "ErasRewardPoints")
    tail = era.to_bytes(4, "little").hex()
    keys = T.rpc(host, "state_getKeysPaged", [prefix, 100, None]) or []
    kk = next((k for k in keys if k.lower().endswith(tail)), None)
    if kk is None:
        raise LookupError(f"era {era} ERP key absent")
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
