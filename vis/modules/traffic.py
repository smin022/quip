"""traffic — real-usage KPI from OUR proposed blocks (unique vantage point).

Baseline 12-09 09:0x (490 blocks): empty(=2 inherent-only) 0%, mean ~3.9, batch spikes to 225.
LIVE 12-09 12:44 (457 blocks): mean 8.56 — same network, ~3.5h apart.

WINDOW NORMALISATION (order VIS-V0.2-3 section 2)

`mean_extrinsics` answers "what did a block WE authored carry?" and it moves with
whichever slice of the log --tail happens to cover: 3.9 and 8.49/8.56 are the same
network measured in two windows on one day.  A figure that changes with the sample
size is not comparable between runs, so the headline is now a rate normalised per
era (and per minute) of CHAIN TIME, dividing by the measured window rather than by
the observation count.

Every rate travels with its window: window length, observation count and block
range.  A normalised number is never emitted alone (order section 2).

No new read path.  The already-whitelisted command's own log line carries the block
height ("Prepared block for proposing at <n>"), so the window is derived from the
observed height span at the measured ~6s cadence — no shell pattern is added and
transport.py stays byte-identical to its pin.

UNKNOWN, never 0.  Too few observations, a window that covers no chain time, or a
window too short to extrapolate each produce a None-valued rate plus its reason: an
unmeasured throughput must not read as a quiet network.

FIXED-TIME BUCKETS (order CODELI-QUIP-V03-D2 section 1-1)

The window rates answer "per era/minute of THIS sample's span".  `fixed_time_buckets`
adds the second comparability axis: the observed span is cut into constant-length
chain-time buckets (BUCKET_SECONDS), so a 490-block tail and a 1,300-block tail report
the same bucket index as the same 3,600 seconds of chain time and their full-bucket
figures can be compared directly.

Bucket boundaries are derived from the EXACT second span of the observed block-height
range -- (height - anchor) * SECONDS_PER_BLOCK, all integers -- never from the rounded
display fields window_minutes/window_eras (the v0.2-3 off-by-one recurrence this rule
exists to prevent).  A boundary bucket the span does not fill is labelled partial and
carries its exact coverage pair (covered_seconds, bucket_seconds); it is flagged
comparable=False and is never extrapolated to a full-bucket equivalent, because an
aggregate projected over partial coverage is not a rate.

WEEKLY KPI (order section 1-2)

`weekly_kpi` aggregates a SERIES of run() outputs (or any observation dicts carrying a
`collected_at` stamp) into the minimal weekly form: ISO week identifier with explicit
start/end dates, per-metric values, sample counts, and UNKNOWN (None + reason) wherever
a week holds no measured sample of a metric -- never a 0 substituted for absence.
Values are never hard-coded here; every figure is derived from the input series.
"""
import re
from collections import Counter
from datetime import date, datetime
from ..core import transport as T

BASE_INHERENTS = 2
# Measured cadence: era ~5.6h, ~3,360 blocks/era -> ~6s per block (docs/BASELINE.md).
SECONDS_PER_BLOCK = 6
BLOCKS_PER_ERA = 3360
ERA_SECONDS = BLOCKS_PER_ERA * SECONDS_PER_BLOCK

# Fixed chain-time bucket width for the second normalisation axis (1h at ~6s blocks).
BUCKET_SECONDS = 3600

# Metrics the weekly KPI aggregates; run() emits each of them, possibly UNKNOWN.
KPI_METRICS = ("empty_share_pct", "tx_per_minute", "tx_per_era")

# Extrapolation floors.  Below these the window cannot support a per-era rate and the
# answer is UNKNOWN: one block's count projected onto 5.6h is noise presented as data.
MIN_SAMPLES_FOR_RATE = 2
MIN_WINDOW_BLOCKS = 60  # 60 blocks = 6 min at the measured cadence


def _unknown_rate(reason, observations, window):
    """A rate we could not measure: value None + the reason, never a fabricated 0."""
    return {"value": None, "unit": None, "measured": False, "reason": reason,
            "observations": observations,
            "window_blocks": window["blocks_covered"],
            "block_range": [window["block_range_first"], window["block_range_last"]]}


def _fixed_time_buckets(rows, first_height, blocks_covered, unknown_reason=None):
    """Cut the observed span into BUCKET_SECONDS chain-time buckets anchored at the
    first observed block.  Boundaries come from the exact second span (integer
    heights x SECONDS_PER_BLOCK), not from any rounded display field."""
    if unknown_reason is not None:
        return {"bucket_seconds": BUCKET_SECONDS, "anchor_block": None,
                "span_seconds_exact": None, "buckets": [],
                "full_buckets": 0, "partial_buckets": 0,
                "measured": False, "reason": unknown_reason}
    # Denominator axis: exact seconds.  Bucket of a row = ((h - anchor) * 6) // 3600;
    # span end = blocks_covered * 6.  All integer arithmetic from block heights.
    span_s = blocks_covered * SECONDS_PER_BLOCK
    per_bucket = {}
    for height, extrinsics in rows:
        idx = ((int(height) - first_height) * SECONDS_PER_BLOCK) // BUCKET_SECONDS
        obs, tx = per_bucket.get(idx, (0, 0))
        per_bucket[idx] = (obs + 1, tx + int(extrinsics))
    num_buckets = -(-span_s // BUCKET_SECONDS)  # ceil, integer
    buckets = []
    for b in range(num_buckets):
        start_s = b * BUCKET_SECONDS
        end_s = (b + 1) * BUCKET_SECONDS
        covered_s = min(end_s, span_s) - start_s
        obs, tx = per_bucket.get(b, (0, 0))
        buckets.append({"index": b, "start_s": start_s, "end_s": end_s,
                        "covered_seconds": covered_s,
                        "partial": covered_s < BUCKET_SECONDS,
                        "comparable": covered_s == BUCKET_SECONDS,
                        "observations": obs, "extrinsics": tx})
    return {"bucket_seconds": BUCKET_SECONDS, "anchor_block": first_height,
            "span_seconds_exact": span_s, "buckets": buckets,
            "full_buckets": sum(1 for b in buckets if b["comparable"]),
            "partial_buckets": sum(1 for b in buckets if b["partial"]),
            "measured": True}


def _collect_time(value):
    """Parse a collected_at stamp (ISO string or datetime); anything unusable is
    None so the observation is counted as undated, never placed in a fabricated week."""
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return None


def _metric_value(obs, metric):
    """One KPI metric out of an observation: numeric value or None (UNKNOWN).
    Rate dicts ({value, measured, ...}) contribute their value; a None value -- the
    existing UNKNOWN convention -- contributes None, never 0."""
    raw = obs.get(metric)
    if isinstance(raw, dict):
        raw = raw.get("value")
    return raw if isinstance(raw, (int, float)) else None


def weekly_kpi(observations):
    """Minimal weekly KPI over a series of observations (run() dicts augmented with a
    collected_at stamp).  Week identity is the ISO week plus explicit Monday/Sunday
    bounds; every metric carries its sample counts; a week with no measured sample of
    a metric is UNKNOWN (None + reason), never 0.  Pure derivation from the input --
    no reads, no new storage keys."""
    observations = list(observations or [])
    weeks = {}
    undated = 0
    for obs in observations:
        ts = _collect_time(obs.get("collected_at"))
        if ts is None:
            undated += 1
            continue
        iso = ts.isocalendar()
        weeks.setdefault((iso[0], iso[1]), []).append(obs)
    out_weeks = []
    for (iso_year, iso_week) in sorted(weeks):
        samples = weeks[(iso_year, iso_week)]
        values = {}
        for metric in KPI_METRICS:
            vals = [_metric_value(s, metric) for s in samples]
            measured = [v for v in vals if v is not None]
            if measured:
                values[metric] = {"status": "measured",
                                  "value": round(sum(measured) / len(measured), 2),
                                  "samples_measured": len(measured),
                                  "samples_unknown": len(vals) - len(measured),
                                  "reason": None}
            else:
                values[metric] = {"status": "unknown", "value": None,
                                  "samples_measured": 0,
                                  "samples_unknown": len(vals),
                                  "reason": "no_measured_samples_in_week"}
        out_weeks.append({"iso_year": iso_year, "iso_week": iso_week,
                          "week_start": date.fromisocalendar(iso_year, iso_week, 1).isoformat(),
                          "week_end": date.fromisocalendar(iso_year, iso_week, 7).isoformat(),
                          "samples": len(samples), "values": values})
    return {"weeks": out_weeks, "observations_in": len(observations),
            "undated_skipped": undated,
            "unknown_convention": "UNKNOWN is None + reason, never a 0 substitute"}


def run(host: str, container: str = "quip-validator", tail: int = 8000) -> dict:
    log = T.ssh_run(host, f"docker logs {container} --tail {tail} 2>&1 | grep Prepared")
    rows = re.findall(r"Prepared block for proposing at (\d+) \(\d+ ms\).*?extrinsics_count: (\d+)", log)
    heights = [int(h) for h, _ in rows]

    window = {
        "requested_tail_lines": tail,
        "observations": len(rows),
        "block_range_first": min(heights) if heights else None,
        "block_range_last": max(heights) if heights else None,
        "blocks_covered": (max(heights) - min(heights) + 1) if heights else 0,
        "distinct_blocks": len(set(heights)),
    }
    window["window_seconds"] = window["blocks_covered"] * SECONDS_PER_BLOCK
    window["window_minutes"] = round(window["window_seconds"] / 60, 1)
    window["window_eras"] = round(window["window_seconds"] / ERA_SECONDS, 4)

    if not rows:
        out = {"verdict": "WATCH", "note": "no proposing lines in window",
               "blocks_sampled": 0, "window": window,
               "empty_share_pct": None, "mean_extrinsics": None,
               "max_extrinsics": None, "batch_blocks_ge50": {},
               "total_extrinsics": 0}
        out["tx_per_era"] = _unknown_rate("no_proposing_lines_in_window", 0, window)
        out["tx_per_minute"] = _unknown_rate("no_proposing_lines_in_window", 0, window)
        out["fixed_time_buckets"] = _fixed_time_buckets(
            [], None, 0, unknown_reason="no_proposing_lines_in_window")
        out["window_note"] = "window UNKNOWN — no observation bounds it"
        return out

    counts = Counter(int(e) for _, e in rows)
    n = sum(counts.values())
    empties = sum(v for k, v in counts.items() if k <= BASE_INHERENTS)
    total_tx = sum(k * v for k, v in counts.items())

    out = {
        "blocks_sampled": n,
        "empty_share_pct": round(empties / n * 100, 1),
        "mean_extrinsics": round(total_tx / n, 2),
        "max_extrinsics": max(counts),
        "batch_blocks_ge50": {k: v for k, v in counts.items() if k >= 50},
        "window": window,
        "total_extrinsics": total_tx,
    }

    short = ("insufficient_samples" if n < MIN_SAMPLES_FOR_RATE else
             "window_below_extrapolation_floor" if window["blocks_covered"] < MIN_WINDOW_BLOCKS else
             None)
    if short:
        out["tx_per_era"] = _unknown_rate(short, n, window)
        out["tx_per_minute"] = _unknown_rate(short, n, window)
    else:
        rng = [window["block_range_first"], window["block_range_last"]]
        # Rates are derived from the exact second-span, never from the rounded
        # window_eras/window_minutes display fields: dividing by a pre-rounded
        # divisor injects an off-by-one into the headline figure (measured
        # 13,443 vs 13,442 for the same density over two window lengths).
        sec_span = window["blocks_covered"] * SECONDS_PER_BLOCK
        out["tx_per_era"] = {
            "value": round(total_tx * ERA_SECONDS / sec_span),
            "unit": "extrinsics per era (~5.6h)", "measured": True,
            "observations": n, "window_blocks": window["blocks_covered"],
            "window_eras": window["window_eras"], "block_range": rng,
        }
        out["tx_per_minute"] = {
            "value": round(total_tx * 60 / sec_span, 2),
            "unit": "extrinsics per minute", "measured": True,
            "observations": n, "window_blocks": window["blocks_covered"],
            "window_minutes": window["window_minutes"], "block_range": rng,
        }
    out["fixed_time_buckets"] = _fixed_time_buckets(
        rows, window["block_range_first"], window["blocks_covered"])
    out["verdict"] = "PASS" if empties / n < 0.10 else "WATCH — rising empty-block share"
    out["baseline_1209"] = {"empty": 0.0, "mean": 3.9, "max": 225}
    out["window_note"] = (
        f"raw mean_extrinsics={out['mean_extrinsics']} is per PROPOSED block over "
        f"blocks_covered={window['blocks_covered']} (blocks {window['block_range_first']}-"
        f"{window['block_range_last']}, {window['window_minutes']}min="
        f"{window['window_eras']}era); it moves with --tail. "
        f"tx_per_era/tx_per_minute are the window-normalised comparables")
    return out
