"""rewards — era points, unit rate from measured payout, claim-deadline countdown.

Unit rate derived from (measured payout AGLS / measured era-points) on our validator;
figures live in the internal audit ledger, not in this repo. Claim window = 84 eras
(era ~5.6h measured).
"""
from .health import QUIPSTACY, _erp_for
from ..core import transport as T
from ..core.encoding import era_from_raw, storage_key

UNIT_RATE = 0.064576  # AGLS per era-point (measured 12-09, pool-constant assumption flagged)
ERAS_RETAINED = 84
HOURS_PER_ERA = 5.6


def run(host: str, lookback: int = 5) -> dict:
    ce = T.rpc(host, "state_getStorage", [storage_key("Staking", "CurrentEra")])
    cur = era_from_raw(ce)
    out = {"current_era": cur, "unit_rate_agls_per_pt": UNIT_RATE, "eras": []}
    for era in range(max(0, cur - lookback), cur + 1):
        try:
            total, rows = _erp_for(host, era)
        except LookupError:
            out["eras"].append({"era": era, "state": "pruned/absent"})
            continue
        ours = [p for w, p in rows if w == QUIPSTACY]
        rank = (sorted(rows, key=lambda x: -x[1]).index((QUIPSTACY, ours[0])) + 1) if ours else None
        out["eras"].append({
            "era": era,
            "network_total": total,
            "progress_pct": round(total / 72000 * 100, 1),
            "ours_pts": ours[0] if ours else 0,
            "rank": rank,
            "est_agls": round((ours[0] if ours else 0) * UNIT_RATE, 4),
            "claim_deadline_era": era + ERAS_RETAINED,
            "claim_days_left": round((era + ERAS_RETAINED - cur) * HOURS_PER_ERA / 24, 1) if era < cur else None,
        })
    payable = [e for e in out["eras"] if e.get("state", "ok") != "pruned/absent" and e.get("ours_pts", 0) > 0 and e["era"] < cur]
    out["claimable_now_agls_est"] = round(sum(e["est_agls"] for e in payable), 4)
    expiring = min((e["claim_days_left"] for e in out["eras"] if e.get("claim_days_left")), default=None)
    out["min_claim_days_left"] = expiring
    out["verdict"] = ("WATCH — claim window < 7d on some era" if (expiring is not None and expiring < 7)
                      else "PASS")
    out["note"] = "estimates assume constant pool+rate [ESTIMATE]; cadence rule: claim every <=84 eras (~19.6d)"
    return out
