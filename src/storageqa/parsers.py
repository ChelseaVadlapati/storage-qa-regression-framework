import json
from pathlib import Path

def parse_fio_json(path: Path) -> dict:
    data = json.loads(path.read_text())
    job = data["jobs"][0]

    def pick(io):
        return {
            "iops": io.get("iops", 0),
            "bw_kbps": io.get("bw", 0),
            "lat_ns_mean": io.get("lat_ns", {}).get("mean", 0),
            "clat_ns_p95": io.get("clat_ns", {}).get("percentile", {}).get("95.000000", 0),
        }

    return {
        "name": job["jobname"],
        "read": pick(job.get("read", {})),
        "write": pick(job.get("write", {})),
    }
