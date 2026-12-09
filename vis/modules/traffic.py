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
"""
import re
from collections import Counter
from ..core import transport as T

BASE_INHERENTS = 2
# Measured cadence: era ~5.6h, ~3,360 blocks/era -> ~6s per block (docs/BASELINE.md).
SECONDS_PER_BLOCK = 6
BLOCKS_PER_ERA = 3360
ERA_SECONDS = BLOCKS_PER_ERA * SECONDS_PER_BLOCK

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
    out["verdict"] = "PASS" if empties / n < 0.10 else "WATCH — rising empty-block share"
    out["baseline_1209"] = {"empty": 0.0, "mean": 3.9, "max": 225}
    out["window_note"] = (
        f"raw mean_extrinsics={out['mean_extrinsics']} is per PROPOSED block over "
        f"blocks_covered={window['blocks_covered']} (blocks {window['block_range_first']}-"
        f"{window['block_range_last']}, {window['window_minutes']}min="
        f"{window['window_eras']}era); it moves with --tail. "
        f"tx_per_era/tx_per_minute are the window-normalised comparables")
    return out
