# FastAPI Snowflake & SQLite Server

Modular, scalable FastAPI server using **SQLModel**, **SQLAlchemy**, **Alembic**, and **uv** (Python 3.14), supporting seamless switching and migrations between local **SQLite** and **Snowflake**.

## Package Manager & Runtime
- **Package manager**: `uv` (`pyproject.toml` + `uv.lock`)
- **Python**: `3.14` (pinned in `.python-version`)

## Quickstart (Local SQLite)

```bash
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run fastapi dev app/main.py
```

Open Swagger UI at `http://127.0.0.1:8000/docs`.

## Switching to Snowflake & Running Migrations

Set `DB_BACKEND=snowflake` and your Snowflake credentials in `.env` (password or key-pair auth via `SNOWFLAKE_PRIVATE_KEY_PATH`), then run the exact same Alembic migrations:

```bash
uv run alembic upgrade head
uv run fastapi run app/main.py
```

### How Seamless SQLite -> Snowflake Migrations Work
- `app/db/alembic_snowflake.py` registers a custom `SnowflakeImpl` with Alembic (`transactional_ddl = False`, safely skipping `CREATE INDEX` / `DROP INDEX` on Snowflake standard tables).
- `app/db/base.py` provides `UTCDateTime` (rendered as `sa.DateTime(timezone=True)` in Alembic migrations) so timestamps behave identically on SQLite and Snowflake (`TIMESTAMP_TZ`).
- `alembic/env.py` enables `render_as_batch=True` only for SQLite and uses `app.db.engine.build_engine` for both backends.

### Automatic Standalone SQL Files (Snowflake)
Whenever `alembic upgrade` applies one or more migrations and succeeds, `alembic/env.py` automatically runs `export_all_sql()` (`app.db.sql_exporter`), generating `.up.sql`, `.down.sql`, and `all_up.sql` in `migrations_sql/snowflake/` (set `ALEMBIC_EXPORT_SQL=0` to disable).

You can also regenerate them manually anytime:

```bash
uv run python scripts/export_sql.py
```

### Initialize Local SQLite DB (Python / SQLModel Only)
Create the local SQLite database directly from `SQLModel.metadata` without raw SQL (even when `DB_BACKEND=snowflake` in `.env`):

```bash
uv run python scripts/init_sqlite.py
```

## Running Tests & Linting

```bash
uv run pytest -v
uv run ruff check .
```
