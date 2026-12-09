"""V2-1 claim-registry regressions (order VIS-V0.2-2-V21-CLAIM-REGISTRY).

Fixtures are SYNTHETIC (era 1-4, 100 pts/era, temp-dir ledgers) — no measured
operational figures.  The guard stack is NOT mocked away: rpc() calls run the real
transport guards, only subprocess.run is stubbed (same pattern as test_transport).
Every assertion that must catch REMOVAL of the filter/UNKNOWN branch uses exact
equality (==), not subset/membership alone.
"""
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

from vis.core import transport
from vis.core.encoding import storage_key
from vis.modules import report, rewards
from vis.tests.map_keys import erp_map_key

QUIPSTACY = "1725486ac9f4422efd4e4e09bba38bacc768ce2fa134643da817cfcebf9d3cac"
OTHER = "ab" * 32
CUR_ERA = 4
PTS = 100  # ours, synthetic
# Derived with the repo encoder (order VIS-V0.2-3f section 1): the twox64Concat tail
# xxh64(era LE) + era LE, not the voided prefix + 8-hex spelling these fixtures used
# to carry.  Spelled as a literal, a hasher change would have kept this file green.
ERA_KEYS = [erp_map_key(era) for era in range(1, CUR_ERA + 1)]


def _erp_blob(pts):
    total = (pts + 200).to_bytes(4, "little")
    rows = bytes.fromhex(QUIPSTACY) + pts.to_bytes(4, "little")
    rows += bytes.fromhex(OTHER) + (200).to_bytes(4, "little")
    return "0x" + (total + bytes([2 << 2]) + rows).hex()


def _stub_run(cmd, **kw):
    payload = json.loads(kw["input"].decode())
    method, params = payload["method"], payload["params"]
    if method == "state_getStorage" and params == [storage_key("Staking", "CurrentEra")]:
        result = "0x" + CUR_ERA.to_bytes(4, "little").hex()
    elif method == "state_getKeysPaged":
        result = ERA_KEYS
    elif method == "state_getStorage":
        result = _erp_blob(PTS)
    else:
        raise AssertionError(f"unexpected rpc in fixture: {method} {params!r}")
    out = json.dumps({"jsonrpc": "2.0", "id": 1, "result": result}).encode()

    class P:
        returncode = 0
        stderr = b""
        stdout = out
    return P


def _est(eras_count):
    return round(eras_count * PTS * rewards.UNIT_RATE, 4)


class TestLedgerLoader(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="quip_v21_")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def _write(self, text, name="ledger.json"):
        p = os.path.join(self.dir, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        return p

    def test_ok_ledger_returns_era_ints(self):
        p = self._write(json.dumps({"103": "2026-12-05T10:00:00+09:00",
                                    "104": "2026-12-06T09:00:00+09:00"}))
        status, claimed = rewards.load_claim_ledger(p)
        self.assertEqual(status, "ok")
        self.assertEqual(claimed, frozenset({103, 104}))

    def test_missing_file_is_a_status_not_an_exception(self):
        status, claimed = rewards.load_claim_ledger(os.path.join(self.dir, "absent.json"))
        self.assertEqual((status, claimed), ("missing", frozenset()))

    def test_corrupt_and_empty_forms_never_raise(self):
        cases = {
            "not_json": "{oops",
            "top_level_list": '["103"]',
            "top_level_int": "17",
            "era_key_not_digits": '{"1a": "t"}',
            "era_key_unicode_digits": '{"١٠": "t"}',
            "time_not_string": '{"103": 123}',
            "time_blank": '{"103": "   "}',
        }
        for name, text in cases.items():
            with self.subTest(form=name):
                status, claimed = rewards.load_claim_ledger(self._write(text, name + ".json"))
                self.assertEqual((status, claimed), ("corrupt", frozenset()))

    def test_empty_object_carries_no_knowledge(self):
        status, claimed = rewards.load_claim_ledger(self._write("{}"))
        self.assertEqual((status, claimed), ("empty", frozenset()))

    def test_path_resolution_env_then_default(self):
        with mock.patch.dict(os.environ, {rewards.CLAIM_LEDGER_ENV: os.path.join(self.dir, "x.json")}):
            self.assertEqual(rewards.claim_ledger_path(), os.path.join(self.dir, "x.json"))
        with mock.patch.dict(os.environ, {}, clear=True):
            default = rewards.claim_ledger_path()
        self.assertEqual(default, rewards.CLAIM_LEDGER_DEFAULT)
        self.assertFalse(os.path.isabs(default))  # order §2: no hardcoded absolute path
        explicit = os.path.join(self.dir, "y.json")
        self.assertEqual(rewards.claim_ledger_path(explicit), explicit)


class TestClaimFilter(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="quip_v21_run_")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def _run(self, ledger_text=None):
        # absent-case gets its own path so an earlier write in the same test can't leak
        path = os.path.join(self.dir, "ledger.json" if ledger_text is not None else "absent.json")
        if ledger_text is not None:
            with open(path, "w", encoding="utf-8") as f:
                f.write(ledger_text)
        with mock.patch.object(transport.subprocess, "run", _stub_run), \
                mock.patch.dict(os.environ, {}, clear=True):
            return rewards.run("test-host", lookback=CUR_ERA - 1, ledger_path=path)

    def test_confirmed_claimed_eras_leave_claimable(self):
        out = self._run(json.dumps({"1": "t1", "3": "t3"}))
        self.assertEqual(out["claim_ledger"], "ok")
        self.assertEqual([(e["era"], e["claim_state"]) for e in out["eras"]],
                         [(1, "claimed"), (2, "unclaimed"), (3, "claimed"), (4, "unclaimed")])
        self.assertEqual([e["claim_basis"] for e in out["eras"]], ["ledger"] * 4)
        # era 2 is the only unclaimed past era with points: exact sum, removal-sensitive.
        self.assertEqual(out["claimable_now_agls_est"], _est(1))
        self.assertEqual(out["unknown_claim_eras"], [])
        self.assertEqual(out["unknown_claim_agls_est"], 0.0)
        # claimed rows keep their estimate (visible, just not claimable-counted)
        self.assertEqual(out["eras"][0]["est_agls"], _est(1))

    def test_unknown_eras_are_enumerated_individually_not_zeroed(self):
        out = self._run(None)  # file absent -> missing
        self.assertEqual(out["claim_ledger"], "missing")
        self.assertEqual([e["claim_state"] for e in out["eras"]], ["unknown"] * 4)
        self.assertEqual([e["claim_basis"] for e in out["eras"]], ["unknown"] * 4)
        # exact enumeration: (era, est) pairs, NOT a subset claim (removal-sensitive)
        self.assertEqual(out["unknown_claim_eras"],
                         [{"era": 1, "est_agls": _est(1)},
                          {"era": 2, "est_agls": _est(1)},
                          {"era": 3, "est_agls": _est(1)}])
        for era in (1, 2, 3):
            self.assertIn(era, [u["era"] for u in out["unknown_claim_eras"]])
        self.assertEqual(out["unknown_claim_agls_est"], _est(3))

    def test_totals_not_inflated_by_unknown(self):
        out_ok = self._run(json.dumps({"1": "t1"}))
        self.assertEqual(out_ok["claimable_now_agls_est"], _est(2))  # eras 2,3
        out_unknown = self._run(None)
        self.assertEqual(out_unknown["claimable_now_agls_est"], 0.0)  # never inflated
        self.assertEqual(out_unknown["unknown_claim_agls_est"], _est(3))  # kept separate
        self.assertNotEqual(out_unknown["claimable_now_agls_est"],
                            out_unknown["unknown_claim_agls_est"])
        self.assertTrue(out_unknown["verdict"].startswith("WATCH — claim state unverified (ledger missing)"))

    def test_corrupt_ledger_degrades_to_unknown_without_exception(self):
        out = self._run("{broken")
        self.assertEqual(out["claim_ledger"], "corrupt")
        self.assertEqual(out["claimable_now_agls_est"], 0.0)
        self.assertEqual(out["unknown_claim_agls_est"], _est(3))
        self.assertTrue(out["verdict"].startswith("WATCH"))

    def test_output_keyset_is_exact(self):
        out = self._run(json.dumps({"1": "t1"}))
        # v0.2-2C telemetry fields joined this EXACT-equality pin (== kept, not
        # weakened to a subset): dropping either key from run() reddens here.
        self.assertEqual(set(out), {"current_era", "unit_rate_agls_per_pt", "claim_ledger",
                                    "ledger_rejected_count", "ledger_reject_reasons",
                                    "eras", "claimable_now_agls_est", "unknown_claim_eras",
                                    "unknown_claim_agls_est", "min_claim_days_left",
                                    # v0.2-3 UNIT_RATE drift joined the same way: pure
                                    # addition (+N, 0 deletions), == retained.
                                    "unit_rate_drift",
                                    "verdict", "note"})
        self.assertEqual(set(out["eras"][1]), {"era", "network_total", "progress_pct",
                                               "ours_pts", "rank", "est_agls",
                                               "claim_deadline_era", "claim_days_left",
                                               "claim_state", "claim_basis"})


class TestReportClaimRendering(unittest.TestCase):
    def _doc(self, rewards_out):
        h = {"best": 0, "finalized": 0, "lag": 0, "peers": 0, "syncing": False, "era": CUR_ERA,
             "era_progress_pct": 0.0, "member": True, "alice_present": False,
             "era_points_ours": PTS, "era_rank": 2, "authored_15m": 0,
             "container": "running", "restarts": 0, "verdict": "PASS"}
        k = {"policy": "x", "rotation_required": False, "keys_live": True, "backup_dir": "present",
             "verdict": "PASS"}
        t = {"blocks_sampled": 0, "empty_share_pct": 0.0, "mean_extrinsics": 0.0,
             "max_extrinsics": 0, "batch_blocks_ge50": [], "verdict": "PASS"}
        return report.audit_doc("test-host", h, k, rewards_out, t)

    def test_ok_ledger_categories_render(self):
        out = {
            "current_era": CUR_ERA, "unit_rate_agls_per_pt": rewards.UNIT_RATE,
            "claim_ledger": "ok",
            "eras": [
                {"era": 1, "network_total": 300, "progress_pct": 0.4, "ours_pts": PTS,
                 "rank": 2, "est_agls": _est(1), "claim_deadline_era": 85,
                 "claim_days_left": 18.7, "claim_state": "claimed", "claim_basis": "ledger"},
                {"era": 2, "network_total": 300, "progress_pct": 0.4, "ours_pts": PTS,
                 "rank": 2, "est_agls": _est(1), "claim_deadline_era": 86,
                 "claim_days_left": 20.0, "claim_state": "unclaimed", "claim_basis": "ledger"},
            ],
            "claimable_now_agls_est": _est(1), "unknown_claim_eras": [],
            "unknown_claim_agls_est": 0.0, "min_claim_days_left": 18.7,
            "verdict": "PASS", "note": "x",
        }
        doc = self._doc(out)
        self.assertIn("| 1 | 100 | 2 | 6.4576 | 18.7 | claimed [ledger-confirmed] |", doc)
        self.assertIn("| 2 | 100 | 2 | 6.4576 | 20.0 | unclaimed [ledger-absent] |", doc)
        self.assertIn("- claim source: ok", doc)
        self.assertIn("- UNKNOWN claim state: none", doc)
        self.assertIn("| era | ours pts | rank | est AGLS | days to expire | claim |", doc)

    def test_unknown_eras_render_in_a_separate_line(self):
        out = {
            "current_era": CUR_ERA, "unit_rate_agls_per_pt": rewards.UNIT_RATE,
            "claim_ledger": "missing",
            "eras": [
                {"era": 1, "network_total": 300, "progress_pct": 0.4, "ours_pts": PTS,
                 "rank": 2, "est_agls": _est(1), "claim_deadline_era": 85,
                 "claim_days_left": 18.7, "claim_state": "unknown", "claim_basis": "unknown"},
                {"era": 2, "state": "pruned/absent"},
            ],
            "claimable_now_agls_est": 0.0,
            "unknown_claim_eras": [{"era": 1, "est_agls": _est(1)}],
            "unknown_claim_agls_est": _est(1), "min_claim_days_left": 18.7,
            "verdict": "WATCH", "note": "x",
        }
        doc = self._doc(out)
        self.assertIn("| 1 | 100 | 2 | 6.4576 | 18.7 | unknown |", doc)
        self.assertIn("| 2 | pruned | - | - | - | - |", doc)
        self.assertIn("- claim source: missing", doc)
        self.assertIn("- UNKNOWN claim state (not counted as 0, excluded from claimable_now): "
                      "era 1 est 6.4576 AGLS [sum 6.4576 AGLS]", doc)
        self.assertNotIn("2026-12-05", doc)  # ledger times/values must not surface


if __name__ == "__main__":
    unittest.main()
