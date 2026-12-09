"""VIS-V0.2-2C-1 reject-telemetry wiring regressions (order VIS-V0.2-2C-1).

rewards.run() now carries the ledger read's rejection telemetry on its output
dict: ledger_rejected_count (int) and ledger_reject_reasons (category -> count).
These pins prove the wiring is TELEMETRY ONLY — same input, judgment unchanged:

* values are MOVED from LedgerRead.rejected, not re-derived: the reasons dict
  in the output is the very object the read produced (identity), so no second
  tally exists to rot;
* no rejected value crosses into the output — only counts and category tallies
  (run() wires neither .rejected["items"] nor any confirmation value);
* the pre-wiring decision fields are byte-identical: GOLDEN below is the full
  run() output captured at baseline commit 726bac6 with the SAME synthetic
  fixtures (test_rewards stub RPC, era 1-4, PTS=100), before any edit;
* the LedgerRead attribute is read before any tuple rebuild can drop it, and
  the result that reaches consumers is a plain dict (a pure tuple(...) rebuild
  loses .rejected — pinned here as the known trap this design routes around);
* the fields are CONSUMED: `python -m vis rewards` prints the run() dict, so
  the operator-facing stdout carries both keys (parsed from stdout, exact
  values — not a substring match).

stdlib unittest only (repo run: python -m unittest discover -s vis/tests -t .).
"""
import contextlib
import io
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

from vis import __main__ as vis_main
from vis.core import transport
from vis.modules import rewards
from vis.tests import test_rewards as tr

# The ten keys run() returned at the pinned baseline (JAESUN 2-vs-4 ruling:
# fields join run()'s OUTPUT only; alert.py untouched).
OLD_KEYS = {"current_era", "unit_rate_agls_per_pt", "claim_ledger", "eras",
            "claimable_now_agls_est", "unknown_claim_eras",
            "unknown_claim_agls_est", "min_claim_days_left", "verdict", "note"}

# Captured at 726bac6 BEFORE this wiring (harness: .qwen/tmp/vis2c1, same stub,
# same fixture paths); the four ledger fixtures below reproduce it exactly.
GOLDEN_PRE_WIRING = json.loads(r'''
{
 "absent": {
  "claim_ledger": "missing",
  "claimable_now_agls_est": 0,
  "current_era": 4,
  "eras": [
   {"claim_basis": "unknown", "claim_days_left": 18.9, "claim_deadline_era": 85,
    "claim_state": "unknown", "era": 1, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2},
   {"claim_basis": "unknown", "claim_days_left": 19.1, "claim_deadline_era": 86,
    "claim_state": "unknown", "era": 2, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2},
   {"claim_basis": "unknown", "claim_days_left": 19.4, "claim_deadline_era": 87,
    "claim_state": "unknown", "era": 3, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2},
   {"claim_basis": "unknown", "claim_days_left": null, "claim_deadline_era": 88,
    "claim_state": "unknown", "era": 4, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2}
  ],
  "min_claim_days_left": 18.9,
  "note": "estimates assume constant pool+rate [ESTIMATE]; cadence rule: claim every <=84 eras (~19.6d); claim filter: local ledger \u2014 no chain claim source (measured)",
  "unit_rate_agls_per_pt": 0.064576,
  "unknown_claim_agls_est": 19.3728,
  "unknown_claim_eras": [
   {"era": 1, "est_agls": 6.4576},
   {"era": 2, "est_agls": 6.4576},
   {"era": 3, "est_agls": 6.4576}
  ],
  "verdict": "WATCH \u2014 claim state unverified (ledger missing): all eras UNKNOWN, see unknown_claim_eras \u2014 claimable total is NOT inflated"
 },
 "ok": {
  "claim_ledger": "ok",
  "claimable_now_agls_est": 6.4576,
  "current_era": 4,
  "eras": [
   {"claim_basis": "ledger", "claim_days_left": 18.9, "claim_deadline_era": 85,
    "claim_state": "claimed", "era": 1, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2},
   {"claim_basis": "ledger", "claim_days_left": 19.1, "claim_deadline_era": 86,
    "claim_state": "unclaimed", "era": 2, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2},
   {"claim_basis": "ledger", "claim_days_left": 19.4, "claim_deadline_era": 87,
    "claim_state": "claimed", "era": 3, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2},
   {"claim_basis": "ledger", "claim_days_left": null, "claim_deadline_era": 88,
    "claim_state": "unclaimed", "era": 4, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2}
  ],
  "min_claim_days_left": 18.9,
  "note": "estimates assume constant pool+rate [ESTIMATE]; cadence rule: claim every <=84 eras (~19.6d); claim filter: local ledger \u2014 no chain claim source (measured)",
  "unit_rate_agls_per_pt": 0.064576,
  "unknown_claim_agls_est": 0,
  "unknown_claim_eras": [],
  "verdict": "PASS"
 },
 "tainted": {
  "claim_ledger": "corrupt",
  "claimable_now_agls_est": 0,
  "current_era": 4,
  "eras": [
   {"claim_basis": "unknown", "claim_days_left": 18.9, "claim_deadline_era": 85,
    "claim_state": "unknown", "era": 1, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2},
   {"claim_basis": "unknown", "claim_days_left": 19.1, "claim_deadline_era": 86,
    "claim_state": "unknown", "era": 2, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2},
   {"claim_basis": "unknown", "claim_days_left": 19.4, "claim_deadline_era": 87,
    "claim_state": "unknown", "era": 3, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2},
   {"claim_basis": "unknown", "claim_days_left": null, "claim_deadline_era": 88,
    "claim_state": "unknown", "era": 4, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2}
  ],
  "min_claim_days_left": 18.9,
  "note": "estimates assume constant pool+rate [ESTIMATE]; cadence rule: claim every <=84 eras (~19.6d); claim filter: local ledger \u2014 no chain claim source (measured)",
  "unit_rate_agls_per_pt": 0.064576,
  "unknown_claim_agls_est": 19.3728,
  "unknown_claim_eras": [
   {"era": 1, "est_agls": 6.4576},
   {"era": 2, "est_agls": 6.4576},
   {"era": 3, "est_agls": 6.4576}
  ],
  "verdict": "WATCH \u2014 claim state unverified (ledger corrupt): all eras UNKNOWN, see unknown_claim_eras \u2014 claimable total is NOT inflated"
 },
 "unparsable": {
  "claim_ledger": "corrupt",
  "claimable_now_agls_est": 0,
  "current_era": 4,
  "eras": [
   {"claim_basis": "unknown", "claim_days_left": 18.9, "claim_deadline_era": 85,
    "claim_state": "unknown", "era": 1, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2},
   {"claim_basis": "unknown", "claim_days_left": 19.1, "claim_deadline_era": 86,
    "claim_state": "unknown", "era": 2, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2},
   {"claim_basis": "unknown", "claim_days_left": 19.4, "claim_deadline_era": 87,
    "claim_state": "unknown", "era": 3, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2},
   {"claim_basis": "unknown", "claim_days_left": null, "claim_deadline_era": 88,
    "claim_state": "unknown", "era": 4, "est_agls": 6.4576, "network_total": 300,
    "ours_pts": 100, "progress_pct": 0.4, "rank": 2}
  ],
  "min_claim_days_left": 18.9,
  "note": "estimates assume constant pool+rate [ESTIMATE]; cadence rule: claim every <=84 eras (~19.6d); claim filter: local ledger \u2014 no chain claim source (measured)",
  "unit_rate_agls_per_pt": 0.064576,
  "unknown_claim_agls_est": 19.3728,
  "unknown_claim_eras": [
   {"era": 1, "est_agls": 6.4576},
   {"era": 2, "est_agls": 6.4576},
   {"era": 3, "est_agls": 6.4576}
  ],
  "verdict": "WATCH \u2014 claim state unverified (ledger corrupt): all eras UNKNOWN, see unknown_claim_eras \u2014 claimable total is NOT inflated"
 }
}
''')

TAINTED_TEXT = json.dumps({"1": "t1", "2": "999999.5", "007": "t"})
MIXED_TEXT = json.dumps({"1": "t1", "2": "999999.5", "007": "t",
                         "8": True, "10": "12.5 AGLS"})
CASE_TEXT = {"ok": json.dumps({"1": "t1", "3": "t3"}),
             "tainted": TAINTED_TEXT, "absent": None, "unparsable": "{oops"}


class TelemetryWiringCase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="quip_2c1w_")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def _path(self, name, text):
        p = os.path.join(self.dir, name + ".json")
        if text is not None:
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
        return p

    def _run(self, text, name="ledger"):
        return self._run_captured(text, name)[0]

    def _run_captured(self, text, name="ledger"):
        """run() through the shared RPC stub; also captures the LedgerRead used."""
        path = self._path(name, text)
        captured = []
        orig = rewards.load_claim_ledger

        def spy(p=None):
            res = orig(p)
            captured.append(res)
            return res

        with mock.patch.object(transport.subprocess, "run", tr._stub_run), \
                mock.patch.object(rewards, "load_claim_ledger", spy), \
                mock.patch.dict(os.environ, {}, clear=True):
            out = rewards.run("test-host", lookback=tr.CUR_ERA - 1, ledger_path=path)
        self.assertEqual(len(captured), 1)
        self.assertIs(type(captured[0]), rewards.LedgerRead)
        return out, captured[0]


class TestFieldsCarryTheReadsTelemetry(TelemetryWiringCase):
    def test_tainted_ledger_populates_both_fields(self):
        out = self._run(TAINTED_TEXT, "tainted")
        self.assertIs(type(out["ledger_rejected_count"]), int)
        self.assertEqual(out["ledger_rejected_count"], 2)
        self.assertEqual(out["ledger_reject_reasons"],
                         {"value_amount": 1, "era_key": 1})
        self.assertEqual(out["claim_ledger"], "corrupt")

    def test_clean_ledger_reports_zero_and_empty(self):
        out = self._run(CASE_TEXT["ok"], "ok")
        self.assertEqual(out["ledger_rejected_count"], 0)
        self.assertEqual(out["ledger_reject_reasons"], {})
        self.assertEqual(out["claim_ledger"], "ok")

    def test_missing_and_unparsable_move_the_reads_zero_telemetry(self):
        # pre-entry faults carry {"count": 0, "reasons": {}} from LedgerRead
        # itself — the wiring moves that, it does not fabricate it per status.
        for case in ("absent", "unparsable"):
            with self.subTest(case=case):
                out = self._run(CASE_TEXT[case], case)
                self.assertEqual(out["ledger_rejected_count"], 0)
                self.assertEqual(out["ledger_reject_reasons"], {})

    def test_fields_are_the_reads_own_objects_not_a_second_tally(self):
        out, res = self._run_captured(MIXED_TEXT, "mixed")
        self.assertEqual(out["ledger_rejected_count"], res.rejected["count"])
        # identity, not equality: a re-tally branch would rebuild this dict.
        self.assertIs(out["ledger_reject_reasons"], res.rejected["reasons"])
        self.assertEqual(out["ledger_reject_reasons"],
                         {"value_amount": 1, "era_key": 1,
                          "value_type": 1, "value_notation": 1})


class TestNoRejectedValueCrossesTheBoundary(TelemetryWiringCase):
    def test_poisoned_values_and_items_never_reach_run_output(self):
        out = self._run(MIXED_TEXT, "noecho")
        blob = json.dumps(out)
        for poison in ("999999.5", "12.5 AGLS"):
            self.assertNotIn(poison, blob)
        # era-key strings ride ONLY the (key, category) pairs of .rejected.items,
        # which run() does not wire at all — count and tallies are all that pass.
        self.assertNotIn("007", blob)
        self.assertNotIn("items", out["ledger_reject_reasons"])


class TestJudgmentUnchangedByWiring(TelemetryWiringCase):
    def test_old_key_view_is_identical_to_the_pre_wiring_golden(self):
        # same input, same judgment: every decision field keeps the exact
        # pre-wiring value (full-dict == on the ten old keys — removal- and
        # mutation-sensitive, not a subset claim).
        for case in sorted(CASE_TEXT):
            with self.subTest(case=case):
                out = self._run(CASE_TEXT[case], case)
                self.assertEqual(
                    {k: v for k, v in out.items() if k in OLD_KEYS},
                    GOLDEN_PRE_WIRING[case])


class TestRebuildGuard(TelemetryWiringCase):
    def test_run_result_is_a_plain_dict(self):
        # telemetry travels on dict keys, so no downstream tuple(...)/slice
        # rebuild can silently drop it — the attribute is consumed inside run().
        out = self._run(TAINTED_TEXT, "dicttype")
        self.assertIs(type(out), dict)

    def test_tuple_rebuild_drops_the_attribute_as_pinned(self):
        # the known LedgerRead trap, fixed as a fact of the design: the 2-tuple
        # contract survives a rebuild, .rejected does NOT — which is why run()
        # reads the attribute itself instead of handing the object onward.
        path = self._path("rebuild", TAINTED_TEXT)
        res = rewards.load_claim_ledger(path)
        self.assertIs(type(res), rewards.LedgerRead)
        self.assertEqual(res.rejected["count"], 2)
        rebuilt = tuple(res)
        self.assertIs(type(rebuilt), tuple)
        self.assertFalse(hasattr(rebuilt, "rejected"))
        self.assertEqual(tuple(res), ("corrupt", frozenset()))


class TestFieldsAreConsumed(TelemetryWiringCase):
    def test_cli_rewards_stdout_carries_both_fields(self):
        # consumer: vis/__main__.py:37 out = rewards.run(a.host) then
        # print(json.dumps(out)) — the operator-facing stdout is the gate.
        # Pinned on the PARSED stdout (key presence + exact values), not a
        # substring of the printed text.
        path = self._path("cli", TAINTED_TEXT)
        buf = io.StringIO()
        with mock.patch.object(transport.subprocess, "run", tr._stub_run), \
                mock.patch.dict(os.environ, {rewards.CLAIM_LEDGER_ENV: path}):
            with contextlib.redirect_stdout(buf):
                rc = vis_main.main(["rewards", "--host", "test-host"])
        parsed = json.loads(buf.getvalue())
        self.assertEqual(parsed["ledger_rejected_count"], 2)
        self.assertEqual(parsed["ledger_reject_reasons"],
                         {"value_amount": 1, "era_key": 1})
        self.assertEqual(rc, 1)  # WATCH exit from the corrupt ledger — unchanged


if __name__ == "__main__":
    unittest.main()
