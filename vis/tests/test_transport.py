"""Transport safety tests ??the read-only whitelist MUST refuse everything else."""
import json
import subprocess
import unittest
from unittest import mock

from vis.core import transport
from vis.core.encoding import account_storage_key, storage_key, xxh64
from vis.core.transport import assert_readonly, READONLY_PATTERNS, FORBIDDEN
from vis.tests.map_keys import (MAP_KEY_HEX_CHARS, blake2_128concat_tail, erp_map_key,
                                twox64concat_tail)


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
    prefixes stay literals here (measured 2026-12-09 from encoding.storage_key,
    twox128 LE per half) because they are external truth the repo cannot move.

    Map KEYS are no longer spelled, by order VIS-V0.2-3f-D3-D4-SCRUB section 1.  The
    2a1fd47 "prefix + exactly 8 hex under an Identity hasher" reading that ERP_KK
    encoded is WITHDRAWN: that width came from these fixtures' own spelling, not from
    a LIVE key, and the measured LIVE keys are 88 hex under twox64Concat — so the
    guard and its fixtures agreed with each other while both disagreed with the chain.
    Fixture keys are now derived through vis/tests/map_keys.py, and the hasher itself
    is pinned against three measured LIVE digests in test_encoding.py, which is where
    a hasher change has to trip.
    """

    SV = "0xcec5070d609dd3497f72bde07fc96ba088dcde934c658227ee1dfafcd6e16903"   # Session/Validators, plain
    SCE = "0x5f3e4907f716ac89b6347d15ececedca0b6a45321efae92aea15e0740ec7afe7"   # Staking/CurrentEra, plain
    ERP = "0x5f3e4907f716ac89b6347d15ececedca80cc6574281671b299c1727d7ac68cab"   # Staking/ErasRewardPoints, map
    UNREG = "0x26aa394eea5630e07c48ae0c9558cef7b99d880ec681799c0cf30e8886371da9"  # System/Account, zero call sites
    ARB = "0x" + "ab" * 32                                                       # valid-shaped, unregistered
    PFX_END = 2 + 64              # "0x" + twox128(pallet) + twox128(item)
    DIG_END = PFX_END + 16        # end of the twox64Concat digest half
    ERP_KK = erp_map_key(106)     # production health.py:58 shape (era 106), derived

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
        # Corrected by order VIS-V0.2-3f section 1: health.py:58's key is the
        # twox64Concat shape — prefix + 16-hex recompute + 8-hex era payload — not the
        # voided prefix + 8 hex.  Same assertion shape (exact length, then ALLOW); the
        # pinned width moved to the measured 88 hex, so the test is stricter, not
        # looser, and the key arrives derived from the encoder instead of spelled.
        self.assertEqual(len(self.ERP_KK), 2 + MAP_KEY_HEX_CHARS)
        self.assertEqual(self.ERP_KK[:self.PFX_END], self.ERP)
        self._assert_allowed("state_getStorage", [self.ERP_KK])

    def test_deny_the_withdrawn_prefix_plus_eight_hex_shape(self):
        # The 2a1fd47 spelling becomes a negative control: a u32 era alone (72 hex body)
        # is what the old rule accepted and what the LIVE chain never produced.
        voided = self.ERP + (106).to_bytes(4, "little").hex()
        self.assertEqual(len(voided), 2 + 64 + 8)
        err = self._assert_denied("state_getStorage", [voided])
        self.assertEqual(str(err), "VIS rpc params denied: storage key outside READ_SCOPE")

    def test_control_a_mismatched_digest_is_denied(self):
        # Falsification control (a): correct 88 hex, correct prefix, but the middle
        # 16 hex no longer match the payload they claim to hash.  A width-only rule
        # waves this through; the recompute binding must not.
        good = erp_map_key(30)
        digest = good[self.PFX_END:self.DIG_END]
        flipped = ("1" if digest[0] != "1" else "2") + digest[1:]
        bad = good[:self.PFX_END] + flipped + good[self.DIG_END:]
        self.assertEqual(len(bad), len(good))
        self.assertNotEqual(bad[self.PFX_END:self.DIG_END], digest)
        err = self._assert_denied("state_getStorage", [bad])
        # dimension only — no fragment of the rejected key is echoed
        self.assertEqual(str(err), "VIS rpc params denied: storage key outside READ_SCOPE")
        self.assertNotIn(flipped, str(err))
        self.assertNotIn(good[self.DIG_END:], str(err))

    def test_control_altered_tail_length_is_denied(self):
        # Falsification control (b): the same era's key with the tail cut to 16 hex
        # (digest, payload dropped) and stretched to 25 hex (odd body, refused by
        # normalization before the recompute) — both miss the 24-hex tail.
        good = erp_map_key(54)
        self.assertEqual(len(good) - self.DIG_END, 8)
        short = good[:self.DIG_END]
        long = good + "0"
        self.assertEqual(len(short) - self.PFX_END, 16)
        self.assertEqual(len(long) - self.PFX_END, 25)
        for key in (short, long):
            with self.subTest(tail_hex=len(key) - self.PFX_END):
                err = self._assert_denied("state_getStorage", [key])
                self.assertEqual(str(err),
                                 "VIS rpc params denied: storage key outside READ_SCOPE")

    def test_control_self_consistent_overlong_tail_is_denied(self):
        # Order §1 control (b), isolated: a tail whose digest IS correct for its own
        # payload, but whose payload is wider than one u32 (here 5 bytes, a u40 era).
        # The digest arm alone would accept it — only the fixed-width arm refuses — so
        # this is the case that proves the 88-hex bound is load-bearing and not just a
        # second way of saying "recompute it".
        payload = (106).to_bytes(5, "little")
        tail = xxh64(payload, 0).to_bytes(8, "little").hex() + payload.hex()
        self.assertEqual(len(tail), 26)
        self.assertEqual(xxh64(bytes.fromhex(tail[16:]), 0).to_bytes(8, "little").hex(),
                         tail[:16])                       # digest genuinely matches
        err = self._assert_denied("state_getStorage", [self.ERP + tail])
        self.assertEqual(str(err), "VIS rpc params denied: storage key outside READ_SCOPE")

    def test_control_valid_recompute_under_other_prefix_is_denied(self):
        # Falsification control (c): a byte-correct twox64Concat tail sitting under a
        # prefix that is not a registered MAP entry.  The recompute alone must never
        # open a path — prefix registration stays the first gate.
        tail = twox64concat_tail((106).to_bytes(4, "little"))
        self.assertEqual(len(tail), 24)
        for pfx in (self.SCE, self.UNREG, self.ARB):
            with self.subTest(prefix=pfx[-6:]):
                err = self._assert_denied("state_getStorage", [pfx + tail])
                self.assertEqual(str(err),
                                 "VIS rpc params denied: storage key outside READ_SCOPE")

    def test_allow_88_hex_start_key_for_the_page_walk(self):
        # Order VIS-V0.2-3f section 2 recorded the shape-only start gate as a fact and
        # pinned it so a future hardening could not silently break the walk.  Order
        # CODELI-QUIP-V03-D4 section 1-1 is that hardening, done ON PURPOSE and bound to
        # the registered prefixes (_start_key_allowed) — the walk's precondition is
        # therefore EXTENDED, not dropped: every start the walk can feed back is
        # prefix + 88 hex, so the WHOLE continuation sequence, last key included,
        # completes without a DENIED.  The unregistered 88-hex start this test used to
        # record as accepted is denied now; that regression lives in
        # test_deny_start_key_outside_registered_prefixes.
        starts = [erp_map_key(era) for era in (30, 54, 106, 107)]
        for start in starts:
            with self.subTest(start_tail=start[-8:]):
                self.assertEqual(len(start), 2 + MAP_KEY_HEX_CHARS)
                self._assert_allowed("state_getKeysPaged", [self.ERP, 100, start])
        # upper-case body and 0X prefix normalize to the same verdict
        self._assert_allowed("state_getKeysPaged", [self.ERP, 100, starts[-1].upper()])
        # a registered plain key as start remains legal: it IS one of the registered
        # prefixes, and test_allow_keys_paged_production_and_boundaries keeps pinning it.
        self._assert_allowed("state_getKeysPaged", [self.ERP, 100, self.SV])

    def test_deny_start_key_outside_registered_prefixes(self):
        # CODELI-QUIP-V03-D4 section 1-1 (B): a well-formed start under an UNREGISTERED
        # prefix is DENIED — same form as the earlier params denials: PermissionError
        # raised before the wire, category-only message, no fragment of the value echoed.
        unregistered_start = self.ARB + "00" * 12   # valid 88-hex shape, no registered prefix
        self.assertEqual(len(unregistered_start), 2 + MAP_KEY_HEX_CHARS)
        msg = "VIS rpc params denied: start key outside READ_SCOPE prefixes"
        for prefix in (self.ERP, self.SCE):
            with self.subTest(prefix=prefix[-6:]):
                err = self._assert_denied("state_getKeysPaged",
                                          [prefix, 100, unregistered_start])
                self.assertEqual(str(err), msg)
                self.assertNotIn(self.ARB, str(err))
        # a tail whose digest recomputes correctly still denies under a foreign prefix:
        # the binding is prefix membership, never shape or recompute alone.
        foreign = self.UNREG + twox64concat_tail((106).to_bytes(4, "little")) + "00" * 8
        err = self._assert_denied("state_getKeysPaged", [self.ERP, 100, foreign])
        self.assertEqual(str(err), msg)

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

    # ---------- per-item hasher binding (order VIS-V0.2-3f revision 1) ----------
    #
    # The suffix a map key carries is a function of THAT item's hasher and key width, so no
    # number is shared across the map family.  A per-item field that nothing contradicts can
    # silently decay back into a global width, so these cases are the proof: the same
    # construction passes the item whose hasher produced it and fails an item that declares
    # another — in both directions, and once with the two tails at the SAME total width so
    # it is the digest comparison, not the length, that decides.

    TWOX64_BINDING = {"hasher": "twox64Concat", "key_bytes": 4}
    BLAKE2_BINDING = {"hasher": "blake2_128Concat", "key_bytes": 32}
    IDENTITY_BINDING = {"hasher": "identity", "key_bytes": 4}
    ACCOUNT = "1725486ac9f4422efd4e4e09bba38bacc768ce2fa134643da817cfcebf9d3cac"

    def test_map_key_bindings_list_only_ratified_items(self):
        # Nothing unmeasured may enter the table: a row here asserts a LIVE finding.
        self.assertEqual(set(transport.MAP_KEY_BINDINGS),
                         {("Staking", "ErasRewardPoints")})
        self.assertEqual(transport.MAP_KEY_BINDINGS[("Staking", "ErasRewardPoints")],
                         self.TWOX64_BINDING)
        # and 88 hex is DERIVED from that declaration, never written as a loose constant
        binding = transport.MAP_KEY_BINDINGS[("Staking", "ErasRewardPoints")]
        self.assertEqual(64 + transport._TWOX64_DIGEST_HEX_CHARS + 2 * binding["key_bytes"],
                         MAP_KEY_HEX_CHARS)

    def test_blake2_construction_under_the_twox64_item_is_denied(self):
        # encoding.account_storage_key builds prefix + blake2_128(raw) + raw (a 96-hex
        # tail) — the real shape of the account families.  Under the twox64Concat-era
        # binding it must refuse.  This is the case a global "map key = prefix + 24 hex"
        # would have inverted: it denies today and would have denied the LIVE ERP key.
        key = account_storage_key("Staking", "ErasRewardPoints", self.ACCOUNT)
        self.assertEqual(len(key), 2 + 64 + 96)
        err = self._assert_denied("state_getStorage", [key])
        self.assertEqual(str(err), "VIS rpc params denied: storage key outside READ_SCOPE")

    def test_cross_hasher_pair_denies_in_both_directions(self):
        twox64_tail = twox64concat_tail((30).to_bytes(4, "little"))       # 16 + 8
        blake2_tail = blake2_128concat_tail(bytes.fromhex(self.ACCOUNT))  # 32 + 64
        # each PASSES its own declaration, so the pair is not a vacuous double deny
        self.assertTrue(transport._map_tail_matches(twox64_tail, self.TWOX64_BINDING))
        self.assertTrue(transport._map_tail_matches(blake2_tail, self.BLAKE2_BINDING))
        # and each is REFUSED by the other's
        self.assertFalse(transport._map_tail_matches(twox64_tail, self.BLAKE2_BINDING))
        self.assertFalse(transport._map_tail_matches(blake2_tail, self.TWOX64_BINDING))

    def test_same_total_width_different_hasher_is_denied(self):
        # 16+80 and 32+64 are both 96 hex, so length alone cannot separate them.  Only the
        # recomputed digest can refuse — and it does, while each tail still passes the
        # declaration that generated it.
        wide_twox64 = {"hasher": "twox64Concat", "key_bytes": 40}
        raw40 = b"\x01" * 40
        tail_twox64 = xxh64(raw40, 0).to_bytes(8, "little").hex() + raw40.hex()
        tail_blake2 = blake2_128concat_tail(bytes.fromhex(self.ACCOUNT))
        self.assertEqual(len(tail_twox64), len(tail_blake2))
        self.assertTrue(transport._map_tail_matches(tail_twox64, wide_twox64))
        self.assertTrue(transport._map_tail_matches(tail_blake2, self.BLAKE2_BINDING))
        self.assertFalse(transport._map_tail_matches(tail_blake2, wide_twox64))
        self.assertFalse(transport._map_tail_matches(tail_twox64, self.BLAKE2_BINDING))

    def test_unratified_map_entry_denies_instead_of_inheriting(self):
        # Fail closed.  A prefix registered as a map with no ratified hasher must deny:
        # borrowing another item's tail rule is exactly how D3 would be reproduced one
        # level up — silently, with every existing test still green.
        self.assertTrue(transport._storage_key_allowed(transport._canonical_hex(self.ERP_KK)))
        with mock.patch.dict(transport._MAP_PREFIX_BINDINGS, {}, clear=True):
            err = self._assert_denied("state_getStorage", [self.ERP_KK])
            self.assertEqual(str(err),
                             "VIS rpc params denied: storage key outside READ_SCOPE")

    def test_identity_and_unknown_hasher_arms(self):
        # identity stores the key raw: a pure width match, nothing to recompute.
        raw_era = (30).to_bytes(4, "little").hex()
        self.assertTrue(transport._map_tail_matches(raw_era, self.IDENTITY_BINDING))
        self.assertFalse(transport._map_tail_matches(
            twox64concat_tail((30).to_bytes(4, "little")), self.IDENTITY_BINDING))
        # an unrecognised hasher name denies rather than defaulting open
        self.assertFalse(transport._map_tail_matches(
            raw_era, {"hasher": "xxhash64_be", "key_bytes": 4}))


if __name__ == "__main__":
    unittest.main()
