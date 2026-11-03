from __future__ import annotations

import typer

from forge_console.commands import help_cmd, maintenance, make, migrate, modules, routes, seed


def create_cli(
    *,
    name: str = "console",
    help_text: str = "Project console.",
    asgi_app: str = "public.index:app",
    mount_hint: str = "via RouteServiceProvider / routes",
) -> typer.Typer:
    """Build the shared Typer console for a forge app."""

    cli = typer.Typer(
        name=name,
        help=help_text,
        add_completion=False,
        no_args_is_help=True,
    )

    @cli.callback()
    def _root() -> None:
        """Console root."""

    @cli.command("help")
    def help_command(
        topic: str | None = typer.Argument(None, help="Command or group name"),
    ) -> None:
        """Show help for all commands or a topic."""
        if topic is None:
            help_cmd.print_all(title=help_text.rstrip("."))
        elif topic in {"module", "make", "migrate", "route", "seed", "general"}:
            help_cmd.print_group(topic)
        else:
            help_cmd.print_command(topic)

    modules.register(cli, mount_hint=mount_hint)
    make.register(cli)
    migrate.register(cli)
    seed.register(cli)
    routes.register(cli, asgi_app=asgi_app)
    maintenance.register(cli)
    return cli


cli = create_cli()


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
