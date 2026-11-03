from __future__ import annotations

from pathlib import Path

import typer

from forge_console import stubs_engine
from forge_console.module_registry import module_path, register_module
from forge_console.naming import module_name, pascal, singular


def create_module(raw_name: str) -> Path:
    name = module_name(raw_name)
    class_name = pascal(name)
    root = module_path(name)
    if root.exists():
        typer.secho(f"Module already exists: {name}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    resource = singular(name)
    ctx = {
        "module": name,
        "class_name": class_name,
        "resource": resource,
    }

    # Only real files — no empty __init__.py package markers (PEP 420).
    files = {
        root / "config" / "settings.py": stubs_engine.render(
            "module/config_settings.py.stub", **ctx
        ),
        root / "routes" / "api.py": stubs_engine.render("module/routes_api.py.stub", **ctx),
        root
        / "app"
        / "http"
        / "controllers"
        / f"{resource}_controller.py": stubs_engine.render("module/controller.py.stub", **ctx),
        root / "database" / "migrations" / "versions" / ".gitkeep": "",
    }
    for path, content in files.items():
        stubs_engine.write(path, content)

    register_module(name, enabled=True)
    return root
