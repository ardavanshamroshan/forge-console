from __future__ import annotations

import typer
from rich.console import Console

from forge_console import alembic_runner
from forge_console.generators import artifact
from forge_console.migration_paths import ensure_versions_dir
from forge_console.naming import module_name
from forge_console.paths import detect_root
from forge_console.prompts import ask, ask_module, is_known_module

rich = Console()


def _module_and_name(
    arg1: str | None,
    arg2: str | None,
    *,
    name_prompt: str,
) -> tuple[str | None, str]:
    """Auto-detect module vs artifact name.

    - make:X users User  → module=users, name=User
    - make:X User        → module=None (root), name=User  (if User is not a module)
    - make:X users       → module=users, prompt name
    - make:X             → prompt module (Enter=root), then name
    """
    if arg1 and arg2:
        if not is_known_module(arg1):
            typer.secho(
                f"Unknown module: {arg1}. "
                f"Use `console make:… {arg2}` for shared root, "
                f"or `console make:… <module> {arg2}`.",
                fg=typer.colors.RED,
                err=True,
            )
            raise typer.Exit(code=1)
        return module_name(arg1), arg2.strip()

    if arg1 and not arg2:
        if is_known_module(arg1):
            return module_name(arg1), ask(name_prompt, None)
        return None, arg1.strip()

    selected = ask_module(None, allow_root=True)
    return selected, ask(name_prompt, None)


def register(cli: typer.Typer) -> None:
    @cli.command("make:controller")
    def make_controller_cmd(
        module: str | None = typer.Argument(
            None, help="Module name, or artifact name for shared root"
        ),
        name: str | None = typer.Argument(None),
    ) -> None:
        module, name = _module_and_name(module, name, name_prompt="Controller name")
        rich.print(f"[green]Created[/green] {artifact.make_controller(module, name)}")

    @cli.command("make:model")
    def make_model_cmd(
        module: str | None = typer.Argument(
            None, help="Module name, or model name for app/models"
        ),
        name: str | None = typer.Argument(None),
    ) -> None:
        module, name = _module_and_name(module, name, name_prompt="Model name")
        rich.print(f"[green]Created[/green] {artifact.make_model(module, name)}")

    @cli.command("make:repository")
    def make_repository_cmd(
        module: str | None = typer.Argument(None),
        name: str | None = typer.Argument(None),
    ) -> None:
        module, name = _module_and_name(module, name, name_prompt="Repository name")
        rich.print(f"[green]Created[/green] {artifact.make_repository(module, name)}")

    @cli.command("make:service")
    def make_service_cmd(
        module: str | None = typer.Argument(None),
        name: str | None = typer.Argument(None),
    ) -> None:
        module, name = _module_and_name(module, name, name_prompt="Service name")
        rich.print(f"[green]Created[/green] {artifact.make_service(module, name)}")

    @cli.command("make:schema")
    def make_schema_cmd(
        module: str | None = typer.Argument(None),
        name: str | None = typer.Argument(None),
    ) -> None:
        module, name = _module_and_name(module, name, name_prompt="Schema name")
        rich.print(f"[green]Created[/green] {artifact.make_schema(module, name)}")

    @cli.command("make:policy")
    def make_policy_cmd(
        module: str | None = typer.Argument(None),
        name: str | None = typer.Argument(None),
    ) -> None:
        module, name = _module_and_name(module, name, name_prompt="Policy name")
        rich.print(f"[green]Created[/green] {artifact.make_policy(module, name)}")

    @cli.command("make:event")
    def make_event_cmd(
        module: str | None = typer.Argument(None),
        name: str | None = typer.Argument(None),
    ) -> None:
        module, name = _module_and_name(module, name, name_prompt="Event name")
        rich.print(f"[green]Created[/green] {artifact.make_event(module, name)}")

    @cli.command("make:enum")
    def make_enum_cmd(
        module: str | None = typer.Argument(None),
        name: str | None = typer.Argument(None),
    ) -> None:
        module, name = _module_and_name(module, name, name_prompt="Enum name")
        rich.print(f"[green]Created[/green] {artifact.make_enum(module, name)}")

    @cli.command("make:exception")
    def make_exception_cmd(name: str | None = typer.Argument(None)) -> None:
        name = ask("Exception name", name)
        rich.print(f"[green]Created[/green] {artifact.make_exception(name)}")

    @cli.command("make:helper")
    def make_helper_cmd(name: str | None = typer.Argument(None)) -> None:
        name = ask("Helper name", name)
        rich.print(f"[green]Created[/green] {artifact.make_helper(name)}")

    @cli.command("make:middleware")
    def make_middleware_cmd(name: str | None = typer.Argument(None)) -> None:
        name = ask("Middleware name", name)
        rich.print(f"[green]Created[/green] {artifact.make_middleware(name)}")

    @cli.command("make:provider")
    def make_provider_cmd(name: str | None = typer.Argument(None)) -> None:
        name = ask("Provider name", name)
        rich.print(f"[green]Created[/green] {artifact.make_provider(name)}")

    @cli.command("make:job")
    def make_job_cmd(
        module: str | None = typer.Argument(None),
        name: str | None = typer.Argument(None),
    ) -> None:
        module, name = _module_and_name(module, name, name_prompt="Job name")
        rich.print(f"[green]Created[/green] {artifact.make_job(module, name)}")

    @cli.command("make:listener")
    def make_listener_cmd(
        module: str | None = typer.Argument(None),
        name: str | None = typer.Argument(None),
    ) -> None:
        module, name = _module_and_name(module, name, name_prompt="Listener name")
        rich.print(f"[green]Created[/green] {artifact.make_listener(module, name)}")

    @cli.command("make:factory")
    def make_factory_cmd(
        module: str | None = typer.Argument(None),
        name: str | None = typer.Argument(None),
    ) -> None:
        module, name = _module_and_name(module, name, name_prompt="Factory name")
        rich.print(f"[green]Created[/green] {artifact.make_factory(module, name)}")

    @cli.command("make:seeder")
    def make_seeder_cmd(
        module: str | None = typer.Argument(
            None, help="Module name, or seeder name for database/seeders"
        ),
        name: str | None = typer.Argument(None),
    ) -> None:
        """Create seeder; auto-detects module vs shared root from args."""
        selected, seeder_name = _module_and_name(module, name, name_prompt="Seeder name")
        rich.print(
            f"[green]Created[/green] {artifact.make_seeder(seeder_name, module=selected)}"
        )

    @cli.command("make:migration")
    def make_migration_cmd(
        module: str | None = typer.Argument(
            None,
            help="Module name, or migration message for shared database/migrations",
        ),
        message: str | None = typer.Argument(None),
        empty: bool = typer.Option(False, "--empty", help="Create empty revision"),
    ) -> None:
        """Create Alembic revision; module → modules/<m>/database/migrations/versions."""
        selected, msg = _module_and_name(module, message, name_prompt="Migration message")
        version_path = ensure_versions_dir(selected)
        try:
            rel = version_path.relative_to(detect_root())
        except ValueError:
            rel = version_path
        rich.print(f"[dim]version path:[/dim] {rel}")
        args = ["revision", "-m", msg]
        if not empty:
            args.append("--autogenerate")
        raise typer.Exit(
            code=alembic_runner.run_alembic(*args, version_path=version_path)
        )
