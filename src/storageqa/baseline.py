import json
from pathlib import Path
from .report import render_report

def latest_suite_dir(results_dir: Path) -> Path:
    suites = sorted([p for p in results_dir.iterdir() if p.is_dir()])
    if not suites:
        raise RuntimeError("No runs found")
    return suites[-1]

def save_baseline(results_dir: Path, baseline_path: Path):
    suite = latest_suite_dir(results_dir)
    metrics = json.loads((suite / "metrics.json").read_text())
    baseline_path.write_text(json.dumps(metrics, indent=2))

def pct_change(base, curr):
    if base == 0:
        return None
    return round(((curr - base) / base) * 100, 2)

def compare_to_baseline(results_dir: Path, baseline_path: Path, report_dir: Path):
    suite = latest_suite_dir(results_dir)

    # Load current metrics + meta (for thresholds)
    current = json.loads((suite / "metrics.json").read_text())
    meta = json.loads((suite / "meta.json").read_text())

    # Load baseline metrics
    baseline = json.loads(baseline_path.read_text())
    base_map = {m["name"]: m for m in baseline}

    # Thresholds can be set in configs/workloads.yaml under:
    # thresholds:
    #   iops_regression_pct: -10
    #   lat_regression_pct: 10
    thr = (meta.get("config", {}) or {}).get("thresholds", {}) or {}
    iops_thr = float(thr.get("iops_regression_pct", -10))
    lat_thr = float(thr.get("lat_regression_pct", 10))

    def is_regression_iops(pct):
        # IOPS drop beyond threshold (negative number)
        return pct is not None and pct < iops_thr

    def is_regression_lat(pct):
        # Latency increase beyond threshold (positive number)
        return pct is not None and pct > lat_thr

    diffs = []

    for m in current:
        b = base_map.get(m["name"])
        if not b:
            continue

        read_iops_pct = pct_change(b["read"]["iops"], m["read"]["iops"])
        write_iops_pct = pct_change(b["write"]["iops"], m["write"]["iops"])
        read_lat_pct = pct_change(b["read"]["lat_ns_mean"], m["read"]["lat_ns_mean"])
        write_lat_pct = pct_change(b["write"]["lat_ns_mean"], m["write"]["lat_ns_mean"])

        flags = {
            "read_iops_regression": is_regression_iops(read_iops_pct),
            "write_iops_regression": is_regression_iops(write_iops_pct),
            "read_lat_regression": is_regression_lat(read_lat_pct),
            "write_lat_regression": is_regression_lat(write_lat_pct),
        }

        diffs.append({
            "name": m["name"],
            "read": {
                "iops": {"pct": read_iops_pct},
                "lat_ns_mean": {"pct": read_lat_pct},
            },
            "write": {
                "iops": {"pct": write_iops_pct},
                "lat_ns_mean": {"pct": write_lat_pct},
            },
            "flags": flags,
            "any_regression": any(flags.values()),
            "thresholds": {
                "iops_regression_pct": iops_thr,
                "lat_regression_pct": lat_thr,
            }
        })

    # CI-friendly JSON output
    (report_dir / "report.json").write_text(json.dumps(diffs, indent=2))

    # HTML report
    render_report(diffs, report_dir / "report.html")
