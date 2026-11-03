from __future__ import annotations

from pathlib import Path

from alembic.config import CommandLine, Config

from forge_console.migration_paths import version_locations_option
from forge_console.paths import ROOT


def run_alembic(*args: str, version_path: Path | str | None = None) -> int:
    """Run an Alembic CLI command with shared + module ``version_locations``.

    ``revision --version-path`` validates against config *before* ``env.py`` runs,
    so locations must be injected here (not only via ``apply_version_locations``).
    """
    argv = list(args)
    if version_path is not None:
        argv.extend(["--version-path", str(version_path)])

    cli = CommandLine(prog="alembic")
    options = cli.parser.parse_args(argv)
    if not hasattr(options, "cmd") or options.cmd is None:
        cli.parser.error("too few arguments")

    config_path = ROOT / "alembic.ini"
    cfg = Config(str(config_path))
    cfg.set_main_option("version_locations", version_locations_option())

    try:
        cli.run_cmd(cfg, options)
    except SystemExit as exc:
        code = exc.code
        if code is None:
            return 0
        return code if isinstance(code, int) else 1
    return 0
