"""Transport safety tests ??the read-only whitelist MUST refuse everything else."""
import unittest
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


if __name__ == "__main__":
    unittest.main()
