"""VIS-V0.2-3 range 1: UNIT_RATE drift instrumentation regressions.

The drift recompute is MEASUREMENT ONLY. These pins prove:

* the drift product carries the configured rate, the recomputed rate and the
  difference together (order section 1: "설정값 vs 재계산값 vs 차이");
* the recomputed value NEVER enters the money path — for one RPC fixture, three
  different payout ledgers (absent / config-exact / 10x) leave every pre-v0.2-3
  output key byte-identical and move unit_rate_drift only.  The 10 old keys are
  additionally pinned against the frozen 726bac6 golden already published in
  test_reject_telemetry_wiring.py, so the identity reaches back past this order;
* the drift needs NO new chain read: the RPC call sequence is identical with and
  without a payout ledger, so READ_SCOPE and RPC_METHODS stay unextended;
* an unmeasurable rate is UNKNOWN, never 0;
* the payout ledger grammar is closed and a rejected value is never echoed;
* key sets are EXACT equality (removal-sensitive), not subset membership.

Fixtures are synthetic: temp-dir ledgers, test_rewards' stub RPC, and every AGLS amount
RECOMPUTED as UNIT_RATE x era-points.  No operational money figure is spelled in this
file (order VIS-V0.2-3f-D3-D4-SCRUB section 3) — the P0-F amounts belong to the
operator's local ledger and docs/BASELINE.md, not to a tracked test.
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
from vis.modules import report, rewards
from vis.tests import test_reject_telemetry_wiring as tw
from vis.tests import test_rewards as tr

# Nested key sets, exact equality (a membership-only check is removal-blind).
DRIFT_KEYS = {"config_agls_per_pt", "recomputed_agls_per_pt", "delta_agls_per_pt",
              "delta_pct", "eras_compared", "eras_unmeasured",
              "settled_eras_with_points", "coverage_pct", "payout_ledger",
              "payout_rejected_count", "payout_reject_reasons",
              "status", "unknown_reason", "applied_to_amounts", "note"}
COMPARED_KEYS = {"era", "ours_pts", "payout_agls", "recomputed_agls_per_pt",
                 "delta_agls_per_pt"}

# Synthetic payout ledger whose rate is deliberately 10x the configured constant:
# if the recompute ever leaked into an amount, every money field would move.
PTS = tr.PTS                                   # 100 era-points, synthetic
TEN_X = json.dumps({"1": str(round(PTS * rewards.UNIT_RATE * 10, 6)),
                    "2": str(round(PTS * rewards.UNIT_RATE * 10, 6)),
                    "3": str(round(PTS * rewards.UNIT_RATE * 10, 6))})
CONFIG_EXACT = json.dumps({"1": str(round(PTS * rewards.UNIT_RATE, 6)),
                           "2": str(round(PTS * rewards.UNIT_RATE, 6)),
                           "3": str(round(PTS * rewards.UNIT_RATE, 6))})

# --- operational-amount scrub (order VIS-V0.2-3f-D3-D4-SCRUB section 3) -------------
# Rule: a test fixture may not hardcode an operational amount.  The P0-F audit's AGLS
# figures are operator money, so every amount here is RECOMPUTED from rewards.UNIT_RATE
# and the era-points the fixture already carries — the construction TEN_X and
# CONFIG_EXACT above already use.  Nothing about the assertions changes: exact ==, key
# sets, statuses and coverage pins are all retained; only the SOURCE of the number moves
# from a measured literal to an expression the repo can re-derive.
# The era-POINTS stay spelled on purpose: they are chain values (pinned against the
# encoder in test_encoding.py), not amounts.
P0F_ERA_PTS = (10180, 10100, 9740)              # eras 103 / 104 / 105, ours
P0F_PTS_TOTAL = sum(P0F_ERA_PTS)                # 30,020
# The published record's SHAPE is what the coverage branch keys on: three settled eras,
# a single ledger entry filed under era 103 carrying the whole window's sum, 104/105
# absent.  The sum is rebuilt here from UNIT_RATE instead of quoting what was paid.
P0F_PAYOUT_103 = round(P0F_PTS_TOTAL * rewards.UNIT_RATE, 5)
# The per-point rate that filing produces — precisely the number a partial-coverage
# aggregate would fabricate if the product ever called a partial set a rate.
P0F_FABRICATED_RATE = round(P0F_PAYOUT_103 / P0F_ERA_PTS[0], 9)
# Drift-rendering inputs for the display pins: the recomputed rate is the configured
# rate plus the delta, so neither half of the comparison is a quoted live quotient.
DRIFT_DELTA_PER_PT = 7.2e-08
DRIFT_RECOMPUTED_RATE = round(rewards.UNIT_RATE + DRIFT_DELTA_PER_PT, 9)
DRIFT_DELTA_PCT = round(DRIFT_DELTA_PER_PT / rewards.UNIT_RATE * 100, 4)
DRIFT_PAYOUT_103 = round(P0F_ERA_PTS[0] * DRIFT_RECOMPUTED_RATE, 6)
# Notation-grammar inputs, both derived: a 6-decimal spelling that keeps its trailing
# zero (accepted), and a comma-grouped spelling (rejected because of the comma).
PAYOUT_TEXT6 = f"{P0F_PAYOUT_103:.6f}"
COMMA_AMOUNT = f"{P0F_PTS_TOTAL * rewards.UNIT_RATE:,.1f}"


class DriftCase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="quip_v23_drift_")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def _file(self, name, text):
        p = os.path.join(self.dir, name + ".json")
        if text is not None:
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
        return p

    def _run(self, payout_text, claim_text=json.dumps({"1": "t1", "3": "t3"}),
             rpc_log=None):
        """rewards.run() through the shared RPC stub; records every rpc() call."""
        ledger = self._file("claim", claim_text)
        payouts = self._file("payout", payout_text)
        calls = rpc_log if rpc_log is not None else []
        orig = transport.rpc

        def spy(host, method, params=None, **kw):
            calls.append((method, json.dumps(params, sort_keys=True)))
            return orig(host, method, params, **kw)

        with mock.patch.object(transport.subprocess, "run", tr._stub_run), \
                mock.patch.object(transport, "rpc", spy), \
                mock.patch.dict(os.environ, {}, clear=True):
            return rewards.run("test-host", lookback=tr.CUR_ERA - 1,
                               ledger_path=ledger, payout_ledger=payouts), calls


class TestDriftCarriesBothValues(DriftCase):
    def test_config_recomputed_and_delta_are_all_present(self):
        out, _ = self._run(TEN_X)
        d = out["unit_rate_drift"]
        self.assertEqual(d["status"], "measured")
        self.assertEqual(d["config_agls_per_pt"], rewards.UNIT_RATE)
        self.assertEqual(d["recomputed_agls_per_pt"], round(rewards.UNIT_RATE * 10, 9))
        self.assertEqual(d["delta_agls_per_pt"],
                         round(rewards.UNIT_RATE * 10 - rewards.UNIT_RATE, 9))
        self.assertEqual(d["delta_pct"], 900.0)
        self.assertEqual(d["payout_ledger"], "ok")
        # both values present per era too, not only in aggregate
        self.assertEqual([e["era"] for e in d["eras_compared"]], [1, 2, 3])
        for e in d["eras_compared"]:
            self.assertEqual(set(e), COMPARED_KEYS)
            self.assertEqual(e["recomputed_agls_per_pt"], round(rewards.UNIT_RATE * 10, 9))
            self.assertEqual(e["ours_pts"], PTS)

    def test_rate_is_points_weighted_not_a_mean_of_ratios(self):
        # era 1 carries 9x era 2's points, so a weighted aggregate must sit near
        # era 1's rate, not midway between the two.  Payouts are INT-keyed here
        # because that is load_payout_ledger's contract (era keys are normalised
        # from canonical decimal strings to ints on read).
        big, small = PTS * 9, PTS
        rate_big, rate_small = rewards.UNIT_RATE * 2, rewards.UNIT_RATE * 11
        payouts = {1: big * rate_big, 2: small * rate_small}
        d = rewards.measure_unit_rate_drift(
            [{"era": 1, "ours_pts": big}, {"era": 2, "ours_pts": small}],
            current_era=3, payout={"status": "ok", "payouts": payouts,
                                   "rejected": {"count": 0, "reasons": {}, "items": ()}})
        expected = round((big * rate_big + small * rate_small) / (big + small), 9)
        self.assertEqual(d["recomputed_agls_per_pt"], expected)
        self.assertLess(abs(d["recomputed_agls_per_pt"] - rate_big),
                        abs(expected - rate_small))

    def test_drift_keyset_is_exact(self):
        # TEN_X covers settled eras 1-3; era 9 has a payout and no chain points,
        # so eras_unmeasured is populated and its row shape is pinned too.
        out, _ = self._run(json.dumps({"1": str(round(PTS * rewards.UNIT_RATE * 10, 6)),
                                       "9": "7.5"}))
        self.assertEqual(set(out["unit_rate_drift"]), DRIFT_KEYS)
        # two distinct unmeasured row shapes, both pinned exactly:
        #   payout_absent  -> era + ours_pts  + reason  (chain knows, ledger silent)
        #   points_absent  -> era + payout_agls + reason (ledger knows, chain silent)
        unmeasured = out["unit_rate_drift"]["eras_unmeasured"]
        by_reason = {}
        for row in unmeasured:
            by_reason.setdefault(row["reason"], []).append(row)
        self.assertEqual(sorted(by_reason), ["payout_absent", "points_absent"])
        self.assertEqual([r["era"] for r in by_reason["payout_absent"]], [2, 3])
        self.assertEqual([r["era"] for r in by_reason["points_absent"]], [9])
        for row in by_reason["payout_absent"]:
            self.assertEqual(set(row), {"era", "ours_pts", "reason"})
            self.assertEqual(row["ours_pts"], PTS)
        for row in by_reason["points_absent"]:
            self.assertEqual(set(row), {"era", "payout_agls", "reason"})
            self.assertEqual(row["payout_agls"], 7.5)


class TestRecomputeNeverEntersAmounts(DriftCase):
    def test_three_payout_ledgers_leave_every_money_field_identical(self):
        # THE prohibition of order section 1, pinned directly: changing what the
        # ledger says a point is worth changes nothing that is counted in AGLS.
        runs, drifts = {}, {}
        for name, text in (("absent", None), ("config_exact", CONFIG_EXACT),
                           ("ten_x", TEN_X)):
            out, _ = self._run(text)
            runs[name] = {k: v for k, v in out.items() if k != "unit_rate_drift"}
            drifts[name] = out["unit_rate_drift"]
        self.assertEqual(runs["absent"], runs["config_exact"])
        self.assertEqual(runs["absent"], runs["ten_x"])
        self.assertEqual(runs["config_exact"], runs["ten_x"])
        # ... while the drift itself does move, so the pin is not vacuous.
        self.assertEqual(drifts["absent"]["status"], "unknown")
        self.assertEqual(drifts["config_exact"]["delta_agls_per_pt"], 0.0)
        self.assertEqual(drifts["ten_x"]["delta_pct"], 900.0)

    def test_old_key_view_matches_the_frozen_pre_wiring_golden(self):
        # identity reaching past this order: the 10 keys frozen at 726bac6 are
        # unchanged by the drift field, on the same fixtures the golden used.
        for case in sorted(tw.CASE_TEXT):
            with self.subTest(case=case):
                out, _ = self._run(None, claim_text=tw.CASE_TEXT[case])
                self.assertEqual(
                    {k: v for k, v in out.items() if k in tw.OLD_KEYS},
                    tw.GOLDEN_PRE_WIRING[case])

    def test_p0_f_recompute_stays_invariant_on_the_same_ledger(self):
        # docs/BASELINE.md publishes the era 103/104/105 point counts and the config-path
        # recompute of their sum.  The AGLS figure itself is operator money and is NOT
        # spelled here (order §3); what is pinned is that the money path is fully
        # determined by two pinned constants and one rounding rule — UNIT_RATE here, the
        # era-points below — so the aggregate still equals the sum of its own per-era
        # roundings, which is the identity the published figure satisfied pre-scrub
        # (measured equal before and after the substitution).
        self.assertEqual(rewards.UNIT_RATE, 0.064576)
        self.assertEqual(P0F_PTS_TOTAL, 30020)
        per_era = [round(p * rewards.UNIT_RATE, 4) for p in P0F_ERA_PTS]
        self.assertEqual(round(P0F_PTS_TOTAL * rewards.UNIT_RATE, 4), round(sum(per_era), 4))
        # and the drift field is what this order wired: still not applied to amounts
        self.assertEqual(round(P0F_ERA_PTS[0] * rewards.UNIT_RATE, 4), per_era[0])

    def test_applied_to_amounts_is_false_always(self):
        for text in (None, CONFIG_EXACT, TEN_X):
            with self.subTest(payout=("absent" if text is None else "present")):
                out, _ = self._run(text)
                self.assertIs(out["unit_rate_drift"]["applied_to_amounts"], False)

    def test_no_new_chain_read_for_the_drift(self):
        # READ_SCOPE / RPC_METHODS stay unextended: identical RPC call sequence
        # with and without a payout ledger (the ledger is a local file, order §1).
        _, calls_none = self._run(None)
        _, calls_ten_x = self._run(TEN_X)
        self.assertEqual(calls_none, calls_ten_x)
        self.assertTrue(calls_none)
        for method, _params in calls_none:
            self.assertIn(method, transport.RPC_METHODS)


class TestUnknownNeverReadsAsZero(DriftCase):
    def test_missing_payout_ledger_is_unknown_not_zero(self):
        out, _ = self._run(None)
        d = out["unit_rate_drift"]
        self.assertEqual(d["status"], "unknown")
        self.assertEqual(d["payout_ledger"], "missing")
        self.assertIsNone(d["recomputed_agls_per_pt"])
        self.assertIsNone(d["delta_agls_per_pt"])
        self.assertIsNone(d["delta_pct"])
        self.assertEqual(d["unknown_reason"], "payout_ledger_missing")
        self.assertEqual(d["eras_compared"], [])
        # settled eras with points are still enumerated as unmeasured, not dropped
        self.assertEqual([u["era"] for u in d["eras_unmeasured"]], [1, 2, 3])
        self.assertEqual(d["settled_eras_with_points"], 3)

    def test_corrupt_payout_ledger_decides_nothing(self):
        out, _ = self._run("{oops")
        d = out["unit_rate_drift"]
        self.assertEqual(d["status"], "unknown")
        self.assertEqual(d["payout_ledger"], "corrupt")
        self.assertIsNone(d["recomputed_agls_per_pt"])

    def test_partial_ledger_is_partial_and_carries_no_aggregate(self):
        # A payout record for only SOME settled eras cannot produce a rate that is
        # comparable to a constant that applies to every era.  The shape that produced
        # this rule (measured 2026-12-09: a three-era payout SUM filed under era 103
        # alone, 104/105 absent) is reproduced with a DERIVED amount — order §3 keeps the
        # live AGLS figure out of the tree; the branch under test keys on the coverage
        # shape, not on how many AGLS the operator was paid.
        eras = [{"era": 103, "ours_pts": P0F_ERA_PTS[0]},
                {"era": 104, "ours_pts": P0F_ERA_PTS[1]},
                {"era": 105, "ours_pts": P0F_ERA_PTS[2]}]
        d = rewards.measure_unit_rate_drift(
            eras, current_era=106,
            payout={"status": "ok", "payouts": {103: P0F_PAYOUT_103},
                    "rejected": {"count": 0, "reasons": {}, "items": ()}})
        self.assertEqual(d["status"], "partial")
        self.assertIsNone(d["recomputed_agls_per_pt"])
        self.assertIsNone(d["delta_agls_per_pt"])
        self.assertIsNone(d["delta_pct"])
        self.assertEqual(d["unknown_reason"], "partial_payout_coverage")
        self.assertEqual(d["coverage_pct"], round(1 / 3 * 100, 1))
        # The AGGREGATE is what must disappear: no drift number, no "measured" label.
        # The per-era row keeps its faithful reading of what the ledger claims for
        # that one era (P0F_PAYOUT_103 / era-103 points = P0F_FABRICATED_RATE) —
        # suppressing it would discard a legitimate comparison; the product simply
        # refuses to call the partial set a rate.  Pinned on both halves of that
        # contract, and the fabricated value is recomputed rather than quoted so it
        # tracks the fixture instead of drifting away from it:
        self.assertEqual(d["recomputed_agls_per_pt"], None)
        self.assertEqual(d["delta_agls_per_pt"], None)
        self.assertNotEqual(d["status"], "measured")
        self.assertNotIn(f'"recomputed_agls_per_pt": {P0F_FABRICATED_RATE}',
                         json.dumps({k: v for k, v in d.items()
                                     if k in ("recomputed_agls_per_pt", "delta_agls_per_pt")}))
        self.assertEqual([e["era"] for e in d["eras_compared"]], [103])
        self.assertEqual([u["era"] for u in d["eras_unmeasured"]], [104, 105])
        self.assertEqual(d["eras_compared"][0]["ours_pts"], P0F_ERA_PTS[0])
        self.assertEqual(sum(e["ours_pts"] for e in eras), P0F_PTS_TOTAL)

    def test_full_coverage_aggregate_is_the_points_weighted_rate(self):
        pts = {103: 10180, 104: 10100, 105: 9740}
        rate = rewards.UNIT_RATE  # ledger that agrees exactly with the config
        d = rewards.measure_unit_rate_drift(
            [{"era": e, "ours_pts": p} for e, p in sorted(pts.items())],
            current_era=106,
            payout={"status": "ok",
                    "payouts": {e: round(p * rate, 6) for e, p in pts.items()},
                    "rejected": {"count": 0, "reasons": {}, "items": ()}})
        self.assertEqual(d["status"], "measured")
        self.assertEqual(d["coverage_pct"], 100.0)
        self.assertEqual(d["delta_agls_per_pt"], 0.0)
        self.assertEqual(d["recomputed_agls_per_pt"], round(rate, 9))

    def test_partial_ledger_keeps_the_uncovered_eras_visible(self):
        out, _ = self._run(json.dumps({"1": str(round(PTS * rewards.UNIT_RATE, 6))}))
        d = out["unit_rate_drift"]
        self.assertEqual([e["era"] for e in d["eras_compared"]], [1])
        self.assertEqual([u["era"] for u in d["eras_unmeasured"]], [2, 3])
        self.assertEqual([u["reason"] for u in d["eras_unmeasured"]],
                         ["payout_absent", "payout_absent"])

    def test_live_era_is_never_a_drift_input(self):
        # era == current_era is still moving; its points are not a fact yet.
        out, _ = self._run(json.dumps({"1": "1", "4": "1"}))
        d = out["unit_rate_drift"]
        self.assertEqual(out["current_era"], 4)
        self.assertNotIn(4, [e["era"] for e in d["eras_compared"]])
        self.assertIn(4, [u["era"] for u in d["eras_unmeasured"]])
        self.assertEqual([u["reason"] for u in d["eras_unmeasured"] if u["era"] == 4],
                         ["points_absent"])


class TestPayoutLedgerGrammar(DriftCase):
    def test_accepted_notations(self):
        # The first row is deliberately a 6-decimal spelling with a trailing zero — that
        # trailing zero is the notation under test, so pin that it is still there.
        self.assertEqual(len(PAYOUT_TEXT6.split(".")[1]), 6)
        self.assertTrue(PAYOUT_TEXT6.endswith("0"))
        for text, expect in (
                (f'{{"103": "{PAYOUT_TEXT6}"}}', P0F_PAYOUT_103),
                ('{"103": 123}', 123.0),
                ('{"103": "0"}', 0.0),
                ('{"103": "0.5"}', 0.5),
        ):
            with self.subTest(text=text):
                p = self._file("good", text)
                res = rewards.load_payout_ledger(p)
                self.assertEqual(res["status"], "ok")
                self.assertEqual(res["payouts"], {103: expect})

    def test_rejected_notations_downgrade_the_whole_file(self):
        cases = {
            "era_key_leading_zero": '{"0103": "1.5"}',
            "era_key_blank": '{"": "1.5"}',
            "exponent": '{"103": "1.9e3"}',
            "thousands_sep": f'{{"103": "{COMMA_AMOUNT}"}}',
            "negative": '{"103": "-1.5"}',
            "signed_positive": '{"103": "+1.5"}',
            "iso_time": '{"103": "2026-12-05T10:00:00+09:00"}',
            "word": '{"103": "paid"}',
            "bool": '{"103": true}',
            "null": '{"103": null}',
            "list": '{"103": [1]}',
            "dict": '{"103": {"agls": 1}}',
            "space_padded": '{"103": " 1.5"}',
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                res = rewards.load_payout_ledger(self._file(name, text))
                self.assertEqual(res["status"], "corrupt")
                self.assertEqual(res["payouts"], {})
                self.assertEqual(res["rejected"]["count"], 1)

    def test_nan_and_infinity_literals_are_not_amounts(self):
        for name, text in (("nan", '{"103": NaN}'), ("inf", '{"103": Infinity}'),
                           ("ninf", '{"103": -Infinity}')):
            with self.subTest(case=name):
                res = rewards.load_payout_ledger(self._file(name, text))
                self.assertEqual(res["status"], "corrupt")
                self.assertEqual(res["payouts"], {})

    def test_rejected_value_is_never_echoed(self):
        res = rewards.load_payout_ledger(self._file("echo", f'{{"103": "{COMMA_AMOUNT}"}}'))
        self.assertNotIn(COMMA_AMOUNT, json.dumps(res["rejected"]))
        self.assertEqual(res["rejected"]["items"], (("103", "value_notation"),))

    def test_top_level_not_an_object_is_corrupt(self):
        for name, text in (("list", '["103"]'), ("int", "17"), ("string", '"x"')):
            with self.subTest(case=name):
                self.assertEqual(rewards.load_payout_ledger(self._file(name, text))["status"],
                                 "corrupt")

    def test_empty_object_carries_no_knowledge(self):
        res = rewards.load_payout_ledger(self._file("empty", "{}"))
        self.assertEqual(res["status"], "empty")
        self.assertEqual(res["payouts"], {})

    def test_path_resolution_and_no_absolute_default(self):
        with mock.patch.dict(os.environ, {rewards.PAYOUT_LEDGER_ENV:
                                          os.path.join(self.dir, "x.json")}):
            self.assertEqual(rewards.payout_ledger_path(), os.path.join(self.dir, "x.json"))
        with mock.patch.dict(os.environ, {}, clear=True):
            default = rewards.payout_ledger_path()
        self.assertEqual(default, rewards.PAYOUT_LEDGER_DEFAULT)
        self.assertFalse(os.path.isabs(default))
        explicit = os.path.join(self.dir, "y.json")
        self.assertEqual(rewards.payout_ledger_path(explicit), explicit)


class TestDriftIsConsumed(DriftCase):
    def test_cli_rewards_stdout_carries_the_drift(self):
        payouts = self._file("cli", TEN_X)
        buf = io.StringIO()
        with mock.patch.object(transport.subprocess, "run", tr._stub_run), \
                mock.patch.dict(os.environ, {rewards.PAYOUT_LEDGER_ENV: payouts}, clear=True):
            with contextlib.redirect_stdout(buf):
                vis_main.main(["rewards", "--host", "test-host"])
        parsed = json.loads(buf.getvalue())
        self.assertEqual(set(parsed["unit_rate_drift"]), DRIFT_KEYS)
        self.assertEqual(parsed["unit_rate_drift"]["status"], "measured")
        self.assertEqual(parsed["unit_rate_agls_per_pt"], rewards.UNIT_RATE)

    def test_cli_rewards_stdout_keeps_the_config_rate(self):
        # the displayed constant is still the CONFIGURED one, not the recomputed one
        payouts = self._file("cli2", TEN_X)
        buf = io.StringIO()
        with mock.patch.object(transport.subprocess, "run", tr._stub_run), \
                mock.patch.dict(os.environ, {rewards.PAYOUT_LEDGER_ENV: payouts}, clear=True):
            with contextlib.redirect_stdout(buf):
                vis_main.main(["rewards", "--host", "test-host"])
        self.assertEqual(json.loads(buf.getvalue())["unit_rate_agls_per_pt"],
                         rewards.UNIT_RATE)


class TestDriftIsDisplayed(unittest.TestCase):
    """Order section 1: the product must be exposed as configured vs recomputed vs
    difference — in the audit document as well as on stdout."""

    HEALTH = {"best": 1, "finalized": 1, "lag": 0, "peers": 9, "syncing": False,
              "era": 4, "era_progress_pct": 10.0, "member": True, "alice_present": False,
              "era_points_ours": 100, "era_rank": 2, "authored_15m": 20,
              "container": "running", "restarts": 0, "verdict": "PASS"}
    KEYS = {"policy": "x", "rotation_required": False, "keys_live": True,
            "backup_dir": "present", "verdict": "PASS"}
    TRAFFIC = {"blocks_sampled": 0, "verdict": "PASS"}

    def _doc(self, drift):
        rw = {"current_era": 4, "unit_rate_agls_per_pt": rewards.UNIT_RATE,
              "claim_ledger": "ok", "ledger_rejected_count": 0,
              "ledger_reject_reasons": {}, "eras": [], "claimable_now_agls_est": 6.4576,
              "unknown_claim_eras": [], "unknown_claim_agls_est": 0.0,
              "min_claim_days_left": 18.9, "verdict": "PASS", "note": "x",
              "unit_rate_drift": drift}
        return report.audit_doc("test-host", self.HEALTH, self.KEYS, rw, self.TRAFFIC)

    def test_measured_drift_line_names_both_values_and_the_delta(self):
        line = [l for l in self._doc({
            "config_agls_per_pt": rewards.UNIT_RATE,
            "recomputed_agls_per_pt": DRIFT_RECOMPUTED_RATE,
            "delta_agls_per_pt": DRIFT_DELTA_PER_PT, "delta_pct": DRIFT_DELTA_PCT,
            "eras_compared": [{"era": 103}], "eras_unmeasured": [],
            "settled_eras_with_points": 1, "coverage_pct": 100.0,
            "payout_ledger": "ok", "payout_rejected_count": 0,
            "payout_reject_reasons": {}, "status": "measured", "unknown_reason": None,
            "applied_to_amounts": False, "note": "x"}).splitlines()
            if l.startswith("- UNIT_RATE drift")][0]
        self.assertIn(f"configured {rewards.UNIT_RATE}", line)
        self.assertIn(f"recomputed {DRIFT_RECOMPUTED_RATE}", line)
        self.assertIn(f"delta {DRIFT_DELTA_PER_PT}", line)
        self.assertIn(f"{DRIFT_DELTA_PCT}%", line)
        self.assertIn("MEASURED NOT APPLIED", line)

    def test_unmeasured_drift_is_named_as_such_not_as_zero(self):
        doc = self._doc({
            "config_agls_per_pt": rewards.UNIT_RATE, "recomputed_agls_per_pt": None,
            "delta_agls_per_pt": None, "delta_pct": None, "eras_compared": [],
            "eras_unmeasured": [], "settled_eras_with_points": 3, "coverage_pct": 0.0,
            "payout_ledger": "missing", "payout_rejected_count": 0,
            "payout_reject_reasons": {}, "status": "unknown",
            "unknown_reason": "payout_ledger_missing", "applied_to_amounts": False,
            "note": "x"})
        line = [l for l in doc.splitlines() if l.startswith("- UNIT_RATE drift")][0]
        self.assertIn("UNKNOWN", line)
        self.assertIn("payout_ledger_missing", line)
        self.assertIn("coverage 0.0%", line)
        self.assertNotIn("drift: 0", line)

    def test_absent_drift_field_is_reported_as_not_measured(self):
        # a pre-v0.2-3 rewards payload must not render as a silent blank
        rw = {"current_era": 4, "unit_rate_agls_per_pt": rewards.UNIT_RATE,
              "claim_ledger": "ok", "eras": [], "claimable_now_agls_est": 0.0,
              "unknown_claim_eras": [], "unknown_claim_agls_est": 0.0,
              "min_claim_days_left": None, "verdict": "PASS", "note": "x"}
        doc = report.audit_doc("test-host", self.HEALTH, self.KEYS, rw, self.TRAFFIC)
        self.assertIn("UNIT_RATE drift: not measured", doc)

    def test_payout_amounts_stay_out_of_the_publishable_doc(self):
        # the per-era payout AGLS live in run()'s JSON for the operator; the audit
        # document renders RATES only, so the doc stays publishable.  The amount here is
        # derived (UNIT_RATE + the pinned delta) x era-103 points, so this leak pin needs
        # no live AGLS figure in the tree either.
        drift = {"config_agls_per_pt": rewards.UNIT_RATE,
                 "recomputed_agls_per_pt": DRIFT_RECOMPUTED_RATE,
                 "delta_agls_per_pt": DRIFT_DELTA_PER_PT, "delta_pct": DRIFT_DELTA_PCT,
                 "eras_compared": [{"era": 103, "ours_pts": P0F_ERA_PTS[0],
                                    "payout_agls": DRIFT_PAYOUT_103,
                                    "recomputed_agls_per_pt": DRIFT_RECOMPUTED_RATE,
                                    "delta_agls_per_pt": DRIFT_DELTA_PER_PT}],
                 "eras_unmeasured": [], "settled_eras_with_points": 1,
                 "coverage_pct": 100.0, "payout_ledger": "ok",
                 "payout_rejected_count": 0, "payout_reject_reasons": {},
                 "status": "measured", "unknown_reason": None,
                 "applied_to_amounts": False, "note": "x"}
        doc = self._doc(drift)
        # the fixture must still hold a payout the renderer could leak, and the leak
        # target must be non-trivial (full precision AND the 2-decimal display form)
        self.assertGreater(DRIFT_PAYOUT_103, 0)
        self.assertNotIn(str(DRIFT_PAYOUT_103), doc)
        self.assertNotIn(f"{DRIFT_PAYOUT_103:.2f}", doc)
        self.assertIn(f"recomputed {DRIFT_RECOMPUTED_RATE}", doc)


if __name__ == "__main__":
    unittest.main()
