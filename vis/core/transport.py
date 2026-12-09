"""Read-only transport: RPC via ssh+curl stdin, whitelisted remote shell reads.

Safety contract (order CODELI-QUIP-DEV-001 §5):
  - remote shell command must FULLY match READONLY_PATTERNS (docker logs/inspect-state,
    ls/stat/find/md5sum-free, sha256sum -c, tar -t, RPC curl to localhost 9944);
  - anything else raises. No writes, no restarts, no state changes, ever.
"""
import json
import re
import subprocess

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
    """Send a JSON-RPC call, gated on RPC_METHODS.

    Allowed methods (read-only channel, order VIS-V0.1.2-RPC-ALLOWLIST section 1):
      chain_getHeader, chain_getFinalizedHead, system_health,
      state_getStorage, state_getKeysPaged.
    Anything else raises PermissionError.  The reason for pinning the set is that
    the RPC endpoint is reachable for reads only; submission and code-change
    methods must not be callable from this suite at all.

    The guard binds the method-name dimension only.  It compares the caller's
    string verbatim (no strip, no casefold) and constrains nothing else: params,
    the chosen host, and the underlying command remain subject to their own
    checks, not to this one.
    """
    if method not in RPC_METHODS:
        raise PermissionError("VIS rpc method not on read-only allow-list")
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or []}).encode()
    out = ssh_run(host, "curl -s -m 8 -X POST -H Content-Type:application/json --data-binary @- http://127.0.0.1:9944",
                  stdin_data=payload, timeout=timeout)
    d = json.loads(out)
    if "error" in d:
        raise RuntimeError(f"RPC error {method}: {d['error']}")
    return d.get("result")
