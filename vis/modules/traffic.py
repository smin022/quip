"""traffic — real-usage KPI from OUR proposed blocks (unique vantage point).

Baseline 12-09 09:0x (490 blocks): empty(=2 inherent-only) 0%, mean ~3.9, batch spikes to 225.
"""
import re
from collections import Counter
from ..core import transport as T

BASE_INHERENTS = 2


def run(host: str, container: str = "quip-validator", tail: int = 8000) -> dict:
    log = T.ssh_run(host, f"docker logs {container} --tail {tail} 2>&1 | grep Prepared")
    rows = re.findall(r"Prepared block for proposing at (\d+) \(\d+ ms\).*?extrinsics_count: (\d+)", log)
    if not rows:
        return {"verdict": "WATCH", "note": "no proposing lines in window", "blocks_sampled": 0}
    counts = Counter(int(e) for _, e in rows)
    n = sum(counts.values())
    empties = sum(v for k, v in counts.items() if k <= BASE_INHERENTS)
    mean = sum(k * v for k, v in counts.items()) / n
    spikes = {k: v for k, v in counts.items() if k >= 50}
    return {
        "blocks_sampled": n,
        "empty_share_pct": round(empties / n * 100, 1),
        "mean_extrinsics": round(mean, 2),
        "max_extrinsics": max(counts),
        "batch_blocks_ge50": spikes,
        "est_tx_per_era": round(mean * 3360),  # blocks/era = 5.6h @6s ≈ 3,360 (measured)
        "verdict": "PASS" if empties / n < 0.10 else "WATCH — rising empty-block share",
        "baseline_1209": {"empty": 0.0, "mean": 3.9, "max": 225},
    }
