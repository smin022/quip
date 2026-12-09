"""Shared fixture helper: DERIVE storage map keys with the repo encoder.

Order VIS-V0.2-3f-D3-D4-SCRUB section 1, fixture rule.  From v0.2-1 through v0.2-3 the
fixtures spelled a (Staking, ErasRewardPoints) key as prefix + 8 hex, a shape copied
from the fixtures themselves, and the transport guard was ratified against that same
assumption.  No test ever held a LIVE key, so the suite stayed green while every
production map read this guard gates ended in DENIED.

Derivation, not spelling, is what breaks that loop: a fixture built here moves with
the encoder, and the encoder is pinned against three measured LIVE digests in
test_encoding.py.  A hasher change therefore trips the encoder-vs-LIVE pin instead of
silently moving the guard and its fixtures together.  Keep the measured ground truth
in that file as literals; keep everything derivable out of the fixtures.
"""
from vis.core.encoding import blake2_128, storage_key, xxh64

ERP_PREFIX = storage_key("Staking", "ErasRewardPoints")
TWOX64_HEX_CHARS = 16   # xxh64 digest = 8 bytes, written little-endian
U32_HEX_CHARS = 8       # the era index payload itself
# 88 hex is the WIDTH OF THIS ITEM (twox64Concat over a u32 era), not a property of map
# keys in general — the account families are Blake2_128Concat and land on 160 hex.
MAP_KEY_HEX_CHARS = 64 + TWOX64_HEX_CHARS + U32_HEX_CHARS


def twox64concat_tail(payload: bytes) -> str:
    """twox64Concat tail for one key payload: xxh64(payload, seed 0) LE, then payload."""
    return xxh64(payload, 0).to_bytes(8, "little").hex() + payload.hex()


def blake2_128concat_tail(raw: bytes) -> str:
    """Blake2_128Concat tail: blake2_128(raw), then raw.

    Exists ONLY so the cross-hasher control can build a suffix from a DIFFERENT declared
    hasher than the target item carries.  Not a second hasher — it calls the same
    vis.core.encoding.blake2_128 that account_storage_key is built from.
    """
    return blake2_128(raw).hex() + raw.hex()


def erp_map_key(era: int) -> str:
    """Staking.ErasRewardPoints(era) as the chain spells it: 0x + 88 hex."""
    return ERP_PREFIX + twox64concat_tail(era.to_bytes(4, "little"))
