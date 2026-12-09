"""VIS-V0.2-2C defect-B regressions: load_claim_ledger binds the ledger schema.

Defect B: the v0.2-2 loader accepted ANY non-empty string as a claim-confirmed
value, so amount-shaped strings read as claimed.  These tests pin the schema
binding — closed value grammar (ISO-8601 time | opaque token; the only two
notations the project's fixtures record — the repo has no ledger writer),
canonical-decimal era keys, per-item rejection with count + reason categories
on the result's .rejected telemetry, and whole-file downgrade to "corrupt".

Fixtures are SYNTHETIC (temp-dir ledgers, era 1-4 via the shared test_rewards
RPC stub) — no measured operational values.  Every assertion is exact-equality
(removal-sensitive): a widened grammar, a dropped telemetry field, or a
rejection that leaks into `claimed` all redden here.  The 2-value unpack
contract of the pinned v0.2-2 regressions is asserted as preserved.
stdlib unittest only (repo run: python -m unittest discover -s vis/tests -t .).
"""
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

from vis.core import transport
from vis.modules import rewards
from vis.tests import test_rewards as tr

ZERO_TELEMETRY = {"count": 0, "reasons": {}, "items": ()}


class LedgerSchemaCase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="quip_v22c_")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def _write(self, text, name="ledger.json"):
        p = os.path.join(self.dir, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        return p

    def _load(self, obj, name="ledger.json"):
        return rewards.load_claim_ledger(self._write(json.dumps(obj), name))


class TestValueGrammar(LedgerSchemaCase):
    def test_amount_shaped_value_rejected_and_file_corrupt(self):
        # the defect-B signature: amounts must never read as confirmations.
        for value in ("6.4576", "1000", "-5.25", "1e3", "  42  "):
            with self.subTest(value=value):
                res = self._load({"105": value}, "amount.json")
                status, claimed = res
                self.assertEqual(status, "corrupt")
                self.assertEqual(claimed, frozenset())
                self.assertEqual(res.rejected,
                                 {"count": 1, "reasons": {"value_amount": 1},
                                  "items": (("105", "value_amount"),)})

    def test_non_string_values_rejected_as_type_not_absorbed(self):
        # true/false/1/0/null/list/dict are NOT admitted notations (order §2.1):
        # each stays a rejection with its own category.
        for value in (True, False, 1, 0, 1.5, None, [], {"a": 1}):
            with self.subTest(value=repr(value)):
                res = self._load({"105": value}, "vtype.json")
                status, claimed = res
                self.assertEqual((status, claimed), ("corrupt", frozenset()))
                self.assertEqual(res.rejected,
                                 {"count": 1, "reasons": {"value_type": 1},
                                  "items": (("105", "value_type"),)})

    def test_allowed_notations_are_exactly_the_recorded_two(self):
        # ISO-8601 claim times (as fixtures write them) + opaque tokens.
        led = {"1": "2026-12-05T10:00:00+09:00",
               "2": "2026-12-06T09:00:00Z",
               "3": "2026-12-07T08:30:00.500-05:30",
               "4": "2026-12-08T10:00:00",
               "5": "t", "6": "t1", "7": "claim-84", "8": "rec_12"}
        res = self._load(led, "allowed.json")
        status, claimed = res
        self.assertEqual(status, "ok")
        self.assertEqual(claimed, frozenset(range(1, 9)))
        self.assertEqual(res.rejected, ZERO_TELEMETRY)

    def test_notation_boundaries_rejected(self):
        # strings that are neither grammar: blank, amount-with-junk, date-only,
        # punctuated.  (Binding is notation-shape; calendar validity of an
        # ISO-shaped string is the writer's domain outside this repo.)
        for value in ("", "   ", "12.5 AGLS", "2026-12-05", "1,234",
                      "12.5%", "now!", "T10:00:00Z"):
            with self.subTest(value=repr(value)):
                res = self._load({"105": value}, "bound.json")
                status, claimed = res
                self.assertEqual((status, claimed), ("corrupt", frozenset()))
                self.assertEqual(res.rejected,
                                 {"count": 1, "reasons": {"value_notation": 1},
                                  "items": (("105", "value_notation"),)})


class TestEraKeyGrammar(LedgerSchemaCase):
    def test_non_canonical_era_keys_rejected(self):
        # policy (b): json keys are necessarily strings, so a key is accepted
        # only in CANONICAL decimal form — leading zeros ("0105") were accepted
        # by v0.2-2's isdigit and are now rejected; nothing new is accepted.
        for key in ("0105", "-5", "5.0", " 5", "", "1a", "١٠", "+7", "1_0"):
            with self.subTest(key=repr(key)):
                res = self._load({key: "t"}, "ekey.json")
                status, claimed = res
                self.assertEqual((status, claimed), ("corrupt", frozenset()))
                self.assertEqual(res.rejected,
                                 {"count": 1, "reasons": {"era_key": 1},
                                  "items": ((key, "era_key"),)})

    def test_zero_and_plain_integers_normalize_to_ints(self):
        res = self._load({"0": "t0", "7": "2026-12-05T10:00:00+09:00"}, "eok.json")
        status, claimed = res
        self.assertEqual(status, "ok")
        self.assertEqual(claimed, frozenset({0, 7}))
        self.assertTrue(all(isinstance(e, int) for e in claimed))


class TestTelemetryAndContract(LedgerSchemaCase):
    def test_mixed_corruption_enumerates_every_rejected_item(self):
        # one valid entry does not rescue the file; all four bad entries are
        # individually recorded — which eras dropped and why (defect-B traceability).
        res = self._load({"1": "t1", "007": "t", "8": "6.4576",
                          "9": True, "10": "12.5 AGLS"}, "mixed.json")
        status, claimed = res
        self.assertEqual(status, "corrupt")
        self.assertEqual(claimed, frozenset(),
                         "a rejected ledger must not leak ANY era as claimed")
        self.assertEqual(res.rejected,
                         {"count": 4,
                          "reasons": {"era_key": 1, "value_amount": 1,
                                      "value_type": 1, "value_notation": 1},
                          "items": (("007", "era_key"), ("8", "value_amount"),
                                    ("9", "value_type"), ("10", "value_notation"))})

    def test_rejected_telemetry_never_echoes_the_poisoned_value(self):
        res = self._load({"105": "6.4576"}, "noecho.json")
        blob = repr(res.rejected)
        self.assertNotIn("6.4576", blob)

    def test_two_value_unpack_contract_preserved(self):
        # the pinned v0.2-2 call sites (`status, claimed = load_claim_ledger(p)`
        # in rewards.run, alert.claim_expiry, test_rewards) must keep binding.
        res = self._load({"3": "t"}, "unpack.json")
        self.assertEqual(len(res), 2)
        status, claimed = res
        self.assertEqual((status, claimed), ("ok", frozenset({3})))
        self.assertEqual(set(res.rejected), {"count", "reasons", "items"})
        missing = rewards.load_claim_ledger(os.path.join(self.dir, "absent.json"))
        self.assertEqual(tuple(missing), ("missing", frozenset()))
        self.assertEqual(missing.rejected, ZERO_TELEMETRY)
        unparsable = self._write("{oops", "bad.json")
        res2 = rewards.load_claim_ledger(unparsable)
        self.assertEqual(tuple(res2), ("corrupt", frozenset()))
        self.assertEqual(res2.rejected, ZERO_TELEMETRY)  # pre-entry fault: no items


class TestDownstreamDirection(unittest.TestCase):
    """Schema rejection must only ever move eras to UNKNOWN, never to claimed."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="quip_v22c_run_")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def _run(self, ledger_text):
        path = os.path.join(self.dir, "ledger.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(ledger_text)
        with mock.patch.object(transport.subprocess, "run", tr._stub_run), \
                mock.patch.dict(os.environ, {}, clear=True):
            return rewards.run("test-host", lookback=tr.CUR_ERA - 1, ledger_path=path)

    def test_rejection_never_grows_claimable(self):
        clean = self._run(json.dumps({"1": "t1"}))
        tainted = self._run(json.dumps({"1": "t1", "2": "6.4576"}))
        self.assertEqual(clean["claim_ledger"], "ok")
        self.assertEqual([e["claim_state"] for e in tainted["eras"]].count("claimed"), 0)
        self.assertEqual(tainted["claim_ledger"], "corrupt")
        # numeric direction: the schema check can only SHRINK the claimed set
        # (1 -> 0 here) and the claimable total (2 eras -> none); the dropped
        # eras reappear as UNKNOWN, enumerated with their estimates.
        self.assertLess(tainted["claimable_now_agls_est"],
                        clean["claimable_now_agls_est"])
        self.assertEqual(tainted["claimable_now_agls_est"], 0.0)
        self.assertEqual(clean["claimable_now_agls_est"], tr._est(2))
        self.assertEqual(tainted["unknown_claim_eras"],
                         [{"era": e, "est_agls": tr._est(1)} for e in (1, 2, 3)])
        self.assertEqual(tainted["unknown_claim_agls_est"], tr._est(3))
        self.assertTrue(tainted["verdict"].startswith("WATCH"))

    def test_valid_ledger_behavior_unchanged_end_to_end(self):
        # normal ledger (the two recorded notations) drives the same verdicts
        # v0.2-2 produced: membership decides claimed/unclaimed off the ledger.
        out = self._run(json.dumps({"1": "2026-12-05T10:00:00+09:00",
                                    "3": "t3"}))
        self.assertEqual(out["claim_ledger"], "ok")
        self.assertEqual([(e["era"], e["claim_state"]) for e in out["eras"]],
                         [(1, "claimed"), (2, "unclaimed"), (3, "claimed"),
                          (4, "unclaimed")])
        self.assertEqual(out["claimable_now_agls_est"], tr._est(1))
        self.assertEqual(out["unknown_claim_eras"], [])


if __name__ == "__main__":
    unittest.main()
