from __future__ import annotations

from pathlib import Path
from math import nan
import matplotlib.pyplot as plt


def _to_float_or_nan(x):
    """
    Use NaN for missing values so matplotlib skips plotting those bars.
    This avoids fake '0' bars for read-only / write-only workloads.
    """
    if x is None:
        return nan
    try:
        return float(x)
    except (TypeError, ValueError):
        return nan


def plot_diffs(diffs: list[dict], out_dir: Path):
    """
    Creates bar charts for:
      - Read/Write IOPS % change
      - Read/Write Latency % change

    Saves into out_dir / "plots":
      - iops_pct.png
      - lat_pct.png
    """
    plots_dir = out_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)

    jobs = [d.get("name", "unknown") for d in diffs]
    x = list(range(len(jobs)))

    read_iops = [_to_float_or_nan(d.get("read", {}).get("iops", {}).get("pct")) for d in diffs]
    write_iops = [_to_float_or_nan(d.get("write", {}).get("iops", {}).get("pct")) for d in diffs]
    read_lat = [_to_float_or_nan(d.get("read", {}).get("lat_ns_mean", {}).get("pct")) for d in diffs]
    write_lat = [_to_float_or_nan(d.get("write", {}).get("lat_ns_mean", {}).get("pct")) for d in diffs]

    # --- IOPS chart ---
    plt.figure(figsize=(9, 4))
    plt.bar([i - 0.2 for i in x], read_iops, width=0.4, label="Read IOPS %")
    plt.bar([i + 0.2 for i in x], write_iops, width=0.4, label="Write IOPS %")
    plt.xticks(x, jobs, rotation=20, ha="right")
    plt.ylabel("% change vs baseline")
    plt.title("IOPS % Change vs Baseline")
    plt.axhline(0, linewidth=1)
    plt.legend()
    plt.tight_layout()
    plt.savefig(plots_dir / "iops_pct.png", dpi=160)
    plt.close()

    # --- Latency chart ---
    plt.figure(figsize=(9, 4))
    plt.bar([i - 0.2 for i in x], read_lat, width=0.4, label="Read Lat %")
    plt.bar([i + 0.2 for i in x], write_lat, width=0.4, label="Write Lat %")
    plt.xticks(x, jobs, rotation=20, ha="right")
    plt.ylabel("% change vs baseline")
    plt.title("Latency % Change vs Baseline")
    plt.axhline(0, linewidth=1)
    plt.legend()
    plt.tight_layout()
    plt.savefig(plots_dir / "lat_pct.png", dpi=160)
    plt.close()
