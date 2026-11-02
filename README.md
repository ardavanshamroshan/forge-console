# forge-console

Shared Typer console for apps on forge-runtime / forge-kit:

- `module:*` — list/make/enable/disable/delete
- `make:*` — generators from stubs
- `migrate:*` — Alembic wrappers
- `route:list` — dump FastAPI routes
- `help`

## Install

```bash
uv add forge-console
# or path/editable / vendor in CI
```

## App entry

```python
# app/console/__main__.py or pyproject script
from forge_console.cli import create_cli

cli = create_cli(
    name="console",
    help_text="My app console.",
    asgi_app="public.index:app",
)

def main() -> None:
    cli()
```

```toml
[project.scripts]
console = "app.console:main"
```

Run from app root (or set `FORGE_APP_ROOT`).
