# Actual database reference — implementation-maintained

Status: Stage 1 baseline migration implemented and verified.

Actual migration:

- Revision: `20261206_0001`
- File: `apps/api/alembic/versions/20261206_0001_initial_baseline.py`
- Table: `platform_health_probe`
- Columns: integer primary key `id`; timezone-aware `created_at` with database server default.
- Verification: `alembic downgrade base`, `alembic upgrade head`, and `alembic current` all completed successfully in the isolated Nexus PostgreSQL volume.

No future-stage domain tables were added.
