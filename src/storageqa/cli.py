from pathlib import Path
import typer
from rich import print
from .runner import run_suite
from .baseline import save_baseline, compare_to_baseline

app = typer.Typer()

@app.command()
def run(config: Path = Path("configs/workloads.yaml")):
    Path("results").mkdir(exist_ok=True)
    result = run_suite(config, Path("results"))
    print(f"[green]Run complete:[/green] {result}")

@app.command()
def baseline():
    save_baseline(Path("results"), Path("baseline.json"))
    print("[green]Baseline saved[/green]")

@app.command()
def compare():
    Path("reports").mkdir(exist_ok=True)
    compare_to_baseline(Path("results"), Path("baseline.json"), Path("reports"))
    print("[green]Report generated → reports/report.html[/green]")

if __name__ == "__main__":
    app()
