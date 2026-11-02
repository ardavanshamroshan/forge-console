from __future__ import annotations

import typer
from rich.console import Console

from forge_console import alembic_runner
from forge_console.prompts import ask, confirm

rich = Console()


def register(cli: typer.Typer) -> None:
    @cli.command("migrate")
    def migrate_cmd() -> None:
        """Run pending migrations."""
        raise typer.Exit(code=alembic_runner.run_alembic("upgrade", "head"))

    @cli.command("migrate:fresh")
    def migrate_fresh_cmd() -> None:
        """Reset database and re-run all migrations."""
        if not confirm("This will wipe migration state (downgrade base). Continue?", default=False):
            rich.print("Cancelled.")
            raise typer.Exit(code=0)
        code = alembic_runner.run_alembic("downgrade", "base")
        if code != 0:
            raise typer.Exit(code=code)
        raise typer.Exit(code=alembic_runner.run_alembic("upgrade", "head"))

    @cli.command("migrate:rollback")
    def migrate_rollback_cmd(steps: str | None = typer.Argument(None)) -> None:
        """Rollback migrations."""
        steps = ask("Steps to rollback", steps, default="1")
        raise typer.Exit(code=alembic_runner.run_alembic("downgrade", f"-{steps}"))

    @cli.command("migrate:status")
    def migrate_status_cmd() -> None:
        """Show current migration revision."""
        code = alembic_runner.run_alembic("current")
        if code != 0:
            raise typer.Exit(code=code)
        raise typer.Exit(code=alembic_runner.run_alembic("history", "--verbose"))
