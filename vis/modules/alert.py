"""alert — exit-code/JSON alarm interface for external schedulers.

Consumes module verdicts; emits machine-readable status. Does NOT create or modify
automations (v0.1 boundary; existing aut_2540... monitor stays the on-chain watchdog).

Defect A (VIS-V0.2-2B): the expiry alarm consumed rewards.min_claim_days_left,
which is the raw countdown over ALL eras — eras the local claim ledger already
confirms as claimed still raised ACTION.  The expiry path now re-decides every
era through the SAME functions rewards.run() uses (load_claim_ledger +
classify_claim_state imported from .rewards — no copy of the ledger read, path
resolution, or verdict lives here; a second path is how this defect family
returns).  Claimed eras are excluded from candidates; unclaimed and UNKNOWN
eras stay.  An empty/missing/corrupt ledger decides nothing — nothing is
excluded and every candidate carries basis "unknown" (distrust, never an
optimistic pass).  The reduction is reported in claim_expiry (per-era basis +
excluded count); silent reduction is not allowed.
"""
from .rewards import classify_claim_state, load_claim_ledger


def claim_expiry(rewards, ledger_path=None) -> dict:
    """Expiry-alert candidates for this rewards verdict, filtered by claim state.

    Rows without a countdown (current era, pruned/absent) are not expiry
    candidates at all.  A present countdown of 0 IS kept (the raw rewards field
    skipped falsy days; suppressing a same-day expiry would be the optimistic
    direction this order forbids).
    """
    ledger_status, claimed = load_claim_ledger(ledger_path)
    candidates, excluded = [], []
    for row in rewards.get("eras") or []:
        era, days = row.get("era"), row.get("claim_days_left")
        if era is None or days is None:
            continue
        state, basis = classify_claim_state(era, ledger_status, claimed)
        entry = {"era": era, "days_left": days, "basis": basis}
        if state == "claimed":
            excluded.append(entry)
        else:
            candidates.append(entry)
    return {"ledger": ledger_status,
            "min_days_left": min((c["days_left"] for c in candidates), default=None),
            "candidates": candidates,
            "excluded_claimed": excluded,
            "excluded_count": len(excluded)}


def evaluate(health, keys, rewards, traffic, ledger_path=None) -> dict:
    alarms = []
    if not health.get("member"):
        alarms.append(("CRITICAL", "dropped-from-active-set"))
    if health.get("syncing"):
        alarms.append(("WARN", "node-syncing"))
    if health.get("peers", 99) < 5:
        alarms.append(("WARN", "peers<5"))
    if health.get("lag", 0) > 30:
        alarms.append(("WARN", f"finality-lag={health.get('lag')}"))
    if health.get("authored_15m", 1) == 0:
        alarms.append(("WARN", "no-authoring-15m"))
    if keys.get("rotation_required"):
        alarms.append(("CRITICAL", "restart-detected-re-rotate-keys"))
    expiry = claim_expiry(rewards, ledger_path)
    days = expiry["min_days_left"]
    if days is not None and days < 7:
        nearest = min(expiry["candidates"], key=lambda c: c["days_left"])
        alarms.append(("ACTION", f"claim-window-expiring era {nearest['era']} in {days}d [{nearest['basis']}]"))
    return {"level": "OK" if not alarms else max(a[0] for a in alarms), "alarms": alarms, "exit": 0 if not alarms else 1,
            "claim_expiry": expiry}
