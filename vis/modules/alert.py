"""alert — exit-code/JSON alarm interface for external schedulers.

Consumes module verdicts; emits machine-readable status. Does NOT create or modify
automations (v0.1 boundary; existing aut_2540... monitor stays the on-chain watchdog).
"""


def evaluate(health, keys, rewards, traffic) -> dict:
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
    days = rewards.get("min_claim_days_left")
    if days is not None and days < 7:
        alarms.append(("ACTION", f"claim-window-expiring era in {days}d"))
    return {"level": "OK" if not alarms else max(a[0] for a in alarms), "alarms": alarms, "exit": 0 if not alarms else 1}
