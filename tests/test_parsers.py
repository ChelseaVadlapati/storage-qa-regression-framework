import json
from pathlib import Path
from src.storageqa.parsers import parse_fio_json

def test_parse_fio_json_smoke(tmp_path: Path):
    sample = {
        "jobs": [{
            "jobname": "seq_read",
            "read": {"iops": 1234, "bw": 999, "lat_ns": {"mean": 1000}, "clat_ns": {"percentile": {"95.000000": 2000}}},
            "write": {"iops": 0, "bw": 0, "lat_ns": {"mean": 0}, "clat_ns": {"percentile": {"95.000000": 0}}}
        }]
    }
    p = tmp_path / "fio.json"
    p.write_text(json.dumps(sample))

    m = parse_fio_json(p)
    assert m["name"] == "seq_read"
    assert m["read"]["iops"] == 1234
    assert m["read"]["lat_ns_mean"] == 1000
    assert m["read"]["clat_ns_p95"] == 2000
