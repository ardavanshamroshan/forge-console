from __future__ import annotations

import importlib

import typer

from forge_console.commands.routes_list import collect_routes, print_routes


def _load_asgi(asgi_app: str):
    module_path, _, attr = asgi_app.partition(":")
    if not module_path or not attr:
        raise ValueError(f"Invalid asgi_app spec: {asgi_app!r} (expected module:attr)")
    module = importlib.import_module(module_path)
    return getattr(module, attr)


def register(cli: typer.Typer, *, asgi_app: str = "public.index:app") -> None:
    @cli.command("route:list")
    def route_list(
        method: str | None = typer.Option(None, "--method", "-m"),
        path: str | None = typer.Option(None, "--path", "-p"),
        name: str | None = typer.Option(None, "--name", "-n"),
    ) -> None:
        """List registered FastAPI routes."""
        fastapi_app = _load_asgi(asgi_app)
        rows = collect_routes(fastapi_app, method=method, path=path, name=name)
        print_routes(rows)
