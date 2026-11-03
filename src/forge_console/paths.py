from __future__ import annotations

import os
from pathlib import Path


def detect_root() -> Path:
    env = os.environ.get("FORGE_APP_ROOT")
    if env:
        return Path(env).resolve()
    cwd = Path.cwd().resolve()
    for path in (cwd, *cwd.parents):
        if (path / "modules").is_dir() and (path / "pyproject.toml").is_file():
            return path
    return cwd


ROOT = detect_root()
MODULES_DIR = ROOT / "modules"
REGISTRY_PATH = MODULES_DIR / "_registry.json"
STUBS_DIR = Path(__file__).resolve().parent / "stubs"
DATABASE_DIR = ROOT / "database"
MAINTENANCE_FLAG = ROOT / "storage" / "framework" / "maintenance"
