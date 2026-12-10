"""VIS-V0.2-3 range 2: traffic window-normalisation regressions.

The raw mean is per PROPOSED block, so it moves with whichever slice --tail covers
(measured 3.9 at 490 blocks vs 8.49/8.56 at 457 blocks, same network, one day).
These pins prove:

* the normalised per-era and per-minute rates are COMPARABLE: the same traffic
  density measured over two different window lengths yields the same normalised
  rate, while the raw mean and the sample count differ (order section 2);
* every normalised figure carries its window: length, observation count and block
  range — a bare normalised number is a failure here, asserted by exact key set;
* insufficient data is UNKNOWN with a reason, never 0 and never a plausible rate;
* the read is unchanged: the shell string is still the one transport.py already
  whitelists, so no new pattern was added and transport.py stays at its pin.

Also pins the range-2 correspondence the order asked to be LISTED ONLY (no alert.py
edit): alert.evaluate() takes `traffic` and reads none of it, so no alert threshold
is bound to the old raw mean.  stdlib unittest only.
"""
import unittest
from unittest import mock

from vis.modules import alert, report, traffic

# Measured cadence constants (docs/BASELINE.md): 5.6h era, ~3,360 blocks, ~6s block.
BLOCKS_PER_ERA = traffic.BLOCKS_PER_ERA


def _log(first, count, density_fn, step=1):
    """Synthetic `Prepared block` lines: heights first..first+count*step, given density."""
    return "\n".join(
        "Prepared block for proposing at %d (120 ms) thread: ... extrinsics_count: %d"
        % (first + i * step, density_fn(i))
        for i in range(count))


def _traffic(log_text, tail=8000):
    with mock.patch.object(traffic.T, "ssh_run", lambda host, cmd, **kw: log_text):
        return traffic.run("test-host", tail=tail)


class TestNormalisedIsComparableAcrossWindows(unittest.TestCase):
    def test_same_density_different_window_lengths_agree(self):
        # Constant 4 extrinsics per authored block.  A 490-block window and an
        # 8.000-line tail over 1,200 blocks are different SAMPLES of the same
        # density: the normalised rates must agree, the raw sample counts differ.
        short = _log(1000, 490, lambda i: 4)
        long_ = _log(1000, 1200, lambda i: 4)
        a, b = _traffic(short, tail=2000), _traffic(long_, tail=8000)
        self.assertEqual(a["tx_per_era"]["value"], b["tx_per_era"]["value"])
        self.assertEqual(a["tx_per_minute"]["value"], b["tx_per_minute"]["value"])
        self.assertEqual(a["mean_extrinsics"], b["mean_extrinsics"])
        # the windows themselves are NOT equal — that is the point of normalising
        self.assertNotEqual(a["blocks_sampled"], b["blocks_sampled"])
        self.assertNotEqual(a["window"]["blocks_covered"], b["window"]["blocks_covered"])
        self.assertNotEqual(a["window"]["window_eras"], b["window"]["window_eras"])

    def test_gapped_authoring_lowers_per_minute_not_per_block_mean(self):
        # 3.9 vs 8.49 is a DENSITY difference, not a sample-size artifact: a sparse
        # authoring window must normalise lower per minute even when every block we
        # did author is identical, which is what makes the two runs comparable.
        dense = _log(1000, 300, lambda i: 8)
        sparse = _log(1000, 300, lambda i: 8, step=4)  # same blocks, 4x the span
        a, b = _traffic(dense), _traffic(sparse)
        self.assertEqual(a["mean_extrinsics"], b["mean_extrinsics"])
        self.assertGreater(a["tx_per_minute"]["value"], b["tx_per_minute"]["value"])
        self.assertGreater(a["tx_per_era"]["value"], b["tx_per_era"]["value"])

    def test_normalised_rate_reconciles_with_the_raw_total(self):
        out = _traffic(_log(500, 600, lambda i: 4))
        self.assertEqual(out["total_extrinsics"], 600 * 4)
        # 600 blocks @ ~6s = 3,600s = 60min, and we authored every one of them at
        # 4 extrinsics -> 4 tx per chain block -> 40 tx/min and 40*60 = 13,440/era.
        self.assertEqual(out["window"]["window_minutes"], 60.0)
        self.assertEqual(out["tx_per_minute"]["value"], 40.0)
        # exact identity, not a division by the rounded display field:
        # tx_per_era == total * BLOCKS_PER_ERA / blocks_covered
        self.assertEqual(out["tx_per_era"]["value"],
                         round(out["total_extrinsics"] * BLOCKS_PER_ERA
                               / out["window"]["blocks_covered"]))
        self.assertEqual(out["tx_per_era"]["value"], 4 * BLOCKS_PER_ERA)


class TestWindowMetadataTravelsWithEveryRate(unittest.TestCase):
    def test_measured_rate_carries_window_length_samples_and_block_range(self):
        out = _traffic(_log(1000, 700, lambda i: 3))
        for key in ("tx_per_era", "tx_per_minute"):
            r = out[key]
            self.assertTrue(r["measured"])
            self.assertIn("value", r)
            self.assertIn("observations", r)
            self.assertIn("block_range", r)
            self.assertIn("window_blocks", r)
            self.assertEqual(r["observations"], out["blocks_sampled"])
            self.assertEqual(r["block_range"],
                             [out["window"]["block_range_first"],
                              out["window"]["block_range_last"]])
            self.assertEqual(r["window_blocks"], out["window"]["blocks_covered"])
            self.assertIsNotNone(r["unit"])
        self.assertEqual(set(out["tx_per_era"]),
                         {"value", "unit", "measured", "observations", "window_blocks",
                          "window_eras", "block_range"})
        self.assertEqual(set(out["tx_per_minute"]),
                         {"value", "unit", "measured", "observations", "window_blocks",
                          "window_minutes", "block_range"})

    def test_window_block_shape_is_exact(self):
        w = _traffic(_log(1000, 700, lambda i: 3))["window"]
        self.assertEqual(set(w), {"requested_tail_lines", "observations",
                                  "block_range_first", "block_range_last",
                                  "blocks_covered", "distinct_blocks",
                                  "window_seconds", "window_minutes", "window_eras"})
        self.assertEqual(w["block_range_first"], 1000)
        self.assertEqual(w["block_range_last"], 1699)
        self.assertEqual(w["blocks_covered"], 700)
        self.assertEqual(w["window_minutes"], 70.0)
        self.assertEqual(w["observations"], 700)

    def test_normalised_never_appears_without_a_window(self):
        # If a rate is measured, the window must be non-zero and ranged; if the
        # window is unusable, the rate must be None.  No bare numbers either way.
        for text in (_log(1000, 490, lambda i: 4), _log(7000, 1, lambda i: 225), ""):
            with self.subTest(lines=text.count("Prepared")):
                out = _traffic(text)
                for key in ("tx_per_era", "tx_per_minute"):
                    r = out[key]
                    if r["measured"]:
                        self.assertIsNotNone(r["value"])
                        self.assertGreater(out["window"]["blocks_covered"], 0)
                        self.assertIsNotNone(out["window"]["block_range_first"])
                    else:
                        self.assertIsNone(r["value"])
                        self.assertIsNotNone(r["reason"])


class TestInsufficientDataIsUnknown(unittest.TestCase):
    def test_no_lines_is_unknown_not_zero(self):
        out = _traffic("nothing proposing here")
        self.assertEqual(out["blocks_sampled"], 0)
        for key in ("tx_per_era", "tx_per_minute"):
            self.assertIs(out[key]["value"], None)
            self.assertFalse(out[key]["measured"])
            self.assertEqual(out[key]["reason"], "no_proposing_lines_in_window")
        self.assertIsNone(out["window"]["block_range_first"])
        self.assertEqual(out["window"]["blocks_covered"], 0)
        self.assertEqual(out["verdict"], "WATCH")

    def test_single_observation_spans_no_window(self):
        out = _traffic(_log(7000, 1, lambda i: 225))
        self.assertEqual(out["blocks_sampled"], 1)
        for key in ("tx_per_era", "tx_per_minute"):
            self.assertIsNone(out[key]["value"])
            self.assertEqual(out[key]["reason"], "insufficient_samples")

    def test_two_observations_one_block_apart_is_below_the_floor(self):
        out = _traffic(_log(7000, 2, lambda i: 9))
        self.assertLess(out["window"]["blocks_covered"], traffic.MIN_WINDOW_BLOCKS)
        for key in ("tx_per_era", "tx_per_minute"):
            self.assertIsNone(out[key]["value"])
            self.assertEqual(out[key]["reason"], "window_below_extrapolation_floor")

    def test_unknown_branch_keyset_is_exact(self):
        out = _traffic("")
        # v0.3 D2 re-derive (CODELI ruling (i), strength preserved: == unchanged):
        # fixed_time_buckets is the new top-level key of BOTH branches.
        self.assertEqual(set(out), {"verdict", "note", "blocks_sampled", "window",
                                    "empty_share_pct", "mean_extrinsics",
                                    "max_extrinsics", "batch_blocks_ge50",
                                    "total_extrinsics", "tx_per_era", "tx_per_minute",
                                    "fixed_time_buckets", "window_note"})
        self.assertEqual(set(out["tx_per_era"]),
                         {"value", "unit", "measured", "reason", "observations",
                          "window_blocks", "block_range"})

    def test_measured_branch_keyset_is_exact(self):
        out = _traffic(_log(1000, 700, lambda i: 3))
        # v0.3 D2 re-derive (CODELI ruling (i), strength preserved: == unchanged):
        # fixed_time_buckets is the new top-level key of BOTH branches.
        self.assertEqual(set(out), {"blocks_sampled", "empty_share_pct",
                                    "mean_extrinsics", "max_extrinsics",
                                    "batch_blocks_ge50", "window", "total_extrinsics",
                                    "tx_per_era", "tx_per_minute", "verdict",
                                    "baseline_1209", "fixed_time_buckets",
                                    "window_note"})


class TestReadPathUnchanged(unittest.TestCase):
    def test_shell_command_is_the_already_whitelisted_string(self):
        seen = []

        def spy(host, cmd, **kw):
            seen.append(cmd)
            return _log(1000, 700, lambda i: 3)

        with mock.patch.object(traffic.T, "ssh_run", spy):
            traffic.run("test-host", tail=8000)
        self.assertEqual(seen, ["docker logs quip-validator --tail 8000 2>&1 | grep Prepared"])
        from vis.core.transport import assert_readonly
        assert_readonly(seen[0])  # must not raise — no new pattern was needed

    def test_normalisation_does_not_add_a_transport_call(self):
        # one ssh_read per run, as before: the window comes from the block heights
        # already inside those lines, not from a second read.
        calls = []

        def spy(host, cmd, **kw):
            calls.append(cmd)
            return _log(1000, 700, lambda i: 3)

        with mock.patch.object(traffic.T, "ssh_run", spy):
            traffic.run("test-host")
        self.assertEqual(len(calls), 1)


class TestAuditDocCarriesWindowWithRate(unittest.TestCase):
    """Order section 2: the normalised figure must never be shown on its own."""

    HEALTH = {"best": 1, "finalized": 1, "lag": 0, "peers": 9, "syncing": False,
              "era": 106, "era_progress_pct": 10.0, "member": True,
              "alice_present": False, "era_points_ours": 100, "era_rank": 2,
              "authored_15m": 20, "container": "running", "restarts": 0,
              "verdict": "PASS"}
    KEYS = {"policy": "x", "rotation_required": False, "keys_live": True,
            "backup_dir": "present", "verdict": "PASS"}
    REWARDS = {"current_era": 106, "unit_rate_agls_per_pt": 0.064576,
               "claim_ledger": "ok", "ledger_rejected_count": 0,
               "ledger_reject_reasons": {}, "eras": [],
               "claimable_now_agls_est": 0.0, "unknown_claim_eras": [],
               "unknown_claim_agls_est": 0.0, "min_claim_days_left": None,
               "verdict": "PASS", "note": "x"}

    def _doc(self, traffic_out):
        return report.audit_doc("test-host", self.HEALTH, self.KEYS, self.REWARDS,
                                traffic_out)

    def test_window_line_and_normalised_line_both_present(self):
        # base height 1000 on purpose: a 6-digit height here would look like a
        # measured chain height (docs/BASELINE.md carries 365,783 / 367,777).
        out = _traffic(_log(1000, 490, lambda i: 4))
        doc = self._doc(out)
        win = [l for l in doc.splitlines() if l.startswith("- window:")]
        norm = [l for l in doc.splitlines() if l.startswith("- normalised:")]
        self.assertEqual(len(win), 1)
        self.assertEqual(len(norm), 1)
        self.assertIn("490 observations", win[0])
        self.assertIn("1000-1489", win[0])
        self.assertIn("tx_per_era=13440", norm[0])
        # the raw mean is labelled as window-sensitive, never presented as the KPI
        self.assertIn("raw mean", doc)
        self.assertIn("window-sensitive", doc)

    def test_unknown_rate_is_named_in_the_doc(self):
        doc = self._doc(_traffic(""))
        self.assertIn("tx_per_era=UNKNOWN", doc)
        self.assertIn("no_proposing_lines_in_window", doc)

    def test_pre_v023_payload_does_not_crash_the_doc(self):
        # an old traffic dict (no window, no tx_per_era) must render UNKNOWN
        legacy = {"blocks_sampled": 490, "empty_share_pct": 0.0, "mean_extrinsics": 3.9,
                  "max_extrinsics": 225, "batch_blocks_ge50": {}, "verdict": "PASS"}
        doc = self._doc(legacy)
        self.assertIn("window: UNKNOWN", doc)
        self.assertIn("tx_per_era=UNKNOWN [field absent]", doc)


class TestAlertThresholdCorrespondence(unittest.TestCase):
    """LISTING ONLY (order section 2): alert.py is untouched, and measured here is
    the fact that makes an alert retuning unnecessary — alert.evaluate() never reads
    the traffic argument, so no alarm depends on the old raw mean."""

    HEALTH = {"member": True, "syncing": False, "peers": 10, "lag": 0, "authored_15m": 20}
    KEYS = {"rotation_required": False}
    REWARDS = {"eras": [], "min_claim_days_left": None}

    def test_alert_verdict_is_identical_for_two_traffic_shapes(self):
        raw_only = {"blocks_sampled": 490, "mean_extrinsics": 3.9,
                    "empty_share_pct": 0.0, "max_extrinsics": 225,
                    "batch_blocks_ge50": {225: 1}, "verdict": "PASS"}
        normalised = {"blocks_sampled": 1200, "mean_extrinsics": 8.49,
                      "empty_share_pct": 11.2, "max_extrinsics": 8,
                      "batch_blocks_ge50": {}, "verdict": "WATCH",
                      "tx_per_era": {"value": 13440, "measured": True},
                      "tx_per_minute": {"value": 224, "measured": True}}
        a = alert.evaluate(self.HEALTH, self.KEYS, self.REWARDS, raw_only)
        b = alert.evaluate(self.HEALTH, self.KEYS, self.REWARDS, normalised)
        self.assertEqual(a, b)
        self.assertEqual(a["alarms"], [])
        self.assertEqual(a["level"], "OK")


if __name__ == "__main__":
    unittest.main()
