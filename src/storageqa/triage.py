from __future__ import annotations

import subprocess
from datetime import datetime
from pathlib import Path


# ------------------------------------------------------------
# Internal helpers
# ------------------------------------------------------------

def _write(path: Path, text: str):
    """Safely write text to a file."""
    path.write_text(text, encoding="utf-8", errors="ignore")


def _run(cmd: list[str]) -> str:
    """
    Run a shell command and return stdout (or stderr if stdout empty).
    Never raises exceptions — always returns a string.
    """
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True)
        out = (proc.stdout or "").strip()
        err = (proc.stderr or "").strip()
        return out if out else err
    except Exception as e:
        return f"ERROR running {cmd!r}: {e}"


# ------------------------------------------------------------
# Core triage collection
# ------------------------------------------------------------

def collect_triage_bundle(suite_dir: Path):
    """
    Collect system + storage diagnostics for debugging regressions.

    Output:
        results/<suite_id>/triage/
            timestamp_utc.txt
            uname.txt
            sw_vers.txt
            diskutil_list.txt
            storage_info.txt
            nvme_info.txt
            lsblk.txt
            nvme_list.txt
    """
    triage_dir = suite_dir / "triage"
    triage_dir.mkdir(parents=True, exist_ok=True)

    # --- Timestamp ---
    _write(triage_dir / "timestamp_utc.txt", datetime.utcnow().isoformat() + "Z")

    # --- System info ---
    _write(triage_dir / "uname.txt", _run(["uname", "-a"]))
    _write(triage_dir / "sw_vers.txt", _run(["sw_vers"]))  # macOS safe

    # --- Storage inventory (macOS) ---
    _write(triage_dir / "diskutil_list.txt", _run(["diskutil", "list"]))
    _write(triage_dir / "storage_info.txt", _run(["system_profiler", "SPStorageDataType"]))
    _write(triage_dir / "nvme_info.txt", _run(["system_profiler", "SPNVMeDataType"]))

    # --- Linux fallbacks (safe if commands missing) ---
    _write(triage_dir / "lsblk.txt", _run(["lsblk"]))
    _write(triage_dir / "nvme_list.txt", _run(["nvme", "list"]))


# ------------------------------------------------------------
# Utility: latest suite directory
# ------------------------------------------------------------

def latest_suite_dir(results_dir: Path) -> Path:
    """
    Return the newest suite directory inside results/.
    Assumes timestamp-style folder names.
    """
    suites = [p for p in results_dir.iterdir() if p.is_dir()]
    if not suites:
        raise FileNotFoundError(f"No suite directories found under {results_dir}")
    return sorted(suites)[-1]


# ------------------------------------------------------------
# Backward-compatibility alias
# ------------------------------------------------------------

def capture_triage(suite_dir: Path):
    """
    Compatibility wrapper used by older runner.py imports.
    Keeps existing code working without modification.
    """
    collect_triage_bundle(suite_dir)
