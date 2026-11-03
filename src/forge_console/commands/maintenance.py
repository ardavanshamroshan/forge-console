"""Maintenance mode — toggle storage/framework/maintenance."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from forge_console.paths import detect_root

rich = Console()


def _flag(root: Path | None = None) -> Path:
    base = root if root is not None else detect_root()
    return base / "storage" / "framework" / "maintenance"


def register(cli: typer.Typer) -> None:
    @cli.command("down")
    def down_cmd() -> None:
        """Enable maintenance mode (HTTP 503 on next request)."""
        root = detect_root()
        flag = _flag(root)
        flag.parent.mkdir(parents=True, exist_ok=True)
        flag.touch()
        rich.print(f"[green]Maintenance on[/green]  ({flag.relative_to(root)})")
        rich.print("[dim]Next HTTP request returns 503 until `console up`.[/dim]")

    @cli.command("up")
    def up_cmd() -> None:
        """Disable maintenance mode (normal responses on next request)."""
        root = detect_root()
        flag = _flag(root)
        if flag.exists():
            flag.unlink()
            rich.print(f"[green]Maintenance off[/green]  (removed {flag.relative_to(root)})")
        else:
            rich.print("[yellow]Already up[/yellow]  (no maintenance flag)")
        rich.print("[dim]Next HTTP request uses the normal app again.[/dim]")
