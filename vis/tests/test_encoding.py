"""Encoding regression tests ??every vector is MEASURED ground truth from 12-08/12-09 audits."""
import unittest
from vis.core.encoding import (twox128, compact, era_from_raw, decode_account, decode_ledger,
                               decode_session_validators, decode_era_reward_points, ss58,
                               storage_key, account_storage_key, xxh64)
from vis.tests.map_keys import erp_map_key

QUIPSTACY = "1725486ac9f4422efd4e4e09bba38bacc768ce2fa134643da817cfcebf9d3cac"


class TestVectors(unittest.TestCase):
    def test_twox128le_system(self):  # briefing §7-1 self-check
        self.assertEqual(twox128("System"), "26aa394eea5630e07c48ae0c9558cef7")

    def test_storage_key_shape(self):
        self.assertTrue(storage_key("Staking", "CurrentEra").startswith("0x"))
        self.assertEqual(len(storage_key("Staking", "CurrentEra")), 2 + 64)  # twox128 x2 = 32 hex each

    def test_account_key_concat(self):
        kk = account_storage_key("Staking", "Ledger", QUIPSTACY)
        self.assertTrue(kk.lower().endswith(QUIPSTACY))  # Blake2_128Concat: raw tail verified on-chain

    def test_era_raw_u32(self):
        self.assertEqual(era_from_raw("0x6a000000"), 106)      # measured 12-09
        self.assertEqual(era_from_raw("0x66000000"), 102)      # era-102 boundary math anchor

    def test_compact_mode3_quirk(self):
        # ledger own field: 0b + 6 bytes -> 8e12 (0x0746a5288000)
        b = bytes.fromhex("0b008028a54607")
        val, i = compact(b, 0)
        self.assertEqual(val, 8_000_000_000_000)
        self.assertEqual(i, 7)

    def test_decode_account_baseline(self):
        raw = ("0x01000000020000000100000000000000be969eead0010000000000000000000000"
               "8028a5460700000000000000000000000000000000000000000000000000000000000000000000000000000080")
        d = decode_account(raw)
        self.assertEqual(d["nonce"], 1)
        self.assertAlmostEqual(d["free_agls"], 1.996801, places=6)      # measured 08:39 baseline
        self.assertAlmostEqual(d["reserved_agls"], 8.000000, places=6)  # pre-payout bond
        self.assertEqual(d["frozen_agls"], 0.0)

    def test_decode_ledger_baseline(self):
        raw = "0x1725486ac9f4422efd4e4e09bba38bacc768ce2fa134643da817cfcebf9d3cac0b008028a546070b008028a546070000"
        d = decode_ledger(raw)
        self.assertEqual(d["stash"], QUIPSTACY)
        self.assertAlmostEqual(d["own_agls"], 8.0, places=6)
        self.assertAlmostEqual(d["active_agls"], 8.0, places=6)
        self.assertEqual(d["unlocking_count"], 0)

    def test_ss58_identity(self):  # ss58 derivation vector from public chain data
        self.assertEqual(ss58(QUIPSTACY), "5Cb42v5hQPY6QvEisUPTWmk2KZXnFrkmShtCX5rFZdHXNwQF")

    def test_erp_layout(self):
        total = (72000).to_bytes(4, "little")
        n = bytes([(3 << 2)])  # one-byte mode0 compact = 3 entries
        rows = b""
        acc = bytes.fromhex(QUIPSTACY)
        rows += acc + (10180).to_bytes(4, "little")
        rows += bytes(32) + (5).to_bytes(4, "little")
        rows += bytes(32) + (7).to_bytes(4, "little")
        t, rs = decode_era_reward_points("0x" + (total + n + rows).hex())
        self.assertEqual(t, 72000)
        self.assertEqual(len(rs), 3)
        self.assertEqual(dict(rs)[QUIPSTACY], 10180)  # era-103 measured value

    def test_session_validators_decode(self):
        n = bytes([(7 << 2)])
        blob = n + bytes.fromhex(QUIPSTACY) + bytes(32 * 6)
        vals = decode_session_validators("0x" + blob.hex())
        self.assertEqual(len(vals), 7)
        self.assertEqual(vals[0], QUIPSTACY)

    # --- twox64Concat hasher: measured LIVE ground truth (order VIS-V0.2-3f §1) -----
    # Rows are (era, xxh64(era LE, seed 0) as 8 little-endian hex, era payload hex),
    # read off the node's own state_getKeysPaged keys for eras 30/54/107 and reproduced
    # offline 3/3.  These are the ONLY map-key hex literals the suite may pin, because
    # they are external truth the repo cannot move; every fixture key is derived from
    # them instead of spelled (see vis/tests/map_keys.py).
    MEASURED_TWOX64CONCAT = (
        (30, "01cfe8bf76ba27f0", "1e000000"),
        (54, "0381a5fc457aa15c", "36000000"),
        (107, "0482d0ba5ddf7dbd", "6b000000"),
    )

    def test_xxh64_reproduces_measured_live_map_digests(self):
        for era, digest_hex, payload_hex in self.MEASURED_TWOX64CONCAT:
            with self.subTest(era=era):
                payload = era.to_bytes(4, "little")
                self.assertEqual(payload.hex(), payload_hex)
                self.assertEqual(xxh64(payload, 0).to_bytes(8, "little").hex(), digest_hex)

    def test_measured_live_map_key_is_88_hex(self):
        # The shape v0.2-1..v0.2-3 fixtures spelled was prefix + 8 hex (72 hex body);
        # the measured key is 88 hex, with the recompute above in the middle 16.
        for era, digest_hex, payload_hex in self.MEASURED_TWOX64CONCAT:
            with self.subTest(era=era):
                key = erp_map_key(era)
                self.assertEqual(len(key), 2 + 88)
                self.assertTrue(key.startswith(storage_key("Staking", "ErasRewardPoints")))
                self.assertEqual(key[-24:-8], digest_hex)
                self.assertEqual(key[-8:], payload_hex)


if __name__ == "__main__":
    unittest.main()
