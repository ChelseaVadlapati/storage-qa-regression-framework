import json
import sys
from pathlib import Path

def main():
    report_path = Path("reports/report.json")
    if not report_path.exists():
        print("ERROR: reports/report.json not found. Run compare first.")
        return 2

    data = json.loads(report_path.read_text())
    regressions = [d for d in data if d.get("any_regression")]

    if regressions:
        print(f"FAIL: {len(regressions)} workload(s) flagged as regression:")
        for r in regressions:
            print(f" - {r['name']}")
        return 1

    print("PASS: No regressions detected.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
