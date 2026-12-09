"""VIS-V0.2-2B defect-A regressions: the alert expiry path honours the claim ledger.

Synthetic eras (105/106, temp-dir ledgers) — no measured operational figures.
Tests call the PRODUCTION functions (alert.evaluate / alert.claim_expiry /
rewards.classify_claim_state / rewards.load_claim_ledger); nothing here
reimplements the filter.  Every assertion is removal-sensitive: exact equality
on alarm lists, excluded lists, basis enumerations and full result key-sets —
a filter call deleted from alert.py reddens (a)/(b)/(c)/(d) here (proven by the
negative control in the order report), and dropping any exposed field reddens
the key-set checks.  stdlib unittest only (repo run command:
python -m unittest discover -s vis/tests -t .).
"""
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

from vis.modules import alert, rewards

CLEAN_HEALTH = {"member": True, "syncing": False, "peers": 10, "lag": 0, "authored_15m": 1}
CLEAN_KEYS = {"rotation_required": False}
CLEAN_TRAFFIC = {}


def _rewards_out(*era_rows):
    """Shape of a rewards.run() result as far as alert consumes it."""
    rows = [dict(r) for r in era_rows]
    days = [r["claim_days_left"] for r in rows if r.get("claim_days_left") is not None]
    return {"eras": rows, "min_claim_days_left": min(days) if days else None}


class AlertLedgerCase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="quip_v22b_")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def _evaluate(self, era_rows, ledger_text=None, name="ledger.json", via_env=False):
        # name separates absent-case paths so an earlier write in one test can't leak
        path = os.path.join(self.dir, name)
        if ledger_text is not None:
            with open(path, "w", encoding="utf-8") as f:
                f.write(ledger_text)
        rw = _rewards_out(*era_rows)
        if via_env:
            with mock.patch.dict(os.environ, {rewards.CLAIM_LEDGER_ENV: path}, clear=True):
                return alert.evaluate(CLEAN_HEALTH, CLEAN_KEYS, rw, CLEAN_TRAFFIC)
        return alert.evaluate(CLEAN_HEALTH, CLEAN_KEYS, rw, CLEAN_TRAFFIC, ledger_path=path)

    def _claim_rows(self, *pairs):
        return [{"era": era, "claim_days_left": days, "ours_pts": 100} for era, days in pairs]


class TestExpiryFilter(AlertLedgerCase):
    def test_claimed_excluded_unclaimed_kept_same_ledger(self):
        # ONE ledger file, opposite directions: 105 confirmed claimed (2.0d,
        # would alarm unfiltered) vs 106 ledger-absent = unclaimed (3.0d).
        out = self._evaluate(self._claim_rows((105, 2.0), (106, 3.0)),
                             json.dumps({"105": "2026-12-08T10:00:00+09:00"}))
        self.assertEqual(out["alarms"],
                         [("ACTION", "claim-window-expiring era 106 in 3.0d [ledger]")])
        ce = out["claim_expiry"]
        self.assertEqual(ce["ledger"], "ok")
        self.assertEqual(ce["min_days_left"], 3.0)  # 105's 2.0d must NOT drive it
        self.assertEqual(ce["candidates"], [{"era": 106, "days_left": 3.0, "basis": "ledger"}])
        self.assertEqual(ce["excluded_claimed"], [{"era": 105, "days_left": 2.0, "basis": "ledger"}])
        self.assertEqual(ce["excluded_count"], 1)

    def test_all_expiring_eras_claimed_raises_nothing_yet_reports_exclusions(self):
        out = self._evaluate(self._claim_rows((105, 2.0)),
                             json.dumps({"105": "t"}), name="all.json")
        self.assertEqual(out["alarms"], [])
        self.assertEqual(out["level"], "OK")
        self.assertEqual(out["exit"], 0)
        # reduction is never silent: the excluded era stays visible in the result
        self.assertEqual(out["claim_expiry"]["excluded_count"], 1)
        self.assertEqual(out["claim_expiry"]["excluded_claimed"],
                         [{"era": 105, "days_left": 2.0, "basis": "ledger"}])
        self.assertIsNone(out["claim_expiry"]["min_days_left"])

    def test_unknown_basis_eras_keep_alerting_and_are_enumerated(self):
        # empty JSON object carries no knowledge -> every era UNKNOWN, still a
        # candidate, basis listed per era (separate assertion from claimed).
        out = self._evaluate(self._claim_rows((105, 2.0), (106, 3.5)),
                             "{}", name="empty.json")
        ce = out["claim_expiry"]
        self.assertEqual(ce["ledger"], "empty")
        self.assertEqual([c["basis"] for c in ce["candidates"]], ["unknown", "unknown"])
        self.assertEqual([c["era"] for c in ce["candidates"]], [105, 106])
        self.assertEqual(ce["excluded_claimed"], [])
        self.assertEqual(ce["excluded_count"], 0)
        self.assertEqual(out["alarms"],
                         [("ACTION", "claim-window-expiring era 105 in 2.0d [unknown]")])

    def test_corrupt_ledger_distrusts_not_optimistic(self):
        # era 105 WOULD be claimed if the file parsed; corruption strips that
        # knowledge, so 105 must NOT be excluded — the alarm survives (no
        # optimistic pass), exactly rewards' degraded direction.
        out = self._evaluate(self._claim_rows((105, 2.0), (106, 3.0)), "{oops", name="bad.json")
        ce = out["claim_expiry"]
        self.assertEqual(ce["ledger"], "corrupt")
        self.assertEqual(ce["excluded_claimed"], [])
        self.assertEqual(ce["excluded_count"], 0)
        self.assertEqual(ce["min_days_left"], 2.0)
        self.assertEqual(out["alarms"],
                         [("ACTION", "claim-window-expiring era 105 in 2.0d [unknown]")])

    def test_missing_ledger_same_direction_as_corrupt(self):
        out = self._evaluate(self._claim_rows((105, 2.0), (106, 3.0)), None, name="absent.json")
        ce = out["claim_expiry"]
        self.assertEqual(ce["ledger"], "missing")
        self.assertEqual(ce["excluded_claimed"], [])
        self.assertEqual(ce["excluded_count"], 0)
        self.assertEqual([c["basis"] for c in ce["candidates"]], ["unknown", "unknown"])
        self.assertEqual(out["alarms"],
                         [("ACTION", "claim-window-expiring era 105 in 2.0d [unknown]")])

    def test_rows_without_countdown_are_not_candidates(self):
        # current-era row (days None) and pruned/absent row: never counted in
        # either list; a claimed past era still alarms nothing.
        out = self._evaluate([{"era": 107, "ours_pts": 100},
                              {"era": 104, "state": "pruned/absent"},
                              {"era": 105, "claim_days_left": 2.0, "ours_pts": 100}],
                             json.dumps({"105": "t"}), name="nodyn.json")
        self.assertEqual(out["claim_expiry"]["candidates"], [])
        self.assertEqual(out["claim_expiry"]["excluded_count"], 1)
        self.assertEqual(out["alarms"], [])

    def test_zero_day_expiry_is_kept_not_skipped(self):
        # the raw rewards countdown skipped falsy 0.0 days; suppressing a
        # same-day expiry would be the optimistic direction — must still alarm.
        out = self._evaluate(self._claim_rows((105, 0.0)),
                             json.dumps({}), name="zero.json")
        self.assertEqual(out["claim_expiry"]["min_days_left"], 0.0)
        self.assertEqual(out["alarms"],
                         [("ACTION", "claim-window-expiring era 105 in 0.0d [unknown]")])

    def test_ledger_path_resolved_by_shared_rule_not_only_explicit_arg(self):
        # no ledger_path argument: QUIP_CLAIM_LEDGER must drive the verdict,
        # proving alert uses rewards' path resolution instead of its own.
        out = self._evaluate(self._claim_rows((105, 2.0), (106, 3.0)),
                             json.dumps({"105": "t"}), name="env.json", via_env=True)
        self.assertEqual(out["claim_expiry"]["excluded_claimed"],
                         [{"era": 105, "days_left": 2.0, "basis": "ledger"}])
        self.assertEqual(out["alarms"],
                         [("ACTION", "claim-window-expiring era 106 in 3.0d [ledger]")])


class TestSharedVerdict(AlertLedgerCase):
    def test_alert_imports_rewards_functions_untouched(self):
        # a copy of the verdict in alert.py — this order's relapse shape — fails
        # identity, even if behaviour matched for now.
        self.assertIs(alert.load_claim_ledger, rewards.load_claim_ledger)
        self.assertIs(alert.classify_claim_state, rewards.classify_claim_state)

    def test_classify_claim_state_truth_table(self):
        self.assertEqual(rewards.classify_claim_state(5, "ok", frozenset({5})),
                         ("claimed", "ledger"))
        self.assertEqual(rewards.classify_claim_state(6, "ok", frozenset({5})),
                         ("unclaimed", "ledger"))
        for status in ("empty", "missing", "corrupt"):
            with self.subTest(status=status):
                self.assertEqual(rewards.classify_claim_state(5, status, frozenset({5})),
                                 ("unknown", "unknown"))


class TestAlertOutputShape(AlertLedgerCase):
    def test_result_and_claim_expiry_keysets_are_exact(self):
        out = self._evaluate(self._claim_rows((105, 2.0), (106, 3.0)),
                             json.dumps({"105": "t"}), name="keys.json")
        self.assertEqual(set(out), {"level", "alarms", "exit", "claim_expiry"})
        self.assertEqual(set(out["claim_expiry"]),
                         {"ledger", "min_days_left", "candidates",
                          "excluded_claimed", "excluded_count"})
        for row in out["claim_expiry"]["candidates"] + out["claim_expiry"]["excluded_claimed"]:
            self.assertEqual(set(row), {"era", "days_left", "basis"})


if __name__ == "__main__":
    unittest.main()
