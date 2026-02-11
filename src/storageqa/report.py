from jinja2 import Template
from pathlib import Path

TEMPLATE = Template("""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Storage QA Report</title>

  <style>
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
      background: #f6f8fa;
      margin: 0;
      padding: 24px;
      color: #222;
    }
    .container {
      max-width: 1100px;
      margin: auto;
      background: white;
      border-radius: 12px;
      padding: 24px 28px;
      box-shadow: 0 8px 24px rgba(0,0,0,0.08);
    }
    h1 { margin: 0 0 6px 0; font-size: 26px; }
    .summary { margin: 10px 0 18px 0; font-size: 14px; color: #555; }

    .grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
      margin: 12px 0 18px 0;
    }
    .card {
      border: 1px solid #e5e7eb;
      border-radius: 12px;
      padding: 12px;
      background: #fff;
    }
    .card h3 { margin: 0 0 10px 0; font-size: 14px; color: #333; }
    .card img { width: 100%; border-radius: 10px; border: 1px solid #eee; }

    table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    th, td { padding: 10px 12px; text-align: left; border-bottom: 1px solid #e5e7eb; font-size: 14px; }
    th { background: #f9fafb; font-weight: 600; color: #444; }
    tr:hover { background: #f3f4f6; }

    .row-regression { background: #fff1f2; }
    .badge {
      display: inline-block;
      padding: 4px 8px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 700;
    }
    .badge-ok { background: #e6f4ea; color: #137333; }
    .badge-reg { background: #fdecea; color: #c5221f; }

    .muted { margin-top: 14px; font-size: 13px; color: #666; }
  </style>
</head>

<body>
  <div class="container">
    <h1>Storage QA Comparison Report</h1>

    {% set total = diffs|length %}
    {% set reg_count = 0 %}
    {% for d in diffs %}
      {% if d.flags.read_iops_regression or d.flags.write_iops_regression or d.flags.read_lat_regression or d.flags.write_lat_regression %}
        {% set reg_count = reg_count + 1 %}
      {% endif %}
    {% endfor %}

    <div class="summary">
      <strong>{{ total }}</strong> workloads tested ·
      <strong>{{ reg_count }}</strong> workloads flagged
    </div>

    <div class="grid">
      <div class="card">
        <h3>IOPS % Change vs Baseline</h3>
        <img src="plots/iops_pct.png" alt="IOPS chart">
      </div>
      <div class="card">
        <h3>Latency % Change vs Baseline</h3>
        <img src="plots/lat_pct.png" alt="Latency chart">
      </div>
    </div>

    <table>
      <tr>
        <th>Job</th>
        <th>Read IOPS %</th>
        <th>Write IOPS %</th>
        <th>Read Lat %</th>
        <th>Write Lat %</th>
        <th>Status</th>
      </tr>

      {% for d in diffs %}
      {% set any_reg = d.flags.read_iops_regression
                       or d.flags.write_iops_regression
                       or d.flags.read_lat_regression
                       or d.flags.write_lat_regression %}
      <tr class="{{ 'row-regression' if any_reg else '' }}">
        <td><strong>{{ d.name }}</strong></td>
        <td>{{ d.read.iops.pct if d.read.iops.pct is not none else "-" }}</td>
        <td>{{ d.write.iops.pct if d.write.iops.pct is not none else "-" }}</td>
        <td>{{ d.read.lat_ns_mean.pct if d.read.lat_ns_mean.pct is not none else "-" }}</td>
        <td>{{ d.write.lat_ns_mean.pct if d.write.lat_ns_mean.pct is not none else "-" }}</td>
        <td>
          {% if any_reg %}
            <span class="badge badge-reg">REGRESSION</span>
          {% else %}
            <span class="badge badge-ok">OK</span>
          {% endif %}
        </td>
      </tr>
      {% endfor %}
    </table>

    <p class="muted">
      "-" means not applicable for that workload (e.g., write metrics on read-only tests).
    </p>
  </div>
</body>
</html>
""")

def render_report(diffs, out_path: Path):
    out_path.write_text(TEMPLATE.render(diffs=diffs), encoding="utf-8")
