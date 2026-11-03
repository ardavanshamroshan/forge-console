from __future__ import annotations

import asyncio
import importlib
import re
import sys
from pathlib import Path

from forge_console.naming import snake
from forge_console.paths import DATABASE_DIR, ROOT


def _seeder_key(value: str) -> str:
    """Normalize DemoUsers / demo_users / demo_users_seeder → demo_users."""
    value = value.strip().replace("-", "_").replace(" ", "_")
    value = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", value)
    value = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", value)
    key = snake(value)
    if key.endswith("_seeder"):
        key = key[: -len("_seeder")]
    return key


def _seeder_modules(*, module: str | None = None, name: str | None = None) -> list[str]:
    """Return import paths for *_seeder.py modules to run."""
    roots: list[tuple[str, Path]] = []
    if module:
        roots.append(
            (
                f"modules.{module}.database.seeders",
                ROOT / "modules" / module / "database" / "seeders",
            )
        )
    else:
        roots.append(("database.seeders", DATABASE_DIR / "seeders"))
        modules_dir = ROOT / "modules"
        if modules_dir.exists():
            for path in sorted(modules_dir.iterdir()):
                if path.is_dir() and not path.name.startswith(("_", ".")):
                    seeders = path / "database" / "seeders"
                    if seeders.is_dir():
                        roots.append((f"modules.{path.name}.database.seeders", seeders))

    wanted = _seeder_key(name) if name else None
    found: list[str] = []
    for package, directory in roots:
        if not directory.is_dir():
            continue
        for file in sorted(directory.glob("*_seeder.py")):
            stem = file.stem
            if wanted and _seeder_key(stem) != wanted:
                continue
            found.append(f"{package}.{stem}")
    return found


async def _run_one(import_path: str) -> None:
    module = importlib.import_module(import_path)
    run = getattr(module, "run", None)
    if run is None:
        raise RuntimeError(f"{import_path} has no async run()")
    result = run()
    if asyncio.iscoroutine(result):
        await result


async def _run_all(paths: list[str]) -> None:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    from database.connection import configure

    configure()

    for path in paths:
        await _run_one(path)


def run_seeders(*, module: str | None = None, name: str | None = None) -> int:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    paths = _seeder_modules(module=module, name=name)
    if not paths:
        print("No seeders found.", file=sys.stderr)
        return 1
    for path in paths:
        print(f"Seeding {path}")
    asyncio.run(_run_all(paths))
    return 0
