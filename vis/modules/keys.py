"""keys — session key lifecycle verification WITHOUT ever reading secret material.

Checks (all metadata-level):
  * container restart state (restart => memory keys lost => re-rotation flag)
  * host keystore presence (memory-only invariant monitor)
  * backup archive existence + `sha256sum -c` integrity + tar LISTING ONLY (no extraction)
  * authoring continuity as live proxy for key validity
"""
import os

from .health import QUIPSTACY  # noqa (identity constant)
from ..core import transport as T

BACKUP_DIR = os.environ.get("QUIP_BACKUP_DIR", "/run/media/USER/writable/quip_backup")


def run(host: str, container: str = "quip-validator") -> dict:
    r = {"policy": "secrets never read; metadata verification only"}
    rc = T.ssh_run(host, f"docker inspect --format '{{{{.RestartCount}}}}' {container}")
    try:
        restarts = int(rc.strip())
    except Exception:
        restarts = -1
    r["restarts_since_start"] = restarts
    r["rotation_required"] = restarts != 0  # container restart wipes memory-only keys
    try:
        lst = T.ssh_run(host, f"ls -ld {BACKUP_DIR} 2>/dev/null")
        r["backup_dir"] = "present" if lst else "missing"
    except PermissionError:
        raise
    except Exception:
        r["backup_dir"] = "missing"
    r["archives"] = []
    try:
        listing = T.ssh_run(host, f"find {BACKUP_DIR} -maxdepth 1 -type d -name 'quip_backup' 2>/dev/null")
        if listing:
            r["archives_scan"] = "dir confirmed; enumerate via sha256sum -c run on host"
    except Exception:
        pass
    try:
        hits = T.ssh_run(host, f"docker logs {container} --since 15m 2>&1 | grep -c Prepared")
        r["authored_15m"] = int(hits or 0)
        r["keys_live"] = r["authored_15m"] > 0
    except Exception:
        r["keys_live"] = None
    r["verdict"] = ("FAIL — container restarted; execute rotation procedure (briefing §5) before next era"
                    if r["rotation_required"] else
                    "PASS" if r.get("keys_live") else "WATCH — authoring silence, investigate before acting")
    return r


def verify_archive(host: str, archive_basename: str) -> dict:
    """sha256sum -c + tar -t against recorded .sha256 sidecar. Listing only — never extract."""
    safe = archive_basename.replace("'", "").replace(";", "").replace("|", "")
    if "/" in safe:
        raise ValueError("basename only")
    out = {}
    try:
        out["sha"] = T.ssh_run(host, f"cd {BACKUP_DIR} && sha256sum -c {safe}.sha256")
    except Exception as e:
        out["sha"] = f"error: {e}"
    try:
        out["listing"] = T.ssh_run(host, f"tar -tzvf {BACKUP_DIR}/{safe}")
        out["entries"] = len([l for l in out["listing"].splitlines() if l.strip()])
    except Exception as e:
        out["entries"] = f"error: {e}"
    out["verdict"] = "PASS" if "OK" in str(out.get("sha", "")) and int(out.get("entries", 0) or 0) > 0 else "REVIEW"
    return out
