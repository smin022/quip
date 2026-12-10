"""VIS v0.3 D2: fixed-time-bucket normalisation + minimal weekly KPI form.

Order CODELI-QUIP-V03-D2 (display/aggregation axis only):

* section 1-1 — `fixed_time_buckets` puts every observation on a CONSTANT chain-time
  bucket axis: boundaries derived from the EXACT second span of the observed block
  heights ((height - anchor) * SECONDS_PER_BLOCK, all integers), never from the
  rounded window_minutes/window_eras display fields; a span-truncated boundary
  bucket is labelled partial and carries its exact coverage pair, distinguishable
  from full buckets by the comparable flag (no full-bucket extrapolation of a
  partial bucket — an aggregate over partial coverage is not a rate);
* section 1-2 — `weekly_kpi` gives the minimal weekly form: ISO week identifier
  with explicit start/end bounds, per-metric values, sample counts, and UNKNOWN
  (None + reason) when a week holds no measured sample — never a 0 substitute.
  No observed figure is hard-coded here: every number is derived from the input
  series the caller supplies;
* section 1-3 — report.py only MOVES these fields (pass-through lines), asserted
  by echoing the payload's own numbers.

Mandatory regressions (order section 3): same-density different-window agreement
on the bucket axis, the partial-label regression, and the KPI-absence UNKNOWN
regression.  Pure addition: existing files untouched except the two D2 re-derived
key-set literals in test_traffic_norm.py (ruling (i), == strength preserved).
"""
import unittest
from datetime import datetime

from vis.modules import report, traffic
from vis.tests.test_traffic_norm import _log, _traffic


def _full_buckets(fb):
    return [b for b in fb["buckets"] if b["comparable"]]


def _obs(at, empty=None, per_min=None, per_era=None):
    """One KPI input observation in run() shape: rates as dicts, absent as None."""
    return {"collected_at": at,
            "empty_share_pct": empty,
            "tx_per_minute": {"value": per_min, "measured": per_min is not None},
            "tx_per_era": {"value": per_era, "measured": per_era is not None}}


class TestFixedTimeBucketAxis(unittest.TestCase):
    def test_same_density_different_window_lengths_agree_on_bucket_axis(self):
        # Density 4 per authored block over a 700-block tail and a 1,300-block tail:
        # different sample sizes and different rounded window fields, but each FULL
        # 3,600s bucket spans 600 blocks -> exactly 2,400 extrinsics on both runs.
        a = _traffic(_log(1000, 700, lambda i: 4))
        b = _traffic(_log(1000, 1300, lambda i: 4))
        fa, fb = a["fixed_time_buckets"], b["fixed_time_buckets"]
        self.assertEqual([x["extrinsics"] for x in _full_buckets(fa)], [2400])
        self.assertEqual([x["extrinsics"] for x in _full_buckets(fb)], [2400, 2400])
        # exact equality of the shared axis, not a tolerance
        self.assertEqual(_full_buckets(fa)[0]["extrinsics"],
                         _full_buckets(fb)[0]["extrinsics"])
        # the windows themselves differ — that is the point of the bucket axis
        self.assertNotEqual(a["blocks_sampled"], b["blocks_sampled"])
        self.assertNotEqual(a["window"]["window_eras"], b["window"]["window_eras"])
        self.assertNotEqual(fa["span_seconds_exact"], fb["span_seconds_exact"])

    def test_bucket_boundaries_derive_from_exact_second_span(self):
        # 700 blocks x 6s = 4,200 exact seconds -> one full 3,600s bucket + one
        # 600s boundary bucket.  The derivation is integer seconds from block
        # heights; the rounded display fields (70.0 min, 0.125 era) never divide it.
        fb = _traffic(_log(1000, 700, lambda i: 4))["fixed_time_buckets"]
        self.assertEqual(fb["span_seconds_exact"], 4200)
        self.assertIsInstance(fb["span_seconds_exact"], int)
        self.assertEqual(fb["anchor_block"], 1000)
        self.assertEqual(fb["bucket_seconds"], 3600)
        b0, b1 = fb["buckets"]
        self.assertEqual((b0["start_s"], b0["end_s"], b0["covered_seconds"]),
                         (0, 3600, 3600))
        self.assertEqual((b1["start_s"], b1["end_s"], b1["covered_seconds"]),
                         (3600, 7200, 600))
        self.assertEqual(b1["extrinsics"], 100 * 4)  # the 100 blocks past the boundary

    def test_partial_label_and_exact_coverage_distinguish_from_full(self):
        # Span cut mid-bucket: the boundary bucket carries partial=True with the
        # exact coverage pair (600, 3600) and comparable=False; full buckets stay
        # comparable=True.  Same key set on both -> a partial figure can never be
        # mistaken for a full one, and no full-bucket equivalent is fabricated.
        fb = _traffic(_log(1000, 700, lambda i: 4))["fixed_time_buckets"]
        self.assertTrue(fb["buckets"][0]["comparable"])
        self.assertFalse(fb["buckets"][0]["partial"])
        self.assertFalse(fb["buckets"][1]["comparable"])
        self.assertTrue(fb["buckets"][1]["partial"])
        self.assertEqual(fb["buckets"][1]["covered_seconds"], 600)
        self.assertEqual(fb["bucket_seconds"], 3600)
        self.assertEqual(fb["full_buckets"], 1)
        self.assertEqual(fb["partial_buckets"], 1)

    def test_gapped_authoring_shows_lower_bucket_throughput(self):
        # Same per-block density, one authored block every 4th: on the fixed axis
        # a full bucket carries 150 x 8 = 1,200 extrinsics versus 600 x 8 = 4,800
        # when authoring every block — the axis exposes the authoring cadence,
        # while the raw mean per proposed block stays 8 in both.
        sparse = _traffic(_log(1000, 900, lambda i: 8, step=4))
        dense = _traffic(_log(1000, 700, lambda i: 8))
        self.assertEqual(sparse["mean_extrinsics"], dense["mean_extrinsics"])
        sparse_full = [x["extrinsics"] for x in _full_buckets(sparse["fixed_time_buckets"])]
        dense_full = [x["extrinsics"] for x in _full_buckets(dense["fixed_time_buckets"])]
        self.assertEqual(set(sparse_full), {1200})
        self.assertEqual(dense_full, [4800])
        self.assertLess(sparse_full[0], dense_full[0])

    def test_no_lines_bucket_normalisation_is_unknown_not_zero(self):
        fb = _traffic("")["fixed_time_buckets"]
        self.assertFalse(fb["measured"])
        self.assertEqual(fb["reason"], "no_proposing_lines_in_window")
        self.assertIsNone(fb["span_seconds_exact"])
        self.assertIsNone(fb["anchor_block"])
        self.assertEqual(fb["buckets"], [])

    def test_bucket_keysets_are_exact(self):
        out = _traffic(_log(1000, 700, lambda i: 4))
        fb = out["fixed_time_buckets"]
        self.assertEqual(set(fb), {"bucket_seconds", "anchor_block", "span_seconds_exact",
                                   "buckets", "full_buckets", "partial_buckets",
                                   "measured"})
        self.assertEqual(set(fb["buckets"][0]),
                         {"index", "start_s", "end_s", "covered_seconds", "partial",
                          "comparable", "observations", "extrinsics"})
        # the same key set on the partial bucket: the flags carry the difference,
        # no extra (extrapolated) value field exists on either shape
        self.assertEqual(set(fb["buckets"][1]), set(fb["buckets"][0]))
        fb_u = _traffic("")["fixed_time_buckets"]
        self.assertEqual(set(fb_u), set(fb) | {"reason"})


class TestWeeklyKpiMinimalForm(unittest.TestCase):
    def test_week_identifier_is_iso_week_with_explicit_bounds(self):
        # 2026-12-07 is an ISO Monday: the week is identified by ISO number AND
        # explicit Monday/Sunday bounds, both derived from the stamp by the module.
        kpi = traffic.weekly_kpi([_obs("2026-12-08T09:00:00+00:00", empty=10.0,
                                       per_min=20.0, per_era=200)])
        self.assertEqual(len(kpi["weeks"]), 1)
        wk = kpi["weeks"][0]
        self.assertEqual((wk["iso_year"], wk["iso_week"]), (2026, 50))
        self.assertEqual(wk["week_start"], "2026-12-07")
        self.assertEqual(wk["week_end"], "2026-12-13")

    def test_values_sample_counts_and_measured_only_mean(self):
        kpi = traffic.weekly_kpi([
            _obs("2026-12-07T08:00:00+00:00", empty=10.0, per_min=30.0, per_era=300),
            _obs("2026-12-09T08:00:00+00:00", empty=20.0, per_min=30.0, per_era=300),
            _obs("2026-12-11T08:00:00+00:00", empty=None, per_min=None, per_era=None),
        ])
        wk = kpi["weeks"][0]
        self.assertEqual(wk["samples"], 3)
        e = wk["values"]["empty_share_pct"]
        self.assertEqual((e["status"], e["value"]), ("measured", 15.0))
        self.assertEqual(e["samples_measured"], 2)
        self.assertEqual(e["samples_unknown"], 1)
        self.assertEqual(wk["values"]["tx_per_minute"]["samples_measured"], 2)

    def test_absent_input_series_yields_no_fabricated_week(self):
        # Zero observations: NO week row, no 0-valued metric anywhere — the series
        # level says observations_in=0 and the renderer path says UNKNOWN.
        kpi = traffic.weekly_kpi([])
        self.assertEqual(kpi["weeks"], [])
        self.assertEqual(kpi["observations_in"], 0)
        self.assertEqual(kpi["undated_skipped"], 0)
        doc = report.weekly_kpi_doc(kpi)
        self.assertIn("UNKNOWN", doc)

    def test_week_without_measured_sample_is_unknown_never_zero(self):
        # A dated week whose metric is UNKNOWN in every sample keeps UNKNOWN
        # (value None + reason); the sample itself is still counted.
        kpi = traffic.weekly_kpi([_obs("2026-12-07T12:00:00+00:00")])
        wk = kpi["weeks"][0]
        self.assertEqual(wk["samples"], 1)
        for metric in traffic.KPI_METRICS:
            d = wk["values"][metric]
            self.assertIsNone(d["value"])
            self.assertEqual(d["status"], "unknown")
            self.assertEqual(d["reason"], "no_measured_samples_in_week")
            self.assertEqual(d["samples_unknown"], 1)

    def test_traffic_run_payloads_flow_into_weekly_kpi(self):
        # Real run() outputs (stamped by the caller) stack into the weekly form:
        # two 700-block density-3 runs -> tx_per_minute 30.0 measured twice, and
        # each run's own fixed_time_buckets shows the same full bucket (600 x 3).
        a = _traffic(_log(1000, 700, lambda i: 3))
        b = _traffic(_log(1700, 700, lambda i: 3))
        a["collected_at"] = "2026-12-08T09:00:00+00:00"
        b["collected_at"] = datetime(2026, 12, 12, 9, 0, 0)
        self.assertEqual(a["tx_per_minute"]["value"], 30.0)
        kpi = traffic.weekly_kpi([a, b])
        wk = kpi["weeks"][0]
        self.assertEqual((wk["iso_year"], wk["iso_week"]), (2026, 50))
        self.assertEqual(wk["samples"], 2)
        self.assertEqual(wk["values"]["tx_per_minute"]["value"], 30.0)
        self.assertEqual(wk["values"]["tx_per_minute"]["samples_measured"], 2)
        self.assertEqual([x["extrinsics"] for x in _full_buckets(a["fixed_time_buckets"])],
                         [1800])

    def test_undated_observations_are_counted_not_fabricated(self):
        kpi = traffic.weekly_kpi([
            _obs("2026-12-08T09:00:00+00:00", empty=40.0, per_min=5.0, per_era=50),
            _obs(None, empty=99.0, per_min=99.0, per_era=99),
            _obs("not-a-time", empty=99.0, per_min=99.0, per_era=99),
        ])
        self.assertEqual(kpi["observations_in"], 3)
        self.assertEqual(kpi["undated_skipped"], 2)
        self.assertEqual(len(kpi["weeks"]), 1)
        self.assertEqual(kpi["weeks"][0]["samples"], 1)
        # the undated rows never leak into any week's value
        self.assertEqual(kpi["weeks"][0]["values"]["empty_share_pct"]["value"], 40.0)

    def test_weeks_do_not_bleed_across_the_boundary(self):
        # 2026-12-13 (Sun, W50) and 2026-12-14 (Mon, W51) stay in separate rows.
        kpi = traffic.weekly_kpi([
            _obs("2026-12-13T23:00:00+00:00", empty=10.0, per_min=1.0, per_era=2.0),
            _obs("2026-12-14T01:00:00+00:00", empty=90.0, per_min=8.0, per_era=9.0),
        ])
        self.assertEqual([(w["iso_week"], w["samples"]) for w in kpi["weeks"]],
                         [(50, 1), (51, 1)])
        self.assertEqual(kpi["weeks"][0]["values"]["empty_share_pct"]["value"], 10.0)
        self.assertEqual(kpi["weeks"][1]["values"]["empty_share_pct"]["value"], 90.0)


class TestReportPassThroughOnly(unittest.TestCase):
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

    def test_audit_doc_moves_bucket_fields_verbatim(self):
        out = _traffic(_log(1000, 700, lambda i: 4))
        doc = report.audit_doc("test-host", self.HEALTH, self.KEYS, self.REWARDS, out)
        lines = [l for l in doc.splitlines() if l.startswith("- fixed_time_buckets:")]
        self.assertEqual(len(lines), 1)
        # the numbers shown are the payload's own: anchor, exact span, counts,
        # and the partial bucket's exact coverage pair
        self.assertIn("anchored at block 1000", lines[0])
        self.assertIn("exact span 4200s", lines[0])
        self.assertIn("1 full + 1 partial", lines[0])
        self.assertIn("bucket 1 partial 600/3600s", lines[0])

    def test_audit_doc_legacy_payload_renders_bucket_unknown(self):
        # a pre-D2 traffic dict must not crash and must not print a fabricated 0
        legacy = {"blocks_sampled": 490, "empty_share_pct": 0.0, "mean_extrinsics": 3.9,
                  "max_extrinsics": 225, "batch_blocks_ge50": {}, "verdict": "PASS"}
        doc = report.audit_doc("test-host", self.HEALTH, self.KEYS, self.REWARDS, legacy)
        self.assertIn("- fixed_time_buckets: UNKNOWN [field absent]", doc)

    def test_weekly_kpi_doc_is_pass_through(self):
        kpi = traffic.weekly_kpi([
            _obs("2026-12-08T09:00:00+00:00", empty=12.5, per_min=4.0, per_era=40),
            _obs("2026-12-09T09:00:00+00:00", empty=None, per_min=6.0, per_era=60),
        ])
        doc = report.weekly_kpi_doc(kpi)
        self.assertIn("- 2026-W50 [2026-12-07..2026-12-13] samples=2", doc)
        self.assertIn("empty_share_pct=12.5 [1/2 measured]", doc)
        self.assertIn("tx_per_minute=5.0 [2/2 measured]", doc)
        self.assertIn("observations_in=2 undated_skipped=0", doc)

    def test_weekly_kpi_doc_without_payload_is_unknown(self):
        self.assertIn("UNKNOWN [no kpi payload]", report.weekly_kpi_doc(None))


if __name__ == "__main__":
    unittest.main()
