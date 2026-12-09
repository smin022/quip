"""Aglais-specific SCALE decoders — every rule proven on-chain during 12-08/12-09 audits.

Quirk ledger (briefing §7):
  * twox128 is LITTLE-endian per half (xxh64(name,0)LE + xxh64(name,1)LE)
  * compact mode3 length = (f>>2) + 4   (nonstandard vs spec's "-4" reading)
  * Staking.CurrentEra is stored RAW u32 little-endian (not compact)
  * System.Account value = nonce/consumers/providers/sufficients u32 x4 + free/reserved/frozen/flags u128 x4
  * 1 AGLS = 10**12 (measured: bond 8e12 = 8 AGLS; EVM surface differs, out of scope)
"""
import hashlib

M = (1 << 64) - 1
P1, P2, P3, P4, P5 = 11400714785074694791, 14029467366897019727, 1609587929392839161, 9650029242287828579, 2870177450012600261
AGLS = 10 ** 12


def _rotl(x, r):
    return ((x << r) | (x >> (64 - r))) & M


def xxh64(data: bytes, seed: int = 0) -> int:
    n = len(data)
    i = 0
    if n >= 32:
        v1, v2, v3, v4 = (seed + P1 + P2) & M, (seed + P2) & M, seed, (seed - P1) & M

        def rnd(a, l):
            l = (l * P2) & M
            l = _rotl(l, 31)
            l = (l * P1) & M
            a = (a + l) & M
            a = _rotl(a, 1)
            return (a * P1 + P4) & M

        while i + 32 <= n:
            v1 = rnd(v1, int.from_bytes(data[i:i + 8], "little"))
            v2 = rnd(v2, int.from_bytes(data[i + 8:i + 16], "little"))
            v3 = rnd(v3, int.from_bytes(data[i + 16:i + 24], "little"))
            v4 = rnd(v4, int.from_bytes(data[i + 24:i + 32], "little"))
            i += 32
        h = (_rotl(v1, 1) + _rotl(v2, 7) + _rotl(v3, 12) + _rotl(v4, 18)) & M
    else:
        h = (seed + P5 + n) & M
    while i + 8 <= n:
        k = int.from_bytes(data[i:i + 8], "little")
        k = (_rotl((k * P2) & M, 31) * P1) & M
        h = (_rotl(h ^ k, 27) * P1 + P4) & M
        i += 8
    if i + 4 <= n:
        k = int.from_bytes(data[i:i + 4], "little")
        h = (_rotl(h ^ ((k * P1) & M), 23) * P2 + P3) & M
        i += 4
    while i < n:
        h = (_rotl(h ^ ((data[i] * P5) & M), 11) * P1) & M
        i += 1
    h ^= h >> 33
    h = (h * P2) & M
    h ^= h >> 29
    h = (h * P3) & M
    h ^= h >> 32
    return h


def twox128(name: str) -> str:
    return (xxh64(name.encode(), 0).to_bytes(8, "little") + xxh64(name.encode(), 1).to_bytes(8, "little")).hex()


def blake2_128(b: bytes) -> bytes:
    return hashlib.blake2b(b, digest_size=16).digest()


def storage_key(pallet: str, item: str) -> str:
    return "0x" + twox128(pallet) + twox128(item)


def account_storage_key(pallet: str, item: str, account_hex: str) -> str:
    """Blake2_128Concat(AccountId) — verified hasher for System.Account/Staking.Ledger/Payee/Validators."""
    raw = bytes.fromhex(account_hex)
    return storage_key(pallet, item) + (blake2_128(raw) + raw).hex()


def compact(b: bytes, i: int = 0):
    f = b[i] & 3
    if f == 0:
        return b[i] >> 2, i + 1
    if f == 1:
        return int.from_bytes(b[i:i + 2], "little") >> 2, i + 2
    if f == 2:
        return int.from_bytes(b[i:i + 4], "little") >> 2, i + 4
    ln = (b[i] >> 2) + 4  # Aglais mode3 quirk
    return int.from_bytes(b[i + 1:i + 1 + ln], "little"), i + 1 + ln


def era_from_raw(raw_hex: str) -> int:
    """CurrentEra stored as raw u32 LE (0x6a000000 -> 106)."""
    b = bytes.fromhex(raw_hex[2:] if raw_hex.startswith("0x") else raw_hex)
    return int.from_bytes(b[0:4], "little")


def decode_account(raw_hex: str) -> dict:
    b = bytes.fromhex(raw_hex[2:] if raw_hex.startswith("0x") else raw_hex)
    return {
        "nonce": int.from_bytes(b[0:4], "little"),
        "consumers": int.from_bytes(b[4:8], "little"),
        "providers": int.from_bytes(b[8:12], "little"),
        "sufficients": int.from_bytes(b[12:16], "little"),
        "free_agls": int.from_bytes(b[16:32], "little") / AGLS,
        "reserved_agls": int.from_bytes(b[32:48], "little") / AGLS,
        "frozen_agls": int.from_bytes(b[48:64], "little") / AGLS,
    }


def decode_ledger(raw_hex: str) -> dict:
    b = bytes.fromhex(raw_hex[2:] if raw_hex.startswith("0x") else raw_hex)
    out = {"stash": b[0:32].hex()}
    i = 32
    for name in ("own", "active"):
        out[name + "_agls"], i = compact(b, i)
        out[name + "_agls"] /= AGLS
    # remaining fields: unlocking vec + claimed vec (counts follow)
    out["unlocking_count"], i = compact(b, i)
    return out


def decode_session_validators(raw_hex: str):
    b = bytes.fromhex(raw_hex[2:] if raw_hex.startswith("0x") else raw_hex)
    n, i = compact(b, 0)
    return [b[i + 32 * j:i + 32 * (j + 1)].hex() for j in range(n)]


def decode_era_reward_points(raw_hex: str):
    """{total: u32, individual: BTreeMap<AccountId,u32>} — raw u32 layout, measured eras 101-106."""
    b = bytes.fromhex(raw_hex[2:] if raw_hex.startswith("0x") else raw_hex)
    total = int.from_bytes(b[0:4], "little")
    n = b[4] >> 2
    i = 5
    rows = []
    for _ in range(n):
        who = b[i:i + 32].hex()
        pts = int.from_bytes(b[i + 32:i + 36], "little")
        i += 36
        rows.append((who, pts))
    return total, rows


SS58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def ss58(pub_hex: str, prefix: int = 42) -> str:
    inner = bytes([prefix]) + bytes.fromhex(pub_hex)
    chk = hashlib.blake2b(b"SS58PRE" + inner, digest_size=64).digest()[:2]
    n = int.from_bytes(inner + chk, "big")
    out = ""
    while n > 0:
        n, r = divmod(n, 58)
        out = SS58_ALPHABET[r] + out
    return out
