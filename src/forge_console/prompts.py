from __future__ import annotations

import sys

import typer
from rich.console import Console

from forge_console.module_registry import list_modules, module_path
from forge_console.naming import module_name

rich = Console()


def ask(prompt: str, value: str | None = None, *, default: str | None = None) -> str:
    if value is not None and value.strip():
        return value.strip()
    if not sys.stdin.isatty() and default is None:
        typer.secho(f"Missing required value: {prompt}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
    result = typer.prompt(prompt, default=default) if default is not None else typer.prompt(prompt)
    result = result.strip()
    if not result:
        typer.secho("Value cannot be empty.", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
    return result


def confirm(prompt: str, *, default: bool = False) -> bool:
    if not sys.stdin.isatty():
        return default
    return typer.confirm(prompt, default=default)


def is_known_module(name: str) -> bool:
    try:
        key = module_name(name)
    except ValueError:
        return False
    if key in list_modules():
        return True
    return module_path(key).is_dir()


def ask_module(value: str | None = None, *, allow_root: bool = True) -> str | None:
    """Pick a module interactively, or None for shared root (app/database)."""
    if value is not None and value.strip():
        if not is_known_module(value):
            typer.secho(f"Unknown module: {value}", fg=typer.colors.RED, err=True)
            raise typer.Exit(code=1)
        return module_name(value)

    modules = sorted(list_modules().keys())
    if not sys.stdin.isatty():
        if allow_root:
            return None
        typer.secho("Missing required module name.", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    rich.print("[bold]Select module[/bold] ([dim]Enter = shared root[/dim]):")
    if not modules:
        rich.print("  [dim](no modules registered)[/dim]")
    for index, name in enumerate(modules, start=1):
        rich.print(f"  [cyan]{index}[/cyan]  {name}")

    choice = typer.prompt("Module", default="", show_default=False).strip()
    if allow_root and not choice:
        return None
    if not choice:
        typer.secho("Module required.", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
    if choice.isdigit():
        number = int(choice)
        if 1 <= number <= len(modules):
            return modules[number - 1]
        typer.secho(f"Invalid selection: {choice}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
    if not is_known_module(choice):
        typer.secho(f"Unknown module: {choice}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
    return module_name(choice)
