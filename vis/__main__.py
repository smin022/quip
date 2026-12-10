import argparse
import json
import os
import sys

from .core import transport
from .modules import health, keys, rewards, traffic, report, alert

# Hasher names the guard's own encoders can build a key from (vis/core/encoding.py:
# xxh64 for twox64Concat, blake2_128 for blake2_128Concat; identity needs no encoder).
_KNOWN_HASHERS = ("twox64Concat", "blake2_128Concat", "identity")


def config_integrity_failures(unit_rate, seconds_per_block, era_seconds, blocks_per_era,
                              map_key_bindings, read_scope, known_hashers=_KNOWN_HASHERS):
    """Return the NAMES of failed startup conditions; empty list means the config is sound.

    Pure by construction (order CODELI-QUIP-V03-D4 section 1-2): every value arrives as
    an argument, nothing global is consumed, nothing is mutated.  A name list is the
    whole report — the cause line quotes item names only, never the offending values,
    the same no-value convention the transport denials use.
    """
    failures = []
    if not unit_rate > 0:
        failures.append("UNIT_RATE")
    if not seconds_per_block > 0:
        failures.append("SECONDS_PER_BLOCK")
    if era_seconds != blocks_per_era * seconds_per_block:
        failures.append("ERA_SECONDS")
    for (pallet, item), binding in map_key_bindings.items():
        if binding.get("hasher") not in tuple(known_hashers):
            failures.append("MAP_KEY_BINDINGS")
            break
    seen = set()
    for entry in read_scope:
        pair = tuple(entry[:2])
        if pair in seen:
            failures.append("READ_SCOPE")
            break
        seen.add(pair)
    return failures


def _run_all(host):
    h = health.run(host)
    k = keys.run(host)
    rw = rewards.run(host)
    t = traffic.run(host)
    return h, k, rw, t


def main(argv=None):
    ap = argparse.ArgumentParser(prog="vis", description="QUIP Validator Intelligence Suite v0.1 (read-only)")
    ap.add_argument("cmd", choices=["health", "keys", "rewards", "traffic", "audit", "alert"])
    ap.add_argument("--host", default=os.environ.get("QUIP_HOST", "USER@QUIP-VALIDATOR-HOST"),
                    help="ssh target; set QUIP_HOST env or flag (no built-in internal endpoint)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", default=None, help="markdown file for audit")
    ap.add_argument("--verify-archive", default=None, metavar="BASENAME", help="sha256 -c + tar listing (no extraction)")
    a = ap.parse_args(argv)

    # Startup fail-fast (order CODELI-QUIP-V03-D4 section 1-2): every command runs on
    # these constants, so a broken config must exit nonzero BEFORE any partial run —
    # no RPC, no shell, no output document.  Cause line names items only, no values.
    failures = config_integrity_failures(
        rewards.UNIT_RATE, traffic.SECONDS_PER_BLOCK, traffic.ERA_SECONDS,
        traffic.BLOCKS_PER_ERA, transport.MAP_KEY_BINDINGS, transport.READ_SCOPE)
    if failures:
        print("vis: startup config check failed: " + ", ".join(failures),
              file=sys.stderr)
        return 2

    if a.verify_archive:
        out = keys.verify_archive(a.host, a.verify_archive)
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0

    if a.cmd == "health":
        out = health.run(a.host)
    elif a.cmd == "keys":
        out = keys.run(a.host)
    elif a.cmd == "rewards":
        out = rewards.run(a.host)
    elif a.cmd == "traffic":
        out = traffic.run(a.host)
    elif a.cmd in ("audit", "alert"):
        h, k, rw, t = _run_all(a.host)
        if a.cmd == "alert":
            out = alert.evaluate(h, k, rw, t)
            print(json.dumps(out, ensure_ascii=False, indent=1))
            return out["exit"]
        doc = report.audit_doc(a.host, h, k, rw, t)
        if a.out:
            with open(a.out, "w", encoding="utf-8") as f:
                f.write(doc)
            print("written:", a.out)
        else:
            print(doc)
        return 0
    else:
        out = {}

    print(json.dumps(out, ensure_ascii=False, indent=1))
    v = str(out.get("verdict", "PASS"))
    return 0 if v.startswith("PASS") else 1


if __name__ == "__main__":
    sys.exit(main())
