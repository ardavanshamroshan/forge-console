from pathlib import Path

from forge_console.migration_paths import (
    apply_version_locations,
    ensure_versions_dir,
    module_versions_dir,
    shared_versions_dir,
    version_location_paths,
    version_locations_option,
)


def test_ensure_shared_and_module_versions(tmp_path: Path) -> None:
    shared = ensure_versions_dir(None, root=tmp_path)
    assert shared == (tmp_path / "database" / "migrations" / "versions").resolve()
    assert shared.is_dir()

    module = ensure_versions_dir("access", root=tmp_path)
    assert module == module_versions_dir("access", root=tmp_path).resolve()
    assert module.is_dir()


def test_version_location_paths_discovers_modules(tmp_path: Path) -> None:
    shared = shared_versions_dir(tmp_path)
    shared.mkdir(parents=True)
    ensure_versions_dir("access", root=tmp_path)
    ensure_versions_dir("users", root=tmp_path)
    (tmp_path / "modules" / "_registry.json").write_text("{}", encoding="utf-8")
    # no versions dir → ignored
    (tmp_path / "modules" / "ghost").mkdir()

    paths = version_location_paths(tmp_path)
    assert paths[0] == shared.resolve()
    assert module_versions_dir("access", root=tmp_path).resolve() in paths
    assert module_versions_dir("users", root=tmp_path).resolve() in paths
    assert len(paths) == 3


def test_apply_version_locations_sets_config(tmp_path: Path) -> None:
    ensure_versions_dir(None, root=tmp_path)
    ensure_versions_dir("access", root=tmp_path)

    class _Cfg:
        def __init__(self) -> None:
            self.values: dict[str, str] = {}

        def set_main_option(self, key: str, value: str) -> None:
            self.values[key] = value

    cfg = _Cfg()
    apply_version_locations(cfg, root=tmp_path)
    assert cfg.values["version_locations"] == version_locations_option(tmp_path)
    assert str(shared_versions_dir(tmp_path).resolve()) in cfg.values["version_locations"]
    assert "access" in cfg.values["version_locations"]
