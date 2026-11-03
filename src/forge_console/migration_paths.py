from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from forge_console.paths import detect_root


def shared_versions_dir(root: Path | None = None) -> Path:
    base = root or detect_root()
    return base / "database" / "migrations" / "versions"


def module_versions_dir(module: str, root: Path | None = None) -> Path:
    base = root or detect_root()
    return base / "modules" / module / "database" / "migrations" / "versions"


def ensure_versions_dir(module: str | None = None, root: Path | None = None) -> Path:
    """Create shared or module versions directory; return absolute path."""
    path = module_versions_dir(module, root) if module else shared_versions_dir(root)
    path.mkdir(parents=True, exist_ok=True)
    return path.resolve()


def version_location_paths(root: Path | None = None) -> list[Path]:
    """Shared versions + each ``modules/<name>/database/migrations/versions``."""
    base = root or detect_root()
    shared = shared_versions_dir(base)
    locations: list[Path] = [shared.resolve()]

    modules_dir = base / "modules"
    if not modules_dir.is_dir():
        return locations

    for child in sorted(modules_dir.iterdir()):
        if not child.is_dir() or child.name.startswith(("_", ".")):
            continue
        versions = child / "database" / "migrations" / "versions"
        if versions.is_dir():
            locations.append(versions.resolve())
    return locations


def version_locations_option(root: Path | None = None) -> str:
    """``os.pathsep``-joined paths for Alembic ``version_locations``."""
    return os.pathsep.join(str(path) for path in version_location_paths(root))


def apply_version_locations(config: Any, root: Path | None = None) -> None:
    """Set Alembic config ``version_locations`` (call from app ``env.py``)."""
    config.set_main_option("version_locations", version_locations_option(root))
