"""Read-only transport: RPC via ssh+curl stdin, whitelisted remote shell reads.

Safety contract (order CODELI-QUIP-DEV-001 §5):
  - remote shell command must FULLY match READONLY_PATTERNS (docker logs/inspect-state,
    ls/stat/find/md5sum-free, sha256sum -c, tar -t, RPC curl to localhost 9944);
  - anything else raises. No writes, no restarts, no state changes, ever.
"""
import json
import re
import subprocess

from .encoding import storage_key, xxh64, blake2_128

READONLY_PATTERNS = [
    re.compile(r"^curl -s -m \d+ -X POST -H Content-Type:application/json --data-binary @- http://127\.0\.0\.1:9944$"),
    re.compile(r"^docker logs (--tail \d+|--since \S+)( 2>&1)? \| grep -c?E? ?-?\w* ?'?[A-Za-z0-9 ._-]+'?$"),
    re.compile(r"^docker logs quip-validator --(tail \d+|since \S+) 2>&1 \| grep -c \w+$"),
    re.compile(r"^docker logs quip-validator --tail \d+ 2>&1 \| grep \w+$"),
    re.compile(r"^docker logs quip-validator --since \S+ 2>&1 \| grep -iE '[a-z|_]+' \| tail -\d+$"),
    re.compile(r"^docker inspect -f '(State\.[A-Za-z]+|RestartCount)=' quip-validator$"),
    re.compile(r"^docker inspect --format '(\{\{\.[A-Za-z.]+\}\})( \{\{\.[A-Za-z.]+\}\})*' quip-validator$"),
    re.compile(r"^ls -l(d[a-z-]*)? /\S+ ?2>/dev/null$"),
    re.compile(r"^stat -c '%[a-zA-Z% ]+' /\S+$"),
    re.compile(r"^cd /\S+ && sha256sum -c \S+\.sha256$"),
    re.compile(r"^sha256sum -c \S+(/\S+)* 2>&1$"),
    re.compile(r"^tar -t[zv]+f \S+$"),
    re.compile(r"^find /\S+ -maxdepth \d+ -type d -name '?\w+'? 2>/dev/null$"),
    re.compile(r"^python3 -B <operator-home>/quip_stage/monitor_check\.py$"),
    re.compile(r"^date \+%\S+$"),
]

FORBIDDEN = re.compile(r"(rm |mv |cp |tee|>>|curl -X POST http(?!://127)|docker (stop|start|restart|kill|rm|create)|systemctl|reboot|mkfs|truncate|sed -i|chmod|chown|dd )")

# Read-only RPC method allow-list, order VIS-V0.1.2-RPC-ALLOWLIST section 1.
# Tuple, not set: membership is exact string equality against the caller's own
# value, so an unhashable argument still reaches the PermissionError below.
RPC_METHODS = (
    "chain_getHeader",
    "chain_getFinalizedHead",
    "system_health",
    "state_getStorage",
    "state_getKeysPaged",
)

# READ_SCOPE binds the PARAMS dimension of state_getStorage / state_getKeysPaged
# (order VIS-V0.2-1-W2-PARAMS-BINDING, verdict A amendment).  It is a different
# dimension from the RPC_METHODS allow-list above: that one gates the method-name
# string, this one gates which storage locations an allowed method may address.
#
# 3 entries.  Derived ONLY from the (pallet, item) pairs the vis/ tree actually
# reads (git grep enumeration of rpc()/storage_key call sites, 2026-12-09):
#   ("Session","Validators")     plain - health.py:21
#   ("Staking","CurrentEra")     plain - health.py:26, rewards.py:17
#   ("Staking","ErasRewardPoints") map - health.py:52-54 (state_getKeysPaged prefix)
#                                             health.py:58 (state_getStorage on a
#                                             node-returned key = prefix +
#                                             twox64Concat(u32 era))
# System/Account and EraRewards/* have zero call sites (account_storage_key is
# imported at health.py:3 but never called) and are deliberately absent: adding
# them would widen the allowed path set beyond what this suite reads.
#
# kind semantics:
#   plain - state_getStorage accepts EXACTLY the canonical storage_key(pallet,item);
#   map   - accepts a registered prefix + a suffix built by THAT item's declared hasher
#           and key width, per MAP_KEY_BINDINGS below: for a twox64Concat u32 key the
#           tail is xxh64(key_bytes, seed 0) as 8 little-endian hex followed by the key
#           bytes themselves (64 + 16 + 8 = 88 hex).  Still a schema allowance, never
#           "any hex under the prefix" — the digest half must match the recompute, so
#           shape alone admits nothing, and the width is not a global constant.
# Entries carry (pallet, item, kind) only — no state values or figures, categories
# only.  The per-item hasher lives in MAP_KEY_BINDINGS, not in the tuple, because the
# ratified tuple set is pinned exactly by test_read_scope_is_three_registered_entries.
#
# WITHDRAWN (order VIS-V0.2-3f-D3-D4-SCRUB section 1): the "prefix + exactly 8
# lowercase-hex chars (u32 key)" rule written into this file in 2a1fd47 — and the
# "Identity hasher" reading it rested on — is void, because that width was inferred
# from the suite's own fixture spelling (a u32 era index is 4 bytes, so the fixture
# key was written as prefix + 8 hex) and was never checked against one LIVE key;
# the measured keysPaged readback for eras 30/54/107 is twox64Concat, i.e. 88 hex,
# so under the old rule every real map read this suite attempted ended in DENIED.
#
# SUPERSEDED (same order, revision 1 = msg_1bcebc539e33): the first fix here bound
# "prefix + 24-hex tail + xxh64 recompute" GLOBALLY to every map prefix, taking 88 hex
# from the one item that had been sampled.  That global width is withdrawn too — suffix
# shape is a function of the item's hasher (the account families are Blake2_128Concat,
# prefix + 96 hex, and cannot be expressed as 24), so pinning one number would repair
# ErasRewardPoints and mint a fresh denial for the next family.  What follows is the
# per-item model.
READ_SCOPE = (
    ("Session", "Validators", "plain"),
    ("Staking", "CurrentEra", "plain"),
    ("Staking", "ErasRewardPoints", "map"),
)

# Hard cap for state_getKeysPaged count (order section 2; production flow asks 100).
RPC_KEYS_PAGED_MAX_COUNT = 1000
# Digest widths in hex chars, of the concat hashers this repo can already build with its
# own encoders: xxh64 = 8 bytes, blake2b digest_size=16 = 16 bytes.
_TWOX64_DIGEST_HEX_CHARS = 2 * 8
_BLAKE2_128_DIGEST_HEX_CHARS = 2 * 16

# Per-item map-key binding (order VIS-V0.2-3f revision 1).  The suffix a map key must
# carry is derived from the item's declared hasher and key width, so no single number is
# written across the map family: twox64Concat over a u32 era is 16 + 8 = 24 hex, while a
# Blake2_128Concat over a 32-byte AccountId is 32 + 64 = 96 hex.
#
# Listed ONLY where a measurement exists.  ErasRewardPoints is confirmed 3/3 by recompute
# against LIVE keys (eras 30 -> 01cfe8bf76ba27f0|1e000000, 54 -> 0381a5fc457aa15c|36000000,
# 107 -> 0482d0ba5ddf7dbd|6b000000).  Any other map item READ_SCOPE may gain is left out
# of this table until a live check ratifies it, and _storage_key_allowed DENIES an
# unlisted map entry rather than letting it inherit another item's binding.  Unratified is
# an evidence state, not a guess to fill in.
MAP_KEY_BINDINGS = {
    ("Staking", "ErasRewardPoints"): {"hasher": "twox64Concat", "key_bytes": 4},
}

_STORAGE_PLAIN_KEYS = frozenset(storage_key(p, i) for (p, i, k) in READ_SCOPE if k == "plain")
_STORAGE_MAP_PREFIXES = tuple(storage_key(p, i) for (p, i, k) in READ_SCOPE if k == "map")
_KEYS_PREFIXES = frozenset(storage_key(p, i) for (p, i, k) in READ_SCOPE)
_MAP_PREFIX_BINDINGS = {storage_key(p, i): b for (p, i), b in MAP_KEY_BINDINGS.items()}

_HEX_BODY = re.compile(r"[0-9a-fA-F]+")

# Denial messages carry the rejected DIMENSION category only — never the value —
# so refused inputs cannot leak into logs or reports through the exception text.
_DENIED_SHAPE = "VIS rpc params denied: positional params shape"
_DENIED_STORAGE_KEY = "VIS rpc params denied: storage key outside READ_SCOPE"
_DENIED_KEYS_PREFIX = "VIS rpc params denied: keys prefix outside READ_SCOPE"
_DENIED_KEYS_COUNT = "VIS rpc params denied: count not a plain int within 1..cap"
_DENIED_KEYS_START = "VIS rpc params denied: start key outside READ_SCOPE prefixes"


def _canonical_hex(value):
    """Normalize ONLY hex-body case and the 0x/0X prefix; return None otherwise.

    Canonical shape: '0x' + non-empty even-length ASCII hex, lowercased.
    Internal whitespace, double prefixes, odd-length bodies, unicode look-alikes,
    bare hex without a prefix (raw hex strings) and non-str types do NOT
    normalize — the caller denies them.  Normalization may never open a new path;
    it folds the two notation variants back to the canonical spelling first.
    Unlike the v0.1.2 method-name guard (verbatim equality, no normalization):
    method names are single tokens without a variant spelling space, storage-key
    hex strings do have one, so keys normalize and names do not.
    """
    if not isinstance(value, str):
        return None
    if value[:2] != "0x" and value[:2] != "0X":
        return None
    body = value[2:]
    if len(body) % 2 != 0 or not _HEX_BODY.fullmatch(body):
        return None
    return "0x" + body.lower()


def _map_tail_matches(tail, binding):
    """Verify one map key's suffix against the tail its DECLARED hasher would produce.

    ``tail`` is whatever follows the registered prefix.  For a concat hasher the layout is
    digest ++ key_bytes, so the payload is read from the end (``key_bytes`` wide) and its
    digest is re-derived with the repo's own encoder; identity stores the key raw and is
    therefore a pure width match.  A tail that has one hasher's length but another hasher's
    digest fails here — that is the difference between a per-item binding and a global
    width.  An unrecognised hasher name denies instead of defaulting open.  ``tail``
    arrives as lowercase even-length hex because _canonical_hex already normalized the
    whole key, so bytes.fromhex cannot fail on it.
    """
    hasher = binding["hasher"]
    key_hex = int(binding["key_bytes"]) * 2
    if hasher == "identity":
        return len(tail) == key_hex
    if hasher == "twox64Concat":
        digest_hex = _TWOX64_DIGEST_HEX_CHARS
    elif hasher == "blake2_128Concat":
        digest_hex = _BLAKE2_128_DIGEST_HEX_CHARS
    else:
        return False
    if len(tail) != digest_hex + key_hex:
        return False
    payload = bytes.fromhex(tail[digest_hex:])
    if hasher == "twox64Concat":
        return xxh64(payload, 0).to_bytes(8, "little").hex() == tail[:digest_hex]
    return blake2_128(payload).hex() == tail[:digest_hex]


def _storage_key_allowed(canon):
    if canon in _STORAGE_PLAIN_KEYS:
        return True
    for pfx in _STORAGE_MAP_PREFIXES:
        if canon.startswith(pfx):
            binding = _MAP_PREFIX_BINDINGS.get(pfx)
            if binding is None:
                # A map entry with no ratified hasher measurement denies here.  Falling
                # back to any other item's suffix rule is exactly the global-width defect
                # this table exists to prevent.
                return False
            return _map_tail_matches(canon[len(pfx):], binding)
    return False


def _start_key_allowed(canon):
    """Bound the state_getKeysPaged start dimension (order CODELI-QUIP-V03-D4 section 1-1).

    A continuation start must carry a registered READ_SCOPE prefix, checked against the
    SAME derived set that gates the prefix dimension (_KEYS_PREFIXES), so binding start
    registers no new value and opens no path of its own.  Until this binding the
    dimension was shape-gated only — any canonical hex passed, which is the W-3-lineage
    known limit recorded by VIS-V0.2-3f in test_allow_88_hex_start_key_for_the_page_walk.

    What is bound and what is not, one sentence (W-3): the start VALUE is READ_SCOPE-
    bound here; the walk's correctness still stands on node convention — pages arriving
    sorted and startKey honoured, inclusive or exclusive — neither of which this guard
    can verify, and health.py's page walk is written to tolerate both.
    """
    return any(canon.startswith(pfx) for pfx in _KEYS_PREFIXES)


def _check_get_storage_params(params):
    if not isinstance(params, list) or len(params) != 1:
        raise PermissionError(_DENIED_SHAPE)
    canon = _canonical_hex(params[0])
    if canon is None or not _storage_key_allowed(canon):
        raise PermissionError(_DENIED_STORAGE_KEY)


def _check_get_keys_params(params):
    if not isinstance(params, list) or len(params) != 3:
        raise PermissionError(_DENIED_SHAPE)
    prefix, count, start = params
    canon_prefix = _canonical_hex(prefix)
    if canon_prefix is None or canon_prefix not in _KEYS_PREFIXES:
        raise PermissionError(_DENIED_KEYS_PREFIX)
    # bool is an int subclass in Python: reject it before any numeric compare.
    if isinstance(count, bool) or not isinstance(count, int) or \
            not 1 <= count <= RPC_KEYS_PAGED_MAX_COUNT:
        raise PermissionError(_DENIED_KEYS_COUNT)
    if start is not None:
        canon_start = _canonical_hex(start)
        if canon_start is None or not _start_key_allowed(canon_start):
            raise PermissionError(_DENIED_KEYS_START)


def assert_readonly(cmd: str):
    if FORBIDDEN.search(cmd):
        raise PermissionError(f"VIS refuses non-read-only command: {cmd!r}")
    if not any(p.match(cmd.strip()) for p in READONLY_PATTERNS):
        raise PermissionError(f"VIS command not on read-only whitelist: {cmd!r}")


def ssh_run(host: str, cmd: str, stdin_data: bytes = None, timeout: int = 25) -> str:
    """Run whitelisted read-only command over ssh; return stdout."""
    assert_readonly(cmd)
    r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", host, cmd],
                       input=stdin_data, capture_output=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"ssh rc={r.returncode}: {r.stderr.decode(errors='replace')[:200]}")
    return r.stdout.decode(errors="replace").strip()


def rpc(host: str, method: str, params=None, timeout: int = 25):
    """Send a JSON-RPC call, gated on RPC_METHODS (names) and READ_SCOPE (params).

    Allowed methods (read-only channel, order VIS-V0.1.2-RPC-ALLOWLIST section 1):
      chain_getHeader, chain_getFinalizedHead, system_health,
      state_getStorage, state_getKeysPaged.
    Anything else raises PermissionError.  The reason for pinning the set is that
    the RPC endpoint is reachable for reads only; submission and code-change
    methods must not be callable from this suite at all.

    Two guards bind two different dimensions (order VIS-V0.2-1-W2-PARAMS-BINDING):
      1. method name - RPC_METHODS, exact string equality, no normalization
         (v0.1.2; unchanged);
      2. params - READ_SCOPE, state_getStorage only (a) the canonical key of a
         plain entry or (b) a registered map prefix + the suffix that entry's OWN
         hasher produces (MAP_KEY_BINDINGS: twox64Concat over a u32 era = 16-hex
         digest + 8-hex key);
         state_getKeysPaged only a registered prefix, count in 1..1000 as a
         plain int (bool rejected first, it is an int subclass), start key None
         or a canonical hash.  Keys normalize ONLY for hex-body case and the
         0x/0X prefix before comparison; anything else that does not fall to
         the canonical shape is denied, so normalization opens no new path.
         Other methods keep whatever params their callers pass — this order
         binds the storage dimension only.
    Every denial is PermissionError raised BEFORE any transport call: the guard
    is total — inputs of any type (unhashable, exotic, wrong-shaped) terminate
    as PermissionError, never TypeError, so a failed comparison can not become
    a pass-through.  Denial messages name the rejected dimension category only,
    never the value.
    """
    if method not in RPC_METHODS:
        raise PermissionError("VIS rpc method not on read-only allow-list")
    if method == "state_getStorage":
        _check_get_storage_params(params)
    elif method == "state_getKeysPaged":
        _check_get_keys_params(params)
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or []}).encode()
    out = ssh_run(host, "curl -s -m 8 -X POST -H Content-Type:application/json --data-binary @- http://127.0.0.1:9944",
                  stdin_data=payload, timeout=timeout)
    d = json.loads(out)
    if "error" in d:
        raise RuntimeError(f"RPC error {method}: {d['error']}")
    return d.get("result")
