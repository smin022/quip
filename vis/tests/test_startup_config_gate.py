"""Startup config gate regressions (order CODELI-QUIP-V03-D4 section 1-2).

vis/__main__.py must check the five order-listed constants BEFORE running anything:
a failed config exits nonzero with a one-line cause naming items only — never a
partial run.  The check itself is a pure function (arguments in, name list out, no
global consumption), so conditions 1-5 are fired here on TAMPERED ARGUMENTS; the
repo's real constants stay frozen and are asserted only as the pass case.
"""
import contextlib
import io
import json
import unittest
from unittest import mock

from vis import __main__ as vis_main
from vis.core import transport
from vis.modules import rewards, traffic


def _tampered(**over):
    """A deliberately synthetic good argument set with one condition broken per case.

    Values here are fake fixtures for the pure function, not the repo's constants —
    the real-config pass case lives in test_live_constants_pass_the_gate_they_guard.
    """
    args = dict(unit_rate=0.05, seconds_per_block=6, era_seconds=3360 * 6,
                blocks_per_era=3360,
                map_key_bindings={("Staking", "ErasRewardPoints"):
                                  {"hasher": "twox64Concat", "key_bytes": 4}},
                read_scope=(("Session", "Validators", "plain"),
                            ("Staking", "CurrentEra", "plain"),
                            ("Staking", "ErasRewardPoints", "map")))
    args.update(over)
    return args


class TestConfigIntegrityPure(unittest.TestCase):
    def test_normal_config_yields_no_failures(self):
        self.assertEqual(vis_main.config_integrity_failures(**_tampered()), [])

    def test_live_constants_pass_the_gate_they_guard(self):
        # The wiring in main() reads THESE module values; the pass case that keeps every
        # existing CLI test green is the real config, not only a fixture copy of it.
        self.assertEqual(vis_main.config_integrity_failures(
            rewards.UNIT_RATE, traffic.SECONDS_PER_BLOCK, traffic.ERA_SECONDS,
            traffic.BLOCKS_PER_ERA, transport.MAP_KEY_BINDINGS, transport.READ_SCOPE), [])

    def test_condition1_unit_rate_nonpositive_names_only_unit_rate(self):
        for bad in (0, -0.05):
            with self.subTest(unit_rate=type(bad).__name__):
                self.assertEqual(
                    vis_main.config_integrity_failures(**_tampered(unit_rate=bad)),
                    ["UNIT_RATE"])

    def test_condition2_seconds_per_block_nonpositive_names_only_it(self):
        # era_seconds moves WITH the block rate (ERA_SECONDS is DERIVED from it in
        # traffic.py), so tamper both consistently — otherwise condition 3 fires as a
        # shadow of condition 2 and the name list no longer isolates the defect.
        self.assertEqual(vis_main.config_integrity_failures(
            **_tampered(seconds_per_block=0, era_seconds=0)), ["SECONDS_PER_BLOCK"])

    def test_condition3_era_seconds_mismatch_names_only_era_seconds(self):
        self.assertEqual(vis_main.config_integrity_failures(
            **_tampered(era_seconds=3360 * 6 + 1)), ["ERA_SECONDS"])

    def test_condition4_unknown_hasher_names_map_key_bindings(self):
        bad = {("Staking", "ErasRewardPoints"): {"hasher": "xxhash64_be", "key_bytes": 4}}
        self.assertEqual(vis_main.config_integrity_failures(
            **_tampered(map_key_bindings=bad)), ["MAP_KEY_BINDINGS"])

    def test_condition5_duplicate_read_scope_pair_names_read_scope(self):
        dup = (("Session", "Validators", "plain"),
               ("Staking", "CurrentEra", "plain"),
               ("Staking", "CurrentEra", "map"))
        self.assertEqual(
            vis_main.config_integrity_failures(**_tampered(read_scope=dup)),
            ["READ_SCOPE"])

    def test_failure_names_quote_no_values(self):
        # The report line is built from these names, so the names themselves must carry
        # no digit and no borrowed value fragment (same convention as the transport
        # denial messages: dimension only, never the rejected value).
        failures = vis_main.config_integrity_failures(**_tampered(
            unit_rate=0, seconds_per_block=0, era_seconds=1,
            map_key_bindings={("X", "Y"): {"hasher": "sha256Concat", "key_bytes": 9}},
            read_scope=(("A", "B", "plain"), ("A", "B", "plain"))))
        self.assertEqual(len(failures), 5)
        for name in failures:
            self.assertFalse(any(c.isdigit() for c in name), name)


class TestMainFailFast(unittest.TestCase):
    def test_main_refuses_to_run_on_tampered_config(self):
        # Partial execution is forbidden: nonzero rc, zero wire calls, zero stdout
        # document, and exactly one cause line on stderr naming the item only.
        sent = []

        def run(cmd, **kw):
            sent.append(cmd)
            raise AssertionError("subprocess reached despite startup fail-fast")

        err, out = io.StringIO(), io.StringIO()
        with mock.patch.object(rewards, "UNIT_RATE", 0):
            with mock.patch.object(transport.subprocess, "run", run):
                with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
                    rc = vis_main.main(["rewards", "--host", "test-host"])
        self.assertNotEqual(rc, 0)
        self.assertEqual(sent, [])
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(err.getvalue().strip().splitlines(),
                         ["vis: startup config check failed: UNIT_RATE"])
        # item names only: the cause line carries no digit, so no value was re-quoted
        self.assertFalse(any(c.isdigit() for line in err.getvalue().splitlines()
                             for c in line))

    def test_main_normal_config_still_produces_its_document(self):
        # The gate must be invisible on the healthy path: the existing CLI consumers
        # (test_reject_telemetry_wiring, test_unit_rate_drift) parse stdout JSON here.
        payload = json.dumps({"jsonrpc": "2.0", "id": 1,
                              "result": "0x04000000"}).encode()  # CurrentEra -> era 4
        calls = []

        class P:
            returncode = 0
            stderr = b""
            stdout = payload

        def run(cmd, **kw):
            calls.append(cmd)
            self.assertEqual(len(calls), 1, "unexpected extra wire call")
            return P

        out = io.StringIO()
        with mock.patch.object(transport.subprocess, "run", run):
            with mock.patch.object(rewards, "load_claim_ledger") as lc:
                with mock.patch.object(rewards, "load_payout_ledger") as lp:
                    with mock.patch.object(rewards, "_erp_for") as erp:
                        # LedgerRead, not a bare tuple: rewards.run reads .rejected off it.
                        lc.return_value = rewards.LedgerRead("ok", frozenset())
                        lp.return_value = {"status": "missing", "payouts": {},
                                           "rejected": {"count": 0, "reasons": {},
                                                        "items": ()}}
                        erp.side_effect = LookupError("synthetic: no era key")
                        with contextlib.redirect_stdout(out):
                            rc = vis_main.main(["rewards", "--host", "test-host"])
        self.assertEqual(rc, 0)
        self.assertIn('"current_era": 4', out.getvalue())


if __name__ == "__main__":
    unittest.main()
