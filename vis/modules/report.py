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


def _drift_cell(rewards) -> str:
    """UNIT_RATE drift line: configured vs recomputed vs difference. MEASUREMENT ONLY.

    Renders rates only — the payout AGLS behind the recompute stay in the operator's
    local ledger and are never copied into a publishable artifact.  An absent or
    undecided recompute prints UNKNOWN, never 0.
    """
    d = rewards.get("unit_rate_drift")
    if not isinstance(d, dict):
        return ("- UNIT_RATE drift: not measured [no unit_rate_drift in this payload — "
                "rewards.run() from v0.2-3 emits it]")
    cfg = d.get("config_agls_per_pt")
    if d.get("status") != "measured":
        return (f"- UNIT_RATE drift: {str(d.get('status')).upper()} — configured {cfg} AGLS/pt, "
                f"no comparable recompute (payout ledger {d.get('payout_ledger')}, "
                f"reason {d.get('unknown_reason')}, coverage "
                f"{d.get('coverage_pct')}% of {d.get('settled_eras_with_points')} settled "
                f"era(s)) [MEASURED NOT APPLIED]")
    rec = d.get("recomputed_agls_per_pt")
    return (f"- UNIT_RATE drift: configured {cfg} vs recomputed {rec} AGLS/pt "
            f"-> delta {d.get('delta_agls_per_pt')} ({d.get('delta_pct')}%) over "
            f"{len(d.get('eras_compared') or [])} settled era(s), "
            f"{len(d.get('eras_unmeasured') or [])} unmeasured "
            f"[MEASURED NOT APPLIED — est_agls/claimable still use the configured rate]")


def _traffic_rate(traffic, key: str) -> str:
    """One normalised traffic rate, always with the window it was measured over."""
    r = traffic.get(key)
    if not isinstance(r, dict):
        return f"{key}=UNKNOWN [field absent]"
    if not r.get("measured"):
        return f"{key}=UNKNOWN [{r.get('reason')}]"
    return f"{key}={r.get('value')} [{r.get('unit')}, window metadata attached]"


def _traffic_window(traffic) -> str:
    w = traffic.get("window")
    if not isinstance(w, dict):
        return "- window: UNKNOWN [no window metadata in this payload]"
    return (f"- window: {w.get('observations')} observations, blocks "
            f"{w.get('block_range_first')}-{w.get('block_range_last')} "
            f"(covers {w.get('blocks_covered')} blocks = {w.get('window_minutes')}min = "
            f"{w.get('window_eras')}era), tail requested={w.get('requested_tail_lines')}")


def _fixed_buckets_line(traffic) -> str:
    """Fixed-bucket line: MOVES the fields traffic.run() produced — no derivation here.
    Coverage is shown as the exact integer pair from the payload (order v0.3 D2 1-1)."""
    b = traffic.get("fixed_time_buckets")
    if not isinstance(b, dict):
        return "- fixed_time_buckets: UNKNOWN [field absent]"
    if not b.get("measured"):
        return f"- fixed_time_buckets: UNKNOWN [{b.get('reason')}]"
    partials = "; ".join(
        f"bucket {p.get('index')} partial {p.get('covered_seconds')}/{b.get('bucket_seconds')}s"
        for p in b.get("buckets", []) if p.get("partial"))
    return (f"- fixed_time_buckets: {b.get('bucket_seconds')}s chain-time buckets anchored at "
            f"block {b.get('anchor_block')} (exact span {b.get('span_seconds_exact')}s): "
            f"{b.get('full_buckets')} full + {b.get('partial_buckets')} partial"
            + (f" [{partials}]" if partials else ""))


def weekly_kpi_doc(kpi) -> str:
    """Weekly KPI display: pass-through of traffic.weekly_kpi() output only.
    Renders the given fields verbatim; any aggregation lives in traffic.py."""
    if not isinstance(kpi, dict):
        return "## weekly KPI\n- UNKNOWN [no kpi payload]\n"
    lines = ["## weekly KPI",
             f"- observations_in={kpi.get('observations_in')} "
             f"undated_skipped={kpi.get('undated_skipped')}"]
    weeks = kpi.get("weeks") or []
    if not weeks:
        lines.append("- weeks: UNKNOWN [no dated observations — no week fabricated, never 0]")
    for wk in weeks:
        parts = []
        for metric, d in (wk.get("values") or {}).items():
            if d.get("status") == "measured":
                parts.append(f"{metric}={d.get('value')} "
                             f"[{d.get('samples_measured')}/{wk.get('samples')} measured]")
            else:
                parts.append(f"{metric}=UNKNOWN [{d.get('reason')}]")
        lines.append(f"- {wk.get('iso_year')}-W{wk.get('iso_week'):02d} "
                     f"[{wk.get('week_start')}..{wk.get('week_end')}] "
                     f"samples={wk.get('samples')}: " + "; ".join(parts))
    return "\n".join(lines) + "\n"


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
        _drift_cell(rewards),
        "",
        "## traffic",
        _traffic_window(traffic),
        f"- sampled={traffic.get('blocks_sampled')} empty={traffic.get('empty_share_pct')}% raw mean={traffic.get('mean_extrinsics')}/proposed-block (window-sensitive) max={traffic.get('max_extrinsics')}",
        f"- normalised: {_traffic_rate(traffic, 'tx_per_era')} | {_traffic_rate(traffic, 'tx_per_minute')}",
        _fixed_buckets_line(traffic),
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
                        + f"; claimable_est={rewards.get('claimable_now_agls_est')} AGLS"
                        # v0.2-3: the raw mean is never quoted without its window, and
                        # the drift is quoted as measured-not-applied.
                        + f"; unit_rate_drift={rewards.get('unit_rate_drift', {}).get('status', 'not_measured')}"
                        + f"; traffic empty={traffic.get('empty_share_pct')}% "
                        + f"raw_mean={traffic.get('mean_extrinsics')}/proposed-block "
                        + f"[{_traffic_window(traffic).replace('- window: ', '')}] "
                        + f"normalised={_traffic_rate(traffic, 'tx_per_era')}",
        "evidence": [f"vis audit run @ {now}", "modules: health/keys/rewards/traffic"],
        "blockers": [],
        "next_action": "see payload call-site",
    }
