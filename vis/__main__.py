import argparse
import json
import os
import sys

from .modules import health, keys, rewards, traffic, report, alert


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
