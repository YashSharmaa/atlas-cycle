"""Command-line interface for Atlas Cycle."""

from pathlib import Path
from typing import Optional

import typer
from rich import print as rprint
from rich.console import Console
from rich.table import Table

from atlas_cycle import DiscoveryEngine
from atlas_cycle.core.config import Config

app = typer.Typer(
    name="atlas-cycle",
    help="Unified autonomous engine for end-to-end scientific discovery",
    add_completion=False,
)
console = Console()


@app.command()
def run(
    objective: str = typer.Option(..., "--objective", "-o", help="Research objective"),
    domain: str = typer.Option("general", "--domain", "-d", help="Scientific domain"),
    metric: str = typer.Option("score", "--metric", "-m", help="Evaluation metric name"),
    minimize: bool = typer.Option(False, "--minimize", help="Minimize metric (default: maximize)"),
    max_iterations: int = typer.Option(10, "--max-iterations", "-n", help="Maximum iterations"),
    config_file: Optional[Path] = typer.Option(None, "--config", "-c", help="Config file path"),
    output: Optional[Path] = typer.Option(None, "--output", help="Output file for report"),
) -> None:
    """Run a discovery task."""
    console.print("\n[bold cyan]Atlas Cycle[/bold cyan] - Scientific Discovery Engine\n")

    # Load config
    if config_file:
        config = Config.from_yaml(config_file)
    else:
        config = Config()

    # Initialize engine
    with console.status("[bold green]Initializing engine..."):
        try:
            engine = DiscoveryEngine(config=config)
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] Failed to initialize engine: {e}")
            raise typer.Exit(1)

    console.print(f"[green]✓[/green] Engine initialized\n")

    # Run discovery
    console.print(f"[bold]Objective:[/bold] {objective}")
    console.print(f"[bold]Domain:[/bold] {domain}")
    console.print(f"[bold]Max iterations:[/bold] {max_iterations}\n")

    with console.status("[bold green]Running discovery..."):
        try:
            result = engine.discover(
                objective=objective,
                domain=domain,
                evaluation_criteria={
                    "metric": metric,
                    "minimize": minimize,
                },
                max_iterations=max_iterations,
            )
        except Exception as e:
            console.print(f"\n[bold red]Error:[/bold red] Discovery failed: {e}")
            raise typer.Exit(1)

    # Display results
    console.print("\n[bold green]Discovery Complete![/bold green]\n")

    # Results table
    table = Table(title="Results Summary")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Total Iterations", str(result.iterations))
    table.add_row("Total Time", f"{result.total_time:.2f}s")

    if result.improvement is not None:
        improvement_pct = result.improvement * 100
        table.add_row("Improvement", f"{improvement_pct:+.2f}%")

    if result.final_metrics:
        for key, value in result.final_metrics.items():
            table.add_row(key.capitalize(), f"{value:.4f}")

    console.print(table)

    # Display report
    console.print("\n[bold]Discovery Report:[/bold]\n")
    console.print(result.discovery_report)

    # Save to file if requested
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        with open(output, "w") as f:
            f.write(result.discovery_report)
        console.print(f"\n[green]✓[/green] Report saved to {output}")


@app.command()
def demo(
    example: str = typer.Argument("optimization", help="Example to run (optimization)"),
) -> None:
    """Run an interactive demo."""
    console.print("\n[bold cyan]Atlas Cycle Demo[/bold cyan]\n")

    if example == "optimization":
        console.print("[bold]Example: Mathematical Optimization[/bold]\n")
        console.print("Objective: Minimize the function f(x) = x^2 + 2x + 1\n")

        engine = DiscoveryEngine()

        result = engine.discover(
            objective="Find the value of x that minimizes f(x) = x^2 + 2x + 1",
            domain="mathematical optimization",
            evaluation_criteria={
                "metric": "function_value",
                "minimize": True,
            },
            max_iterations=5,
        )

        console.print("\n[green]✓[/green] Demo complete!")
        console.print(f"\nIterations: {result.iterations}")
        console.print(f"Improvement: {result.improvement * 100:+.2f}%" if result.improvement else "N/A")

    else:
        console.print(f"[red]Unknown example:[/red] {example}")
        console.print("Available examples: optimization")


@app.command()
def memory(
    action: str = typer.Argument(..., help="Action: export, import, clear, stats"),
    input_file: Optional[Path] = typer.Option(None, "--input", "-i", help="Input file"),
    output_file: Optional[Path] = typer.Option(None, "--output", "-o", help="Output file"),
) -> None:
    """Manage memory system."""
    console.print("\n[bold cyan]Memory Management[/bold cyan]\n")

    engine = DiscoveryEngine()

    if action == "stats":
        stats = engine.memory.get_stats()

        table = Table(title="Memory Statistics")
        table.add_column("Memory Type", style="cyan")
        table.add_column("Size", style="green")

        table.add_row("Strategy-Procedural (SPM)", str(stats["spm_size"]))
        table.add_row("Task-Episodic (TEM)", str(stats["tem_size"]))
        table.add_row("Semantic-Knowledge (SKM)", str(stats["skm_size"]))
        table.add_row("Total", str(stats["total_memories"]))

        console.print(table)

    elif action == "clear":
        if typer.confirm("Are you sure you want to clear all memories?"):
            engine.memory.clear_all()
            console.print("[green]✓[/green] All memories cleared")
        else:
            console.print("Cancelled")

    else:
        console.print(f"[red]Unknown action:[/red] {action}")
        console.print("Available actions: stats, clear")


@app.command()
def config(
    action: str = typer.Argument("show", help="Action: show, validate"),
    config_file: Optional[Path] = typer.Option(None, "--file", "-f", help="Config file"),
) -> None:
    """Manage configuration."""
    console.print("\n[bold cyan]Configuration[/bold cyan]\n")

    if action == "show":
        if config_file:
            cfg = Config.from_yaml(config_file)
        else:
            cfg = Config()

        console.print("[bold]Current Configuration:[/bold]\n")
        import json

        console.print(json.dumps(cfg.to_dict(), indent=2))

    elif action == "validate":
        if not config_file:
            console.print("[red]Error:[/red] --file required for validation")
            raise typer.Exit(1)

        try:
            cfg = Config.from_yaml(config_file)
            console.print(f"[green]✓[/green] Configuration is valid: {config_file}")
        except Exception as e:
            console.print(f"[red]✗[/red] Configuration is invalid: {e}")
            raise typer.Exit(1)

    else:
        console.print(f"[red]Unknown action:[/red] {action}")


@app.command()
def version() -> None:
    """Show version information."""
    from atlas_cycle import __version__

    console.print(f"\n[bold cyan]Atlas Cycle[/bold cyan] version [green]{__version__}[/green]\n")


if __name__ == "__main__":
    app()
