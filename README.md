# Storage QA Regression Framework

A Python-based storage qualification and regression detection framework that automates performance validation for sequential and random I/O workloads using **fio**, generating **baseline comparisons, regression gates, triage bundles, and CI-ready reports**.

Designed to mirror real **storage QA / systems validation workflows** used in large-scale production environments.

---

## Key Features

- Executes configurable **fio workloads** (sequential, random, mixed read/write).
- Generates **baseline vs current performance comparisons**.
- Detects **IOPS regressions and latency spikes** using configurable thresholds.
- Produces:
  - **HTML performance reports**
  - **Machine-readable JSON outputs for CI gating**
  - **Triage bundles** (disk info, OS context, timestamps, storage metadata).
- Includes **unit tests + GitHub Actions CI** for production-style validation.

---

## Architecture

```
configs/        → workload + regression thresholds  
src/storageqa/  → core framework (runner, parser, baseline, reporting, gate)  
results/        → raw fio outputs + metrics + triage bundles  
reports/        → HTML + JSON comparison reports  
tests/          → unit tests  
```

---

## Installation

```bash
git clone <your-repo-url>
cd storage-qa-framework

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Running a Full Qualification Cycle

### 1. Execute workloads

```bash
python -m src.storageqa.cli run
```

Creates:

```
results/<timestamp>/
  ├── metrics.json
  ├── meta.json
  ├── *.fio.json
  └── triage/
```

---

### 2. Save baseline

```bash
python -m src.storageqa.cli baseline
```

Stores:

```
baseline.json
```

---

### 3. Compare against baseline

```bash
python -m src.storageqa.cli compare
```

Outputs:

```
reports/report.html  
reports/report.json  
```

---

### 4. CI regression gate

```bash
python -m src.storageqa.gate
```

- **PASS** → no regressions  
- **FAIL** → workload flagged for IOPS drop or latency increase  

---

## Configuring Workloads & Thresholds

Edit:

```
configs/workloads.yaml
```

Example:

```yaml
device: "/tmp/storageqa_testfile"
size: "1G"
runtime_sec: 30

thresholds:
  iops_regression_pct: -12
  lat_regression_pct: 12

jobs:
  - name: "seq_read"
    rw: "read"
    bs: "1M"
    iodepth: 16
```

---

## Example Outputs

The framework generates:

- **Color-coded HTML regression dashboard**
- **Structured JSON for CI/CD automation**
- **Per-run triage diagnostics** for debugging and root-cause analysis

This mirrors real **storage validation pipelines** used in production systems.

---

## Screenshots

### Sample Regression Report (HTML)
![Regression Report](docs/report.png)

### Per-run Triage Bundle (Diagnostics)
![Triage Bundle](docs/triage.png)

### CI (GitHub Actions)
![CI](docs/ci.png)

---

## Testing

```bash
pytest -q
```

---

## CI

GitHub Actions automatically:

- installs dependencies  
- runs unit tests  
- validates framework health  

---

## Skills Demonstrated

- Storage performance validation  
- Automated regression detection  
- Systems debugging & triage  
- Python CLI tooling & parsing  
- CI/CD integration  
- Data analysis & reporting  

---

## Author

**Thilisitha Chelsea Vadlapati**  
MS Information Systems – Data Science  
Focused on **Systems, Storage, and Data Infrastructure Engineering**

---

## License

MIT License
