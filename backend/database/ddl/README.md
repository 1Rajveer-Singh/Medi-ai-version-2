DDL Usage
=========

This folder contains SQL DDL and helper files to create the `patients`, `analysis`, and `users` tables in PostgreSQL.

Files
- `create_tables.sql` — main DDL; creates tables, constraints, JSONB fields, indexes, and timestamp triggers.
- `docker-compose-db-example.yml` — example docker-compose service that mounts this folder into Postgres' `/docker-entrypoint-initdb.d` so SQL runs on first DB init.
- `apply_create_tables.ps1` — PowerShell helper to copy and run the SQL file inside a running Postgres container.

How to run
----------

Option A — Run on container startup (recommended for dev/test):
1. Start Postgres with the example compose snippet (adjust names/passwords):

```powershell
# from repo root
docker compose -f backend/database/ddl/docker-compose-db-example.yml up -d
```

On first initialization Postgres will run any `.sql` files under `/docker-entrypoint-initdb.d`.

Option B — Apply to an already-running container with the helper script:

```powershell
# Example usage (adjust container name & DB):
.\.\backend\database\ddl\apply_create_tables.ps1 -ContainerName "postgres_container" -DbName "my_database" -DbUser "postgres" -SqlFile ".\backend\database\ddl\create_tables.sql"
```

Notes & recommendations
----------------------
- The DDL enables the `pgcrypto` extension for UUID generation. If your environment restricts extensions, change `analysis.analysis_id` to `SERIAL`.
- If you want the SQL to run every time the container starts (not just the first init), run it manually via the helper script. Files in `/docker-entrypoint-initdb.d` are only executed when the database cluster is initialized.
- For production setups, integrate these DDL changes into your migration framework (Flyway, Liquibase, Alembic, Django migrations, etc.) rather than relying on init scripts.
- Consider adding an audit trail (who/when changed records) for compliance.
