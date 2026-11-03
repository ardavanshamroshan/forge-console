from __future__ import annotations

from pathlib import Path

import typer

from forge_console import stubs_engine
from forge_console.module_registry import module_path
from forge_console.naming import pascal, snake
from forge_console.paths import DATABASE_DIR, ROOT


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
        directory = root / folder
        package = f"modules.{module}.{folder}"
        return directory, package

    if folder == "seeders":
        return DATABASE_DIR / "seeders", "database.seeders"
    if folder == "factories":
        return DATABASE_DIR / "factories", "database.factories"

    directory = ROOT / "app" / folder
    return directory, f"app.{folder}"


def _ensure_package_dir(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    init = directory / "__init__.py"
    if not init.exists():
        stubs_engine.write(init, stubs_engine.render("empty_init.py.stub"))


def _append_export(init_file: Path, symbol: str, import_line: str) -> None:
    init_file.parent.mkdir(parents=True, exist_ok=True)
    if not init_file.exists():
        init_file.write_text(f"{import_line}\n\n__all__ = [{symbol!r}]\n", encoding="utf-8")
        return
    text = init_file.read_text(encoding="utf-8")
    if symbol in text:
        return
    if "__all__" in text:
        text = text.replace("__all__ = [", f"__all__ = [{symbol!r}, ", 1)
        if import_line not in text:
            text = import_line + "\n" + text
    else:
        text = text.rstrip() + f"\n{import_line}\n\n__all__ = [{symbol!r}]\n"
    init_file.write_text(text, encoding="utf-8")


def make_controller(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "controllers")
    _ensure_package_dir(directory)
    snake_name = snake(name)
    path = directory / f"{snake_name}_controller.py"
    tag = module or "app"
    content = stubs_engine.render("controller.py.stub", tag=tag, snake=snake_name)
    if not stubs_engine.write(path, content):
        typer.secho(f"Already exists: {path}", fg=typer.colors.YELLOW)
        return path
    return path


def make_model(module: str | None, name: str) -> Path:
    directory, package = _package_root(module, "models")
    _ensure_package_dir(directory)
    snake_name = snake(name)
    class_name = pascal(name)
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
    _append_export(
        directory / "__init__.py",
        class_name,
        f"from {package}.{snake_name} import {class_name}",
    )
    return path


def make_repository(module: str | None, name: str) -> Path:
    directory, package = _package_root(module, "repositories")
    models_package = f"modules.{module}.models" if module else "app.models"
    _ensure_package_dir(directory)
    snake_name = snake(name)
    class_name = pascal(name)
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
    _append_export(
        directory / "__init__.py",
        f"{class_name}Repository",
        f"from {package}.{snake_name}_repository import "
        f"{class_name}Repository, get_{snake_name}_repository",
    )
    return path


def make_service(module: str | None, name: str) -> Path:
    directory, package = _package_root(module, "services")
    repos_package = f"modules.{module}.repositories" if module else "app.repositories"
    _ensure_package_dir(directory)
    snake_name = snake(name)
    class_name = pascal(name)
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
    _append_export(
        directory / "__init__.py",
        f"{class_name}Service",
        f"from {package}.{snake_name}_service import "
        f"{class_name}Service, get_{snake_name}_service",
    )
    return path


def make_schema(module: str | None, name: str) -> Path:
    directory, package = _package_root(module, "schemas")
    _ensure_package_dir(directory)
    snake_name = snake(name)
    class_name = pascal(name)
    path = directory / f"{snake_name}.py"
    content = stubs_engine.render("schema.py.stub", class_name=class_name)
    if not stubs_engine.write(path, content):
        typer.secho(f"Already exists: {path}", fg=typer.colors.YELLOW)
        return path
    _append_export(
        directory / "__init__.py",
        f"{class_name}Read",
        f"from {package}.{snake_name} import {class_name}Read, {class_name}Create",
    )
    return path


def make_policy(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "policies")
    _ensure_package_dir(directory)
    snake_name = snake(name)
    path = directory / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("policy.py.stub", class_name=pascal(name)))
    return path


def make_event(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "events")
    _ensure_package_dir(directory)
    snake_name = snake(name)
    path = directory / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("event.py.stub", class_name=pascal(name)))
    return path


def make_enum(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "enums")
    _ensure_package_dir(directory)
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
    stubs_engine.write(path, stubs_engine.render("exception.py.stub", class_name=class_name))
    return path


def make_helper(name: str) -> Path:
    snake_name = snake(name)
    path = ROOT / "app" / "helpers" / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("helper.py.stub", snake=snake_name))
    return path


def make_middleware(name: str) -> Path:
    snake_name = snake(name)
    path = ROOT / "app" / "middleware" / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("middleware.py.stub", snake=snake_name))
    return path


def make_provider(name: str) -> Path:
    snake_name = snake(name)
    path = ROOT / "app" / "providers" / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("provider.py.stub", snake=snake_name))
    return path


def make_job(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "jobs")
    _ensure_package_dir(directory)
    snake_name = snake(name)
    path = directory / f"{snake_name}.py"
    stubs_engine.write(
        path,
        stubs_engine.render("job.py.stub", class_name=pascal(name), snake=snake_name),
    )
    return path


def make_listener(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "listeners")
    _ensure_package_dir(directory)
    snake_name = snake(name)
    path = directory / f"{snake_name}.py"
    stubs_engine.write(
        path,
        stubs_engine.render("listener.py.stub", class_name=pascal(name), snake=snake_name),
    )
    return path


def make_factory(module: str | None, name: str) -> Path:
    directory, _package = _package_root(module, "factories")
    _ensure_package_dir(directory)
    snake_name = snake(name)
    path = directory / f"{snake_name}.py"
    stubs_engine.write(
        path,
        stubs_engine.render("factory.py.stub", class_name=pascal(name), snake=snake_name),
    )
    return path


def make_seeder(name: str, module: str | None = None) -> Path:
    directory, _package = _package_root(module, "seeders")
    _ensure_package_dir(directory)
    snake_name = snake(name)
    class_name = pascal(name)
    path = directory / f"{snake_name}_seeder.py"
    stubs_engine.write(
        path,
        stubs_engine.render("seeder.py.stub", class_name=class_name, snake=snake_name),
    )
    return path
