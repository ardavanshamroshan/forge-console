from __future__ import annotations

import typer
from rich.console import Console

from forge_console import alembic_runner
from forge_console.generators import artifact
from forge_console.naming import module_name
from forge_console.prompts import ask

rich = Console()


def _module_and_name(
    module: str | None,
    name: str | None,
    *,
    name_prompt: str,
) -> tuple[str, str]:
    module = module_name(ask("Module name", module))
    name = ask(name_prompt, name)
    return module, name


def register(cli: typer.Typer) -> None:
    @cli.command("make:controller")
    def make_controller_cmd(
        module: str | None = typer.Argument(None),
        name: str | None = typer.Argument(None),
    ) -> None:
        module, name = _module_and_name(module, name, name_prompt="Controller name")
        rich.print(f"[green]Created[/green] {artifact.make_controller(module, name)}")

    @cli.command("make:model")
    def make_model_cmd(
        module: str | None = typer.Argument(None),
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
    def make_seeder_cmd(name: str | None = typer.Argument(None)) -> None:
        name = ask("Seeder name", name)
        rich.print(f"[green]Created[/green] {artifact.make_seeder(name)}")

    @cli.command("make:migration")
    def make_migration_cmd(
        message: str | None = typer.Argument(None),
        empty: bool = typer.Option(False, "--empty", help="Create empty revision"),
    ) -> None:
        message = ask("Migration message", message)
        args = ["revision", "-m", message]
        if not empty:
            args.append("--autogenerate")
        raise typer.Exit(code=alembic_runner.run_alembic(*args))
