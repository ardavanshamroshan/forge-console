from __future__ import annotations

from pathlib import Path

from forge_runtime import module_registry as core

from forge_console.paths import MODULES_DIR, REGISTRY_PATH


def load_registry() -> dict:
    return core.load_registry(REGISTRY_PATH, MODULES_DIR)


def save_registry(data: dict) -> None:
    core.save_registry(REGISTRY_PATH, MODULES_DIR, data)


def list_modules() -> dict[str, dict]:
    return core.list_modules(REGISTRY_PATH, MODULES_DIR)


def get_module(name: str) -> dict | None:
    return list_modules().get(name)


def register_module(name: str, *, enabled: bool = True) -> None:
    data = load_registry()
    data.setdefault("modules", {})[name] = {"enabled": enabled}
    save_registry(data)


def set_enabled(name: str, enabled: bool) -> None:
    core.set_enabled(REGISTRY_PATH, MODULES_DIR, name, enabled)


def unregister_module(name: str) -> None:
    data = load_registry()
    data.setdefault("modules", {}).pop(name, None)
    save_registry(data)


def module_path(name: str) -> Path:
    return MODULES_DIR / name


def is_enabled(name: str) -> bool:
    return core.is_enabled(REGISTRY_PATH, MODULES_DIR, name)
