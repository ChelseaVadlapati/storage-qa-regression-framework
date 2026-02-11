from pathlib import Path
import matplotlib.pyplot as plt

def _val(x):
    # Treat None as 0 for plotting
    return 0.0 if x is None else float(x)

def plot_diffs(diffs: list[dict], out_dir: Path):
    """
    Creates bar charts for:
      - Read/Write IOPS % change
      - Read/Write Latency % change
    Saves into out_dir / "plots".
    """
    plots_dir = out_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)

    jobs = [d["name"] for d in diffs]

    read_iops = [_val(d["read"]["iops"]["pct"]) for d in diffs]
    write_iops = [_val(d["write"]["iops"]["pct"]) for d in diffs]
    read_lat = [_val(d["read"]["lat_ns_mean"]["pct"]) for d in diffs]
    write_lat = [_val(d["write"]["lat_ns_mean"]["pct"]) for d in diffs]

    # --- IOPS chart ---
    plt.figure()
    x = range(len(jobs))
    plt.bar([i - 0.2 for i in x], read_iops, width=0.4, label="Read IOPS %")
    plt.bar([i + 0.2 for i in x], write_iops, width=0.4, label="Write IOPS %")
    plt.xticks(list(x), jobs, rotation=20, ha="right")
    plt.ylabel("% change vs baseline")
    plt.title("IOPS % Change vs Baseline")
    plt.legend()
    plt.tight_layout()
    plt.savefig(plots_dir / "iops_pct.png", dpi=160)
    plt.close()

    # --- Latency chart ---
    plt.figure()
    plt.bar([i - 0.2 for i in x], read_lat, width=0.4, label="Read Lat %")
    plt.bar([i + 0.2 for i in x], write_lat, width=0.4, label="Write Lat %")
    plt.xticks(list(x), jobs, rotation=20, ha="right")
    plt.ylabel("% change vs baseline")
    plt.title("Latency % Change vs Baseline")
    plt.legend()
    plt.tight_layout()
    plt.savefig(plots_dir / "lat_pct.png", dpi=160)
    plt.close()
