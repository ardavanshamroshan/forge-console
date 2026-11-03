from __future__ import annotations

import typer
from rich.console import Console

from forge_console import seed_runner
from forge_console.prompts import ask_module

rich = Console()


def register(cli: typer.Typer) -> None:
    @cli.command("seed")
    def seed_cmd(
        module: str | None = typer.Argument(
            None,
            help="Optional module name (omit to run all shared + module seeders)",
        ),
        name: str | None = typer.Argument(
            None,
            help="Optional seeder name filter (e.g. DemoUsers)",
        ),
    ) -> None:
        """Run database seeders (shared + modules)."""
        raise typer.Exit(code=seed_runner.run_seeders(module=module, name=name))

    @cli.command("seed:module")
    def seed_module_cmd(
        module: str | None = typer.Argument(None),
        name: str | None = typer.Argument(None),
    ) -> None:
        """Run seeders for one module only."""
        selected = ask_module(module, allow_root=False)
        if selected is None:
            rich.print("[red]Module required[/red]")
            raise typer.Exit(code=1)
        raise typer.Exit(code=seed_runner.run_seeders(module=selected, name=name))
