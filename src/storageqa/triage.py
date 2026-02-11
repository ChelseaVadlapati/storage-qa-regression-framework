import subprocess
from pathlib import Path
from datetime import datetime

def _run(cmd: list[str]) -> str:
    p = subprocess.run(cmd, capture_output=True, text=True)
    out = (p.stdout or "") + ("\n" + p.stderr if p.stderr else "")
    return out.strip()

def capture_triage(run_dir: Path):
    triage_dir = run_dir / "triage"
    triage_dir.mkdir(parents=True, exist_ok=True)

    (triage_dir / "timestamp_utc.txt").write_text(datetime.utcnow().isoformat() + "Z\n")

    # System context
    (triage_dir / "uname.txt").write_text(_run(["uname", "-a"]) + "\n")
    (triage_dir / "sw_vers.txt").write_text(_run(["sw_vers"]) + "\n")

    # Storage context (macOS)
    (triage_dir / "diskutil_list.txt").write_text(_run(["diskutil", "list"]) + "\n")
    (triage_dir / "storage_info.txt").write_text(_run(["system_profiler", "SPStorageDataType"]) + "\n")

    # NVMe info (may be empty depending on hardware)
    (triage_dir / "nvme_info.txt").write_text(_run(["system_profiler", "SPNVMeDataType"]) + "\n")
