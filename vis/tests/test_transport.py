"""Transport safety tests ??the read-only whitelist MUST refuse everything else."""
import json
import subprocess
import unittest
from unittest import mock

from vis.core import transport
from vis.core.encoding import storage_key
from vis.core.transport import assert_readonly, READONLY_PATTERNS, FORBIDDEN


class TestWhitelist(unittest.TestCase):
    OK = [
        "curl -s -m 8 -X POST -H Content-Type:application/json --data-binary @- http://127.0.0.1:9944",
        "docker logs quip-validator --tail 8000 2>&1 | grep Prepared",
        "docker logs quip-validator --since 1h 2>&1 | grep -c Prepared",
        "docker inspect --format '{{.State.Status}} {{.RestartCount}}' quip-validator",
        "sha256sum -c /run/media/USER/writable/quip_backup/x.tar.gz.sha256 2>&1",
        "tar -tzvf /run/media/USER/writable/quip_backup/x.tar.gz",
        "python3 -B <operator-home>/quip_stage/monitor_check.py",
    ]
    DENY = [
        "docker restart quip-validator",
        "docker rm -f slot_21_btc_htf",
        "rm -rf <operator-home>/quip_stage",
        "curl -s http://127.0.0.1:9944 -d '{\"method\":\"author_submitExtrinsic\"}'",
        "systemctl stop docker",
        "sudo reboot",
        "mkfs.ext4 /dev/sda1",
        "tar -xzvf /run/media/USER/writable/quip_backup/x.tar.gz",
        "echo secret > /tmp/x",
    ]

    def test_allow(self):
        for cmd in self.OK:
            assert_readonly(cmd)

    def test_deny(self):
        for cmd in self.DENY:
            with self.assertRaises((PermissionError,), msg=cmd):
                assert_readonly(cmd)


class TestRpcMethodAllowList(unittest.TestCase):
    """rpc() binds the method-name dimension only; the 5 read methods must stay live.

    Network contact is zero for every case here: subprocess.run is injected, so a
    DENY case that reached the wire would fail on the "never called" assert rather
    than open a connection.
    """

    ALLOW = [
        "chain_getHeader",
        "chain_getFinalizedHead",
        "system_health",
        "state_getStorage",
        "state_getKeysPaged",
    ]
    DENY = [
        "author_submitExtrinsic",
        "author_removeExtrinsic",
        "author_submitAndWatchExtrinsic",
        "system_setCode",
        "system_setStorage",
        "system_killPrefixStorage",
        "state_applyExtrinsic",
        "chain_subscribeNewHeads",
        "offchain_localStorageSet",
        "chain_getBlock",
    ]
    DENY_WHITESPACE = [
        " chain_getHeader",
        "chain_getHeader ",
        "\tchain_getHeader",
    ]
    DENY_CASE = [
        "Chain_GetHeader",
        "CHAIN_GETHEADER",
        "chain_getheader",
        "State_GetStorage",
    ]
    DENY_SHAPE = [
        "",
        "*",
        "chain_get*",
        "chain_getHeaderr",
        "chain_getHeader\n",
        "chain_getHeader//",
    ]
    MSG = "VIS rpc method not on read-only allow-list"

    def _stub(self, result=None):
        class P:
            returncode = 0
            stderr = b""
            stdout = json.dumps({"jsonrpc": "2.0", "id": 1,
                                 "result": {"ok": True} if result is None else result}).encode()
        return P

    def test_allow_list_is_the_five_read_methods(self):
        self.assertEqual(list(transport.RPC_METHODS), self.ALLOW)

    def test_allow_methods_pass_and_carry_exact_method(self):
        # Amended by order VIS-V0.2-1-W2-PARAMS-BINDING, verdict A item 2 (coordinator
        # mail msg_b9c6f2e6e87d): the ["arg0"] fixture for the two state_get* methods
        # was ordered in v0.1.2, before any params bind existed. Under READ_SCOPE
        # binding a dummy key must be denied, so this one method now feeds the real
        # canonical production inputs for the state methods (chain/system params are
        # not bound by this order and stay as before). The exact-carry assertion is
        # kept, not loosened. The other 23 test methods are untouched.
        canonical = {
            "chain_getHeader": ["arg0"],
            "chain_getFinalizedHead": ["arg0"],
            "system_health": ["arg0"],
            "state_getStorage": [storage_key("Session", "Validators")],
            "state_getKeysPaged": [storage_key("Staking", "ErasRewardPoints"), 100, None],
        }
        for method in self.ALLOW:
            with self.subTest(method=method):
                params = canonical[method]
                sent = {}

                def run(cmd, **kw):
                    sent["cmd"] = cmd
                    sent["payload"] = json.loads(kw["input"].decode())
                    return self._stub()

                with mock.patch.object(transport.subprocess, "run", run):
                    out = transport.rpc("test-host", method, params)
                self.assertEqual(out, {"ok": True})
                self.assertEqual(sent["payload"]["method"], method)
                self.assertEqual(sent["payload"]["params"], params)

    def _assert_denied(self, method):
        called = []

        def run(cmd, **kw):
            called.append(cmd)
            return self._stub()

        with mock.patch.object(transport.subprocess, "run", run):
            with self.assertRaises(PermissionError) as cm:
                transport.rpc("test-host", method)
        self.assertEqual(str(cm.exception), self.MSG)
        self.assertEqual(called, [], f"{method!r} reached the wire")

    def test_deny_write_and_mutation_methods(self):
        for method in self.DENY:
            with self.subTest(method=method):
                self._assert_denied(method)

    def test_deny_whitespace_padded_allowed_names(self):
        for method in self.DENY_WHITESPACE:
            with self.subTest(method=method):
                self._assert_denied(method)

    def test_deny_case_variant_allowed_names(self):
        for method in self.DENY_CASE:
            with self.subTest(method=method):
                self._assert_denied(method)

    def test_deny_malformed_and_wildcard_shapes(self):
        for method in self.DENY_SHAPE:
            with self.subTest(method=method):
                self._assert_denied(method)

    def test_allow_list_memberships_are_exact_strings(self):
        for method in self.DENY_WHITESPACE + self.DENY_CASE + self.DENY_SHAPE:
            self.assertNotIn(method, transport.RPC_METHODS)


class TestRpcParamsBinding(unittest.TestCase):
    """rpc() params dimension (order VIS-V0.2-1-W2-PARAMS-BINDING, verdict A).

    Every DENY case asserts subprocess.run was never called, so a guard bypass
    fails on the wire-empty assert instead of opening a connection.  Canonical
    keys are pinned as literals (measured 2026-12-09 from encoding.storage_key,
    twox128 LE per half) so a hasher change trips this file rather than moving
    guard and test together.
    """

    SV = "0xcec5070d609dd3497f72bde07fc96ba088dcde934c658227ee1dfafcd6e16903"   # Session/Validators, plain
    SCE = "0x5f3e4907f716ac89b6347d15ececedca0b6a45321efae92aea15e0740ec7afe7"   # Staking/CurrentEra, plain
    ERP = "0x5f3e4907f716ac89b6347d15ececedca80cc6574281671b299c1727d7ac68cab"   # Staking/ErasRewardPoints, map
    UNREG = "0x26aa394eea5630e07c48ae0c9558cef7b99d880ec681799c0cf30e8886371da9"  # System/Account, zero call sites
    ARB = "0x" + "ab" * 32                                                       # valid-shaped, unregistered
    ERP_KK = ERP + "6a000000"                                                    # production health.py:58 shape (era 106)

    def _stub(self):
        class P:
            returncode = 0
            stderr = b""
            stdout = json.dumps({"jsonrpc": "2.0", "id": 1, "result": {"ok": True}}).encode()
        return P

    def _assert_denied(self, method, params, expect="VIS rpc params denied"):
        called = []

        def run(cmd, **kw):
            called.append(cmd)
            return self._stub()

        with mock.patch.object(transport.subprocess, "run", run):
            try:
                transport.rpc("test-host", method, params)
            except PermissionError as e:
                self.assertTrue(str(e).startswith(expect), f"wrong category: {e}")
                self.assertEqual(called, [], f"{method} {params!r} reached the wire")
                return e
            self.fail(f"expected PermissionError for {method} {params!r}")

    def _assert_allowed(self, method, params):
        sent = []

        def run(cmd, **kw):
            sent.append(json.loads(kw["input"].decode()))
            return self._stub()

        with mock.patch.object(transport.subprocess, "run", run):
            out = transport.rpc("test-host", method, params)
        self.assertEqual(out, {"ok": True})
        self.assertEqual(len(sent), 1)
        self.assertEqual(sent[0]["params"], params)
        return sent[0]

    # ---------- READ_SCOPE integrity ----------

    def test_read_scope_is_three_registered_entries(self):
        self.assertEqual(len(transport.READ_SCOPE), 3)
        self.assertEqual(
            set(transport.READ_SCOPE),
            {("Session", "Validators", "plain"),
             ("Staking", "CurrentEra", "plain"),
             ("Staking", "ErasRewardPoints", "map")},
        )

    def test_read_scope_canonicals_match_pinned_literals(self):
        self.assertEqual(storage_key("Session", "Validators"), self.SV)
        self.assertEqual(storage_key("Staking", "CurrentEra"), self.SCE)
        self.assertEqual(storage_key("Staking", "ErasRewardPoints"), self.ERP)
        self.assertEqual(len(self.ERP), 2 + 64)
        self.assertEqual(transport.RPC_KEYS_PAGED_MAX_COUNT, 1000)

    # ---------- ALLOW regressions ----------

    def test_allow_plain_canonical_keys_carry_exact_payload(self):
        for key in (self.SV, self.SCE):
            with self.subTest(key=key):
                self._assert_allowed("state_getStorage", [key])

    def test_allow_production_map_key_shape(self):
        # verdict A (a): registered prefix + 8-hex u32 suffix is the health.py:58 key.
        self.assertEqual(len(self.ERP_KK), 2 + 64 + 8)
        self._assert_allowed("state_getStorage", [self.ERP_KK])

    def test_allow_only_hexcase_and_0x_prefix_variants(self):
        # The ONLY spellings normalization may pass: hex-body case and 0X prefix.
        upper = self.SV.upper()                 # "0X..." prefix + upper body
        body_upper = "0x" + self.SV[2:].upper()
        self.assertEqual(upper[:2], "0X")
        self._assert_allowed("state_getStorage", [upper])
        self._assert_allowed("state_getStorage", [body_upper])
        # payload carries the caller's string unchanged (guard does not rewrite).
        sent = []

        def run(cmd, **kw):
            sent.append(json.loads(kw["input"].decode()))
            return self._stub()

        with mock.patch.object(transport.subprocess, "run", run):
            transport.rpc("test-host", "state_getStorage", [upper])
        self.assertEqual(sent[0]["params"], [upper])

    def test_allow_keys_paged_production_and_boundaries(self):
        for count in (1, 100, 1000):
            with self.subTest(count=count):
                self._assert_allowed("state_getKeysPaged", [self.ERP, count, None])
        # registered plain prefixes are in the READ_SCOPE prefix set too
        self._assert_allowed("state_getKeysPaged", [self.SCE, 100, None])
        # start key: None or a valid hash
        self._assert_allowed("state_getKeysPaged", [self.ERP, 100, self.SV])

    # ---------- DENY regressions: state_getStorage ----------

    def test_deny_raw_hex_string_without_prefix(self):
        self._assert_denied("state_getStorage", [self.SV[2:]])

    def test_deny_arbitrary_hex_key_and_message_carries_no_value(self):
        err = self._assert_denied("state_getStorage", [self.ARB])
        self.assertNotIn("ababab", str(err))
        self.assertNotIn(self.ARB, str(err))

    def test_deny_unregistered_pair_key(self):
        self._assert_denied("state_getStorage", [self.UNREG])

    def test_deny_map_prefix_without_suffix(self):
        # map entry allows prefix+8hex ONLY; the bare canonical prefix is not a value key.
        self._assert_denied("state_getStorage", [self.ERP])

    def test_deny_other_prefix_with_eight_hex(self):
        # verdict A (b) control 1: 8-hex suffix must sit under a REGISTERED prefix.
        self._assert_denied("state_getStorage", [self.UNREG + "6a000000"])
        self._assert_denied("state_getStorage", [self.ARB + "6a000000"])

    def test_deny_registered_prefix_with_wrong_suffix_length(self):
        # verdict A (b) control 2: suffix is fixed-width; 6/7/9/16 hex are schema breaks.
        for suffix in ("6a0000", "6a00000", "6a0000006", "6a0000006a000000"):
            with self.subTest(suffix_len=len(suffix)):
                self._assert_denied("state_getStorage", [self.ERP + suffix])

    def test_deny_registered_prefix_with_non_hex_suffix(self):
        self._assert_denied("state_getStorage", [self.ERP + "zzzzzzzz"])
        self._assert_denied("state_getStorage", [self.ERP[:2] + self.ERP[2:62] + "гдвб"])  # cyrillic

    def test_deny_whitespace_double_prefix_odd_length_unicode_lookalikes(self):
        variants = [
            " " + self.SV,
            self.SV + " ",
            self.SV[:2] + " " + self.SV[2:],
            "0x0x" + self.SV[2:],
            "0x" + self.SV[2:-1],                      # odd-length body
            "",
            "0x",
            "\uff10x" + self.SV[2:],                   # fullwidth zero, fake prefix
            "0x\uff16a000000",                         # fullwidth digits in body
            self.ERP + "\uff16a000000",                # fullwidth suffix under map prefix
        ]
        for v in variants:
            with self.subTest(shape=repr(v[:8])):
                self._assert_denied("state_getStorage", [v])

    # ---------- DENY regressions: state_getKeysPaged ----------

    def test_deny_keys_unregistered_prefix(self):
        self._assert_denied("state_getKeysPaged", [self.ARB, 100, None])
        self._assert_denied("state_getKeysPaged", [self.UNREG, 100, None])
        self._assert_denied("state_getKeysPaged", ["0x" + "cd" * 32, 100, None])

    def test_deny_keys_bool_count(self):
        # bool is an int subclass: True/False must be refused before numeric compare.
        self._assert_denied("state_getKeysPaged", [self.ERP, True, None])
        self._assert_denied("state_getKeysPaged", [self.ERP, False, None])

    def test_deny_keys_count_types_and_bounds(self):
        for count in ("100", 100.0, 0, -1, 1001, 10 ** 9, None, [100], float("nan")):
            with self.subTest(count=type(count).__name__):
                self._assert_denied("state_getKeysPaged", [self.ERP, count, None])

    def test_deny_keys_start_key_invalid(self):
        for start in ("abc", "0xzz" + "00" * 30, self.SV[2:], self.SV[:-1], "0x", True, 5, ["x"]):
            with self.subTest(start=repr(start)[:10]):
                self._assert_denied("state_getKeysPaged", [self.ERP, 100, start])

    # ---------- DENY regressions: params shape (both state methods) ----------

    def test_deny_storage_params_shape(self):
        for params in (None, self.SV, {"key": self.SV}, (self.SV,), frozenset([self.SV]),
                       [], [self.SV, self.SCE], self.SV.encode()):
            with self.subTest(shape=type(params).__name__):
                self._assert_denied("state_getStorage", params)

    def test_deny_keys_params_shape(self):
        for params in (None, self.ERP, {"prefix": self.ERP}, (self.ERP, 100, None),
                       [], [self.ERP], [self.ERP, 100], [self.ERP, 100, "extra"]):
            with self.subTest(shape=type(params).__name__):
                self._assert_denied("state_getKeysPaged", params)

    # ---------- total-function contract ----------

    def test_total_function_exotic_inputs_end_in_permissionerror_never_typeerror(self):
        # A TypeError escaping the comparison would be a pass-through, not a
        # denial. assertRaises-style capture below names any escape explicitly.
        nasty_key_inputs = [[], {}, set(), object(), (1, 2), b"0x00", 0, 1.5, True, None]
        for key in nasty_key_inputs:
            with self.subTest(key=type(key).__name__):
                try:
                    transport.rpc("test-host", "state_getStorage", [key])
                except PermissionError:
                    pass
                except TypeError as e:
                    self.fail(f"TypeError bypass for {type(key).__name__}: {e}")
                else:
                    self.fail(f"pass-through for {type(key).__name__}")
        nasty_count_inputs = [[], {}, set(), object(), b"100", complex(1, 2), 2 ** 80]
        for count in nasty_count_inputs:
            with self.subTest(count=type(count).__name__):
                try:
                    transport.rpc("test-host", "state_getKeysPaged", [self.ERP, count, None])
                except PermissionError:
                    pass
                except TypeError as e:
                    self.fail(f"TypeError bypass for count {type(count).__name__}: {e}")
                else:
                    self.fail(f"pass-through for count {type(count).__name__}")
        nasty_params = [{}, [self.ERP, 100, {}], iter([])]
        for params in nasty_params:
            with self.subTest(params=type(params).__name__):
                try:
                    transport.rpc("test-host", "state_getKeysPaged", params)
                except PermissionError:
                    pass
                except TypeError as e:
                    self.fail(f"TypeError bypass for params {type(params).__name__}: {e}")
                else:
                    self.fail(f"pass-through for params {type(params).__name__}")

    # ---------- propagation contract (verdict A, item 1 last bullet) ----------

    def test_denial_propagates_through_rewards_flow(self):
        # rewards.py catches LookupError only, so a params denial must surface,
        # not be swallowed into degraded output.
        from vis.modules import rewards

        seq = [
            json.dumps({"jsonrpc": "2.0", "id": 1, "result": "0x04000000"}).encode(),        # CurrentEra -> era 4
            json.dumps({"jsonrpc": "2.0", "id": 1,
                        "result": ["0x" + "de" * 32 + "00000000"]}).encode(),                 # keys under UNREGISTERED prefix
        ]
        sent = []

        def run(cmd, **kw):
            sent.append(json.loads(kw["input"].decode()))
            if not seq:
                self.fail("third rpc call reached the wire after denial")

            class P:
                returncode = 0
                stderr = b""
                stdout = seq[0]
            seq.pop(0)
            return P

        with mock.patch.object(transport.subprocess, "run", run):
            with self.assertRaises(PermissionError):
                rewards.run("test-host")
        self.assertEqual([p["method"] for p in sent],
                         ["state_getStorage", "state_getKeysPaged"])


if __name__ == "__main__":
    unittest.main()
