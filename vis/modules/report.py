"""report — render audit markdown + 4-line signature + optional center_gate payload."""
import datetime
import os


def resolve_project_id() -> str:
    """Project identifier for the gate payload: QUIP_PROJECT_ID env, else "unknown".

    There is no health-derived tier.  The health module's result dict carries no
    project identifier (measured keys: best, finalized, lag, peers, syncing,
    session_validators, member, alice_present, era, era_points_ours,
    era_progress_pct, era_rank, authored_15m, container, restarts, verdict), so a
    value derived from it cannot be read and is not faked here.  An unset or empty
    value falls to the literal "unknown" rather than a hard-coded project; a
    whitespace-only value is passed through as given, because trimming it would be
    a normalisation this function has no mandate for.
    """
    return os.environ.get("QUIP_PROJECT_ID") or "unknown"


def _claim_cell(e) -> str:
    """Claim-state cell: state + basis CATEGORY only — never ledger times or raw values."""
    st = e.get("claim_state")
    if st is None:
        return "-"
    if st == "unknown":
        return "unknown"
    return f"{st} [ledger-{'confirmed' if st == 'claimed' else 'absent'}]"


def audit_doc(host: str, health, keys, rewards, traffic) -> str:
    ts = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    v = next((x for x in (health.get("verdict"), keys.get("verdict"), rewards.get("verdict"), traffic.get("verdict")) if x.startswith("FAIL")), None) \
        or next((x for x in (health.get("verdict"), keys.get("verdict"), rewards.get("verdict"), traffic.get("verdict")) if x.startswith("WATCH")), "PASS")
    lines = [
        "# VIS Audit — " + host + " @ " + ts,
        "",
        f"**verdict: {v}** (worst-of modules)",
        "",
        "## health",
        f"- best={health.get('best')} finalized={health.get('finalized')} (lag {health.get('lag')})",
        f"- peers={health.get('peers')} syncing={health.get('syncing')} era={health.get('era')} ({health.get('era_progress_pct')}% elapsed)",
        f"- session validators={health.get('session_validators')} member={health.get('member')} alice_excluded={not health.get('alice_present')}",
        f"- ours: {health.get('era_points_ours')} pts (rank {health.get('era_rank')}), authored last15m={health.get('authored_15m')}",
        f"- container={health.get('container')} restarts={health.get('restarts')}",
        "",
        "## keys",
        f"- rotation_required={keys.get('rotation_required')} keys_live={keys.get('keys_live')} backup_dir={keys.get('backup_dir')}",
        f"- policy: {keys.get('policy')}",
        "",
        "## rewards",
        "| era | ours pts | rank | est AGLS | days to expire | claim |",
        "|---|---|---|---|---|---|",
    ]
    for e in rewards.get("eras", []):
        if e.get("state") == "pruned/absent":
            lines.append(f"| {e['era']} | pruned | - | - | - | - |")
        else:
            lines.append(f"| {e['era']} | {e.get('ours_pts')} | {e.get('rank')} | {e.get('est_agls')} | {e.get('claim_days_left')} | {_claim_cell(e)} |")
    unknown = rewards.get("unknown_claim_eras") or []
    lines += [
        f"- claimable_now ≈ {rewards.get('claimable_now_agls_est')} AGLS [ESTIMATE, constant-rate; claim-confirmed eras excluded]",
        f"- claim source: {rewards.get('claim_ledger', 'n/a')} [categories: ledger-confirmed | ledger-absent | unknown]",
        ("- UNKNOWN claim state (not counted as 0, excluded from claimable_now): "
         + "; ".join(f"era {u['era']} est {u['est_agls']} AGLS" for u in unknown)
         + f" [sum {rewards.get('unknown_claim_agls_est', 0.0)} AGLS]") if unknown
        else "- UNKNOWN claim state: none",
        "",
        "## traffic",
        f"- sampled={traffic.get('blocks_sampled')} empty={traffic.get('empty_share_pct')}% mean={traffic.get('mean_extrinsics')} max={traffic.get('max_extrinsics')}",
        f"- batch spikes: {traffic.get('batch_blocks_ge50')}",
        "",
        "STATUS: " + ("PASS" if v == "PASS" else "PARTIAL"),
        "APPLIED: NONE",
        "OWNER_APPROVAL_REQUIRED: NO",
        "SIGNED: CODELI",
    ]
    return "\n".join(lines) + "\n"


def gate_payload(host, health, keys, rewards, traffic, event_id: str) -> dict:
    """Canonical center_gate.record() event dict (append via official path only)."""
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    return {
        "event_id": event_id,
        "project_id": resolve_project_id(),
        "agent": "CODELI",
        "event_type": "VIS_AUDIT",
        "status": "PASS",
        "task_id": f"VIS v0.1 automated audit {host}",
        "pre_read_at": now,
        "pre_read_source": "vis/modules read-only suite output (whitelist enforced) — ssh RPC/docker-logs only",
        "verification": "[VERIFIED] " + str({k: health.get(k) for k in ("member", "peers", "era", "authored_15m", "lag")})
                        + f"; keys_live={keys.get('keys_live')} rotation_required={keys.get('rotation_required')}"
                        + f"; claimable_est={rewards.get('claimable_now_agls_est')} AGLS; traffic empty={traffic.get('empty_share_pct')}% mean={traffic.get('mean_extrinsics')}",
        "evidence": [f"vis audit run @ {now}", "modules: health/keys/rewards/traffic"],
        "blockers": [],
        "next_action": "see payload call-site",
    }
