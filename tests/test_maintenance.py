from pathlib import Path

from typer.testing import CliRunner

from forge_console.cli import create_cli


def test_down_and_up(tmp_path: Path, monkeypatch) -> None:
    (tmp_path / "modules").mkdir()
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
    monkeypatch.setenv("FORGE_APP_ROOT", str(tmp_path))
    monkeypatch.chdir(tmp_path)

    cli = create_cli()
    runner = CliRunner()
    flag = tmp_path / "storage" / "framework" / "maintenance"

    result = runner.invoke(cli, ["down"])
    assert result.exit_code == 0, result.output
    assert flag.exists()
    assert "Maintenance on" in result.output

    result = runner.invoke(cli, ["up"])
    assert result.exit_code == 0, result.output
    assert not flag.exists()
    assert "Maintenance off" in result.output

    result = runner.invoke(cli, ["up"])
    assert result.exit_code == 0, result.output
    assert "Already up" in result.output
