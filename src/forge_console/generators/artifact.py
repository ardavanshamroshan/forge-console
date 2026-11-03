from __future__ import annotations

from pathlib import Path

import typer

from forge_console import stubs_engine
from forge_console.module_registry import module_path
from forge_console.naming import pascal, singular, snake
from forge_console.paths import DATABASE_DIR, ROOT

# Relative package dirs under module root or project root.
_FOLDER_REL: dict[str, str] = {
    "controllers": "app/http/controllers",
    "middlewares": "app/http/middlewares",
    "schemas": "app/http/schemas",
    "dependencies": "app/http/dependencies",
    "models": "app/models",
    "repositories": "app/repositories",
    "services": "app/services",
    "policies": "app/policies",
    "events": "app/events",
    "listeners": "app/listeners",
    "jobs": "app/jobs",
    "enums": "app/enums",
    "providers": "app/providers",
}


def _rel_to_package(rel: str) -> str:
    return rel.replace("/", ".")


def _ensure_module(module: str) -> Path:
    path = module_path(module)
    if not path.exists():
        typer.secho(f"Module not found: {module}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
    return path


def _package_root(module: str | None, folder: str) -> tuple[Path, str]:
    """Return (directory, python package) for module or shared root."""
    if module:
        root = _ensure_module(module)
        if folder == "seeders":
            return (
                root / "database" / "seeders",
                f"modules.{module}.database.seeders",
            )
        if folder == "factories":
            return (
                root / "database" / "factories",
                f"modules.{module}.database.factories",
            )

        rel = _FOLDER_REL.get(folder, f"app/{folder}")
        directory = root / Path(rel)
        package = f"modules.{module}.{_rel_to_package(rel)}"
        return directory, package

    if folder == "seeders":
        return DATABASE_DIR / "seeders", "database.seeders"
    if folder == "factories":
        return DATABASE_DIR / "factories", "database.factories"

    rel = _FOLDER_REL.get(folder, f"app/{folder}")
    directory = ROOT / Path(rel)
    return directory, _rel_to_package(rel)


def _ensure_package_dir(directory: Path, *, stop_at: Path | None = None) -> None:
    """Create directory tree only — no ``__init__.py`` (PEP 420 namespace packages)."""
    _ = stop_at  # call-site compat; dirs only, no package markers
    directory.mkdir(parents=True, exist_ok=True)


def _module_stop(module: str | None) -> Path:
    return _ensure_module(module) if module else ROOT


def make_controller(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "controllers")
    _ensure_package_dir(directory, stop_at=_module_stop(module))
    snake_name = singular(name)
    path = directory / f"{snake_name}_controller.py"
    tag = module or "app"
    content = stubs_engine.render("controller.py.stub", tag=tag, snake=snake_name)
    if not stubs_engine.write(path, content):
        typer.secho(f"Already exists: {path}", fg=typer.colors.YELLOW)
        return path
    return path


def make_model(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "models")
    _ensure_package_dir(directory, stop_at=_module_stop(module))
    snake_name = singular(name)
    class_name = pascal(singular(name))
    if module:
        table = (
            f"{module}_{snake_name}s"
            if not snake_name.endswith("s")
            else f"{module}_{snake_name}"
        )
    else:
        table = snake_name if snake_name.endswith("s") else f"{snake_name}s"
    path = directory / f"{snake_name}.py"
    content = stubs_engine.render(
        "model.py.stub",
        class_name=class_name,
        table=table,
    )
    if not stubs_engine.write(path, content):
        typer.secho(f"Already exists: {path}", fg=typer.colors.YELLOW)
        return path
    return path


def make_repository(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "repositories")
    _, models_package = _package_root(module, "models")
    _ensure_package_dir(directory, stop_at=_module_stop(module))
    snake_name = singular(name)
    class_name = pascal(singular(name))
    path = directory / f"{snake_name}_repository.py"
    content = stubs_engine.render(
        "repository.py.stub",
        models_package=models_package,
        class_name=class_name,
        snake=snake_name,
    )
    if not stubs_engine.write(path, content):
        typer.secho(f"Already exists: {path}", fg=typer.colors.YELLOW)
        return path
    return path


def make_service(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "services")
    _, repos_package = _package_root(module, "repositories")
    _ensure_package_dir(directory, stop_at=_module_stop(module))
    snake_name = singular(name)
    class_name = pascal(singular(name))
    path = directory / f"{snake_name}_service.py"
    content = stubs_engine.render(
        "service.py.stub",
        repos_package=repos_package,
        class_name=class_name,
        snake=snake_name,
    )
    if not stubs_engine.write(path, content):
        typer.secho(f"Already exists: {path}", fg=typer.colors.YELLOW)
        return path
    return path


def make_schema(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "schemas")
    _ensure_package_dir(directory, stop_at=_module_stop(module))
    snake_name = singular(name)
    class_name = pascal(singular(name))
    path = directory / f"{snake_name}_schema.py"
    content = stubs_engine.render("schema.py.stub", class_name=class_name)
    if not stubs_engine.write(path, content):
        typer.secho(f"Already exists: {path}", fg=typer.colors.YELLOW)
        return path
    return path


def make_policy(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "policies")
    _ensure_package_dir(directory, stop_at=_module_stop(module))
    snake_name = snake(name)
    path = directory / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("policy.py.stub", class_name=pascal(name)))
    return path


def make_event(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "events")
    _ensure_package_dir(directory, stop_at=_module_stop(module))
    base = singular(name)
    if base.endswith("_event"):
        base = base[: -len("_event")]
    snake_name = f"{base}_event"
    class_name = pascal(base)
    if not class_name.endswith("Event"):
        class_name += "Event"
    path = directory / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("event.py.stub", class_name=class_name))
    return path


def make_enum(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "enums")
    _ensure_package_dir(directory, stop_at=_module_stop(module))
    snake_name = snake(name)
    path = directory / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("enum.py.stub", class_name=pascal(name)))
    return path


def make_exception(name: str) -> Path:
    snake_name = snake(name)
    class_name = pascal(name)
    if not class_name.endswith("Error"):
        class_name += "Error"
    path = ROOT / "app" / "exceptions" / f"{snake_name}.py"
    _ensure_package_dir(path.parent, stop_at=ROOT)
    stubs_engine.write(path, stubs_engine.render("exception.py.stub", class_name=class_name))
    return path


def make_helper(name: str) -> Path:
    snake_name = snake(name)
    path = ROOT / "app" / "helpers" / f"{snake_name}.py"
    _ensure_package_dir(path.parent, stop_at=ROOT)
    stubs_engine.write(path, stubs_engine.render("helper.py.stub", snake=snake_name))
    return path


def make_middleware(name: str) -> Path:
    snake_name = snake(name)
    directory, _package = _package_root(None, "middlewares")
    _ensure_package_dir(directory, stop_at=ROOT)
    path = directory / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("middleware.py.stub", snake=snake_name))
    return path


def make_provider(name: str) -> Path:
    base = snake(name)
    if base.endswith("_service_provider"):
        base = base[: -len("_service_provider")]
    elif base.endswith("_provider"):
        base = base[: -len("_provider")]
    snake_name = f"{base}_service_provider"
    class_name = pascal(base)
    if not class_name.endswith("ServiceProvider"):
        class_name += "ServiceProvider"
    directory, _package = _package_root(None, "providers")
    _ensure_package_dir(directory, stop_at=ROOT)
    path = directory / f"{snake_name}.py"
    stubs_engine.write(
        path,
        stubs_engine.render("provider.py.stub", class_name=class_name, snake=base),
    )
    return path


def make_job(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "jobs")
    _ensure_package_dir(directory, stop_at=_module_stop(module))
    snake_name = snake(name)
    path = directory / f"{snake_name}.py"
    stubs_engine.write(
        path,
        stubs_engine.render("job.py.stub", class_name=pascal(name), snake=snake_name),
    )
    return path


def make_listener(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "listeners")
    _ensure_package_dir(directory, stop_at=_module_stop(module))
    base = singular(name)
    if base.endswith("_listener"):
        base = base[: -len("_listener")]
    snake_name = f"{base}_listener"
    class_name = pascal(base)
    if not class_name.endswith("Listener"):
        class_name += "Listener"
    path = directory / f"{snake_name}.py"
    stubs_engine.write(
        path,
        stubs_engine.render(
            "listener.py.stub",
            class_name=class_name,
            snake=base,
        ),
    )
    return path


def make_factory(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "factories")
    _ensure_package_dir(directory, stop_at=_module_stop(module) if module else ROOT)
    snake_name = snake(name)
    path = directory / f"{snake_name}.py"
    stubs_engine.write(
        path,
        stubs_engine.render("factory.py.stub", class_name=pascal(name), snake=snake_name),
    )
    return path


def make_seeder(name: str, module: str | None = None) -> Path:
    directory, _package = _package_root(module, "seeders")
    stop = _module_stop(module) if module else DATABASE_DIR
    _ensure_package_dir(directory, stop_at=stop)
    snake_name = snake(name)
    class_name = pascal(name)
    path = directory / f"{snake_name}_seeder.py"
    stubs_engine.write(
        path,
        stubs_engine.render("seeder.py.stub", class_name=class_name, snake=snake_name),
    )
    return path
