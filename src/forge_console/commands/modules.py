from __future__ import annotations

import shutil

import typer
from rich.console import Console
from rich.table import Table

from forge_console.generators.module import create_module
from forge_console.module_registry import (
    get_module,
    list_modules,
    module_path,
    set_enabled,
    unregister_module,
)
from forge_console.naming import module_name
from forge_console.prompts import ask, confirm

rich = Console()


def register(cli: typer.Typer, *, mount_hint: str = "via RouteServiceProvider / routes") -> None:
    @cli.command("module:list")
    def module_list() -> None:
        """List modules and enabled status."""
        table = Table(title="Modules")
        table.add_column("Name", style="cyan")
        table.add_column("Enabled")
        table.add_column("Path")
        for name, meta in list_modules().items():
            enabled = "yes" if meta.get("enabled", True) else "no"
            table.add_row(name, enabled, str(module_path(name)))
        rich.print(table)

    @cli.command("module:show")
    def module_show(name: str | None = typer.Argument(None)) -> None:
        """Show details for one module."""
        name = module_name(ask("Module name", name))
        meta = get_module(name)
        if meta is None:
            rich.print(f"[red]Module not found:[/red] {name}")
            raise typer.Exit(code=1)
        path = module_path(name)
        rich.print(f"[bold]{name}[/bold]")
        rich.print(f"enabled: {meta.get('enabled', True)}")
        rich.print(f"path: {path}")
        config = path / "config" / "settings.py"
        rich.print(f"config: {'yes' if config.exists() else 'no'} ({config})")
        folders = sorted(
            p.name for p in path.iterdir() if p.is_dir() and p.name != "__pycache__"
        )
        rich.print(f"folders: {', '.join(folders)}")

    @cli.command("module:make")
    def module_make(name: str | None = typer.Argument(None)) -> None:
        """Create a new module with stubs and config."""
        name = ask("Module name", name)
        path = create_module(name)
        rich.print(f"[green]Created module[/green] {path.name} at {path}")
        rich.print(f"Mount happens automatically when enabled ({mount_hint}).")

    @cli.command("module:enable")
    def module_enable(name: str | None = typer.Argument(None)) -> None:
        """Enable a module."""
        name = module_name(ask("Module name", name))
        try:
            set_enabled(name, True)
        except KeyError:
            rich.print(f"[red]Module not found:[/red] {name}")
            raise typer.Exit(code=1) from None
        rich.print(f"[green]Enabled[/green] {name}")

    @cli.command("module:deactivate")
    def module_deactivate(name: str | None = typer.Argument(None)) -> None:
        """Disable a module."""
        name = module_name(ask("Module name", name))
        try:
            set_enabled(name, False)
        except KeyError:
            rich.print(f"[red]Module not found:[/red] {name}")
            raise typer.Exit(code=1) from None
        rich.print(f"[yellow]Deactivated[/yellow] {name}")

    @cli.command("module:delete")
    def module_delete(name: str | None = typer.Argument(None)) -> None:
        """Delete a module from disk and registry."""
        name = module_name(ask("Module name", name))
        path = module_path(name)
        if not path.exists():
            rich.print(f"[red]Module not found:[/red] {name}")
            raise typer.Exit(code=1)
        if not confirm(f"Delete module '{name}' permanently?", default=False):
            rich.print("Cancelled.")
            raise typer.Exit(code=0)
        shutil.rmtree(path)
        unregister_module(name)
        rich.print(f"[green]Deleted[/green] {name}")

    @cli.command("module:status")
    def module_status(name: str | None = typer.Argument(None)) -> None:
        """Show enabled/disabled status for modules."""
        if name:
            name = module_name(name)
            meta = get_module(name)
            if meta is None:
                rich.print(f"[red]Module not found:[/red] {name}")
                raise typer.Exit(code=1)
            state = "enabled" if meta.get("enabled", True) else "disabled"
            rich.print(f"{name}: {state}")
            return
        module_list()
