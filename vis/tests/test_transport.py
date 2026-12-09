"""Transport safety tests ??the read-only whitelist MUST refuse everything else."""
import json
import subprocess
import unittest
from unittest import mock

from vis.core import transport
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
        for method in self.ALLOW:
            with self.subTest(method=method):
                sent = {}

                def run(cmd, **kw):
                    sent["cmd"] = cmd
                    sent["payload"] = json.loads(kw["input"].decode())
                    return self._stub()

                with mock.patch.object(transport.subprocess, "run", run):
                    out = transport.rpc("test-host", method, ["arg0"])
                self.assertEqual(out, {"ok": True})
                self.assertEqual(sent["payload"]["method"], method)
                self.assertEqual(sent["payload"]["params"], ["arg0"])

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


if __name__ == "__main__":
    unittest.main()
