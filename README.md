<div align="center">
  <img src="https://raw.githubusercontent.com/ardavanshamroshan/forge-console/main/.github/readme/banner.png" alt="Forge Console" width="100%">
</div>

<p align="center"><a href="#generate-a-module">Generate a module</a> · <a href="#commands">Commands</a> · <a href="#install">Install</a> · <a href="#develop">Develop</a> · <a href="README.fa.md" lang="fa" dir="rtl">معرفی فارسی</a></p>

# Forge Console

I built Forge Console in Python with Typer, inspired by Laravel Artisan. I wanted a new module to start in the right place every time. The CLI generates files from shared templates, lists routes and manages migrations. Changing a template affects future modules while existing files stay in the application.

A [Forge Kit](https://github.com/ardavanshamroshan/forge-kit) project supplies the `app.console` entry point. This package owns the [commands](src/forge_console/commands/) and [templates](src/forge_console/stubs/).

## Generate a module

In a fresh [Forge Kit application](https://github.com/ardavanshamroshan/forge-kit#create-a-project), run the commands from the app root. If the first list already includes `courses`, choose a new name before generating the module.

```bash
uv run python -m app.console module:list
uv run python -m app.console module:make courses
uv run python -m app.console module:list
```

Compare the two lists. The second should include an enabled `courses` entry. Open `modules/courses/routes/` to define endpoints, `modules/courses/app/` for application code and `modules/courses/database/` for migrations and seeds.

### Where does the generated code come from?

Follow the [CLI entry point](src/forge_console/cli.py) to the [generators](src/forge_console/generators/) and compare the files with the templates. A change to the shared generator affects future modules. To customize only this application, edit the generated files inside the app.

## Layering

```text
forge-runtime     → Application / Provider / Container + lifespan hooks + module_registry
forge-console     → Typer CLI + stubs + Alembic wrappers (this package)
forge-kit         → forge init + template that wires both
product app       → branding entry, domain modules, deploy
```

Boot / providers / lifespan stay in **forge-runtime**. This package is CLI only.

## Commands

| Group | Commands |
|-------|----------|
| `help` | `help [TOPIC]` |
| `down` / `up` | maintenance flag → HTTP 503 / normal (per-request check) |
| `module:*` | `list` `show` `make` `enable` `deactivate` `delete` `status` |
| `make:*` | controller, model, repository, service, schema, policy, event, enum, exception, helper, middleware, provider, job, listener, factory, seeder, migration |
| `migrate:*` | `migrate` `migrate:fresh` `migrate:rollback` `migrate:status` |
| `route:list` | dump FastAPI routes (`--method` `--path` `--name`) |

Missing args are prompted interactively.

## Install

```bash
uv add forge-console

# editable (local triad)
uv add --editable /path/to/forge-console

# product apps may vendor for CI/Docker
# forge-console = { path = "vendor/forge-console", editable = true }
```

Depends on `forge-runtime`, `typer`, `rich`, `alembic`.

## App entry

```python
# app/console/__init__.py
from forge_console.cli import create_cli

cli = create_cli(
    name="console",
    help_text="My app console.",
    asgi_app="public.index:app",
    mount_hint="via RouteServiceProvider / routes",
)

def main() -> None:
    cli()
```

```toml
[project.scripts]
console = "app.console:main"
```

```bash
uv run console help
uv run console down          # maintenance on → next request 503
uv run console up            # maintenance off
uv run console module:make courses
uv run console make:model courses Course
uv run console migrate
uv run console route:list
```

`down` / `up` toggle `storage/framework/maintenance`. Apps check the flag **per request** in `public/index.py` middleware — no reload required.

### `create_cli` knobs

| Arg | Default | Role |
|-----|---------|------|
| `name` | `console` | Typer app name |
| `help_text` | `Project console.` | Root help / help title |
| `asgi_app` | `public.index:app` | Import target for `route:list` |
| `mount_hint` | `via RouteServiceProvider / routes` | Hint text in module help |

### App root

Commands resolve paths from the process cwd (project root), or override with:

```bash
export FORGE_APP_ROOT=/path/to/app
```

Expected layout under the app root: `modules/`, `modules/_registry.json`, `alembic.ini`, `database/migrations`, `app/`.

### Module + app layout

`module:make` and `make:*` use nested packages:

```text
modules/<feature>/
  config/  routes/
  database/        # migrations/ seeders/ factories/
  app/
    providers/
    http/          # controllers, middlewares, schemas, dependencies
    models/ repositories/ services/ policies/
    events/ listeners/

app/http/          # shared root HTTP boundary (same folders)
app/providers/
database/          # shared connection + migrations/ seeders/ factories/
```

Domain code stays outside `http`. FastAPI `Depends` helpers may live under `http/dependencies`.

### Migrations (shared + per module)

```bash
# shared → database/migrations/versions
uv run console make:migration "add audit columns"

# module → modules/<name>/database/migrations/versions
uv run console make:migration access "create roles permissions pivot"
uv run console make:migration users add profiles table --empty
```

App `database/migrations/env.py` must register all version paths so `migrate` sees module revisions:

```python
from forge_console.migration_paths import apply_version_locations

apply_version_locations(config)
```

`module:make` scaffolds `database/migrations/versions/` empty. One Alembic chain; files may live under modules.

## Package layout

```text
forge_console/
  cli.py                 # create_cli(...)
  commands/              # help, modules, make, migrate, routes
  generators/            # artifact + module scaffolding
  stubs/                 # .stub templates for make:* / module:make
  module_registry.py     # path-aware wrap of forge_runtime.module_registry
  alembic_runner.py      # migrate:* helpers
```

## Guidelines

**Do**

- Keep app `app/console/` as branding + `create_cli` only
- Add new generators / commands in this package
- Reuse `forge_runtime.module_registry` for enable/disable JSON

**Don't**

- Don't reimplement Application / Provider / lifespan hooks here (forge-runtime)
- Don't put Academy domain stubs here
- Don't ship a project generator here (forge-kit)

## Develop

```bash
uv sync --extra dev
uv run ruff check src tests
uv run forge-console --help   # package script (same CLI)
```
