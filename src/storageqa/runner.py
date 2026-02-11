import json, subprocess, time, yaml
import platform
from pathlib import Path
from .parsers import parse_fio_json
from .utils import now_ts, get_sysinfo
from .triage import capture_triage



def run_fio(job, device, size, runtime_sec, out_path: Path):
    is_mac = platform.system() == "Darwin"
    ioengine = "posixaio" if is_mac else "libaio"
    direct = "0" if is_mac else "1"

    fio_cmd = [
        "fio",
        f"--name={job['name']}",
        f"--filename={device}",
        f"--size={size}",
        f"--rw={job['rw']}",
        f"--bs={job['bs']}",
        f"--iodepth={job['iodepth']}",
        f"--runtime={runtime_sec}",
        "--time_based=1",
        f"--direct={direct}",
        f"--ioengine={ioengine}",
        "--output-format=json",
    ]

    if "rwmixread" in job:
        fio_cmd.append(f"--rwmixread={job['rwmixread']}")

    start = time.time()
    proc = subprocess.run(fio_cmd, capture_output=True, text=True)
    end = time.time()

    if proc.returncode != 0:
        out_path.write_text(proc.stdout + "\n\nSTDERR:\n" + proc.stderr)
        return {"name": job["name"], "ok": False, "error": proc.stderr[-4000:]}

    out_path.write_text(proc.stdout)
    return {"name": job["name"], "ok": True, "seconds": round(end - start, 2)}

def run_suite(config_path: Path, out_dir: Path):
    cfg = yaml.safe_load(config_path.read_text())
    suite_id = now_ts()
    suite_dir = out_dir / suite_id
    suite_dir.mkdir(parents=True, exist_ok=True)
    capture_triage(suite_dir)


    meta = {"suite_id": suite_id, "sysinfo": get_sysinfo(), "config": cfg}
    (suite_dir / "meta.json").write_text(json.dumps(meta, indent=2))

    metrics = []

    for job in cfg["jobs"]:
        raw_path = suite_dir / f"{job['name']}.fio.json"
        res = run_fio(job, cfg["device"], cfg["size"], cfg["runtime_sec"], raw_path)

        if not res.get("ok"):
            continue

        metrics.append(parse_fio_json(raw_path))

    (suite_dir / "metrics.json").write_text(json.dumps(metrics, indent=2))
    return str(suite_dir)
