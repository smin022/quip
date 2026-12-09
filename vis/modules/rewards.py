"""rewards — era points, unit rate from measured payout, claim-deadline countdown,
claim-state filter (V2-1).

Unit rate derived from (measured payout AGLS / measured era-points) on our validator;
figures live in the internal audit ledger, not in this repo. Claim window = 84 eras
(era ~5.6h measured).

Claim-state source (order VIS-V0.2-2-V21-CLAIM-REGISTRY, measured 2026-12-09):
the five allow-listed RPC methods are used at exactly 8 production call sites
(health.py:13,15x2,18,21,26,54,58 + rewards.py:17) and cover only Session/Validators,
Staking/CurrentEra and Staking/ErasRewardPoints — none carries per-era claim state.
The measured Staking.Ledger blob (48 bytes, test_encoding vector) ends with an EMPTY
claimed-vec candidate while eras 103-105 payouts had already occurred, and the account
key shape is prefix + 96 hex (Blake2_128Concat), inexpressible under the ratified
READ_SCOPE map rule (prefix + exactly 8 hex). So the chain exposes no trustworthy
claim registry through the current guard; the era list lives in the internal ledger
(docs/BASELINE.md). V2-1 therefore filters against a LOCAL claim ledger
(era -> claim-confirmed time). No RPC method and no READ_SCOPE entry was added or
widened for this transaction.
"""
import json
import os

from .health import QUIPSTACY, _erp_for
from ..core import transport as T
from ..core.encoding import era_from_raw, storage_key

UNIT_RATE = 0.064576  # AGLS per era-point (measured 12-09, pool-constant assumption flagged)
ERAS_RETAINED = 84
HOURS_PER_ERA = 5.6

# Local claim ledger location (order section 2): explicit arg > env var > relative
# default file name.  No hardcoded absolute path; the default name is registered in
# .gitignore so a live ledger can never be committed by accident.
CLAIM_LEDGER_ENV = "QUIP_CLAIM_LEDGER"
CLAIM_LEDGER_DEFAULT = "claim_ledger.json"


def claim_ledger_path(explicit=None):
    """Ledger path resolution order: explicit arg, QUIP_CLAIM_LEDGER env, default name."""
    return explicit or os.environ.get(CLAIM_LEDGER_ENV) or CLAIM_LEDGER_DEFAULT


def load_claim_ledger(path=None):
    """Read the local claim ledger.  NEVER raises (order sections 2 and 3).

    The file holds ONLY era keys and claim-confirmed times — no amounts, era
    values, accounts or addresses.  Returns (status, claimed_eras):
      "ok"      valid non-empty JSON object; claimed_eras = frozenset of era ints
      "empty"   valid JSON object with zero entries — carries no knowledge
      "missing" file not present
      "corrupt" unreadable, not an object, or ANY entry malformed (non-ASCII-digit
                era key, non-string or blank time) — the whole file is distrusted

    "empty", "missing" and "corrupt" all degrade every era to UNKNOWN downstream:
    an unverifiable era is never counted as claimable (overstatement) and never
    silently zeroed (its estimate stays enumerated).
    """
    p = claim_ledger_path(path)
    try:
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return "missing", frozenset()
    except (OSError, ValueError, UnicodeDecodeError):
        # ValueError covers json.JSONDecodeError; OSError covers e.g. a directory
        # or unreadable file.  A broken ledger is an evidence state, not a crash.
        return "corrupt", frozenset()
    if not isinstance(data, dict):
        return "corrupt", frozenset()
    claimed = set()
    for era_key, confirmed_at in data.items():
        if not era_key.isascii() or not era_key.isdigit():
            return "corrupt", frozenset()
        if not isinstance(confirmed_at, str) or not confirmed_at.strip():
            return "corrupt", frozenset()
        claimed.add(int(era_key))
    if not claimed:
        return "empty", frozenset()
    return "ok", frozenset(claimed)


def classify_claim_state(era, ledger_status, claimed):
    """The single ledger verdict — (claim_state, claim_basis) for one era.

    Extracted verbatim from run()'s inline branch by VIS-V0.2-2B (defect A) so
    the alert expiry path calls this same code instead of a copy; semantics are
    unchanged (the 12 v0.2-2 regressions in test_rewards.py pin that).
    "ok" ledger decides claimed/unclaimed by membership.  Every other status
    (empty/missing/corrupt) decides NOTHING: the era stays UNKNOWN — never
    treated as claimed (no optimistic pass), never silently dropped.
    """
    if ledger_status == "ok":
        return ("claimed", "ledger") if era in claimed else ("unclaimed", "ledger")
    return "unknown", "unknown"


def run(host: str, lookback: int = 5, ledger_path: str = None) -> dict:
    ce = T.rpc(host, "state_getStorage", [storage_key("Staking", "CurrentEra")])
    cur = era_from_raw(ce)
    ledger_status, claimed = load_claim_ledger(ledger_path)
    out = {"current_era": cur, "unit_rate_agls_per_pt": UNIT_RATE,
           "claim_ledger": ledger_status, "eras": []}
    for era in range(max(0, cur - lookback), cur + 1):
        try:
            total, rows = _erp_for(host, era)
        except LookupError:
            out["eras"].append({"era": era, "state": "pruned/absent"})
            continue
        ours = [p for w, p in rows if w == QUIPSTACY]
        rank = (sorted(rows, key=lambda x: -x[1]).index((QUIPSTACY, ours[0])) + 1) if ours else None
        claim_state, claim_basis = classify_claim_state(era, ledger_status, claimed)
        out["eras"].append({
            "era": era,
            "network_total": total,
            "progress_pct": round(total / 72000 * 100, 1),
            "ours_pts": ours[0] if ours else 0,
            "rank": rank,
            "est_agls": round((ours[0] if ours else 0) * UNIT_RATE, 4),
            "claim_deadline_era": era + ERAS_RETAINED,
            "claim_days_left": round((era + ERAS_RETAINED - cur) * HOURS_PER_ERA / 24, 1) if era < cur else None,
            "claim_state": claim_state,
            "claim_basis": claim_basis,
        })
    payable = [e for e in out["eras"] if e.get("state", "ok") != "pruned/absent"
               and e.get("ours_pts", 0) > 0 and e["era"] < cur
               and e.get("claim_state") == "unclaimed"]
    out["claimable_now_agls_est"] = round(sum(e["est_agls"] for e in payable), 4)
    # UNKNOWN eras: enumerable candidates that the filter could not decide.  They are
    # listed apart from the claimable total — a separate column, never mixed with 0.
    unknown = [e for e in out["eras"] if e.get("claim_state") == "unknown"
               and e.get("state", "ok") != "pruned/absent"
               and e.get("ours_pts", 0) > 0 and e["era"] < cur]
    out["unknown_claim_eras"] = [{"era": e["era"], "est_agls": e["est_agls"]} for e in unknown]
    out["unknown_claim_agls_est"] = round(sum(e["est_agls"] for e in unknown), 4)
    expiring = min((e["claim_days_left"] for e in out["eras"] if e.get("claim_days_left")), default=None)
    out["min_claim_days_left"] = expiring
    watch = []
    if expiring is not None and expiring < 7:
        watch.append("claim window < 7d on some era")
    if ledger_status != "ok":
        watch.append(f"claim state unverified (ledger {ledger_status}): all eras UNKNOWN, "
                     f"see unknown_claim_eras — claimable total is NOT inflated")
    out["verdict"] = ("WATCH — " + "; ".join(watch)) if watch else "PASS"
    out["note"] = ("estimates assume constant pool+rate [ESTIMATE]; cadence rule: claim every "
                   "<=84 eras (~19.6d); claim filter: local ledger — no chain claim source (measured)")
    return out
