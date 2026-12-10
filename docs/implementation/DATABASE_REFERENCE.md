# Actual database reference — implementation-maintained

Status: Stage 2 remediation migration implemented and verified.

Actual migration:

- Revision: `20261206_0001`
- File: `apps/api/alembic/versions/20261206_0001_initial_baseline.py`
- Table: `platform_health_probe`
- Columns: integer primary key `id`; timezone-aware `created_at` with database server default.
- Verification: `alembic downgrade base`, `alembic upgrade head`, and `alembic current` all completed successfully in the isolated Nexus PostgreSQL volume.

## Stage 2 migration

- Revision: `20261208_0002`
- File: `apps/api/alembic/versions/20261208_0002_vision_data_core.py`
- Canonical tables: `vision_competition`, `vision_season`, `vision_team`, `vision_team_alias`, `vision_player`, `vision_player_alias`, `vision_fixture`, `vision_fixture_result`, `vision_team_game_stat`, `vision_player_game_stat`.
- Import/audit tables: `vision_raw_import`, `vision_apply_audit`.
- PostgreSQL checks cover fixture team distinction, result score ranges, result verification values, fixture status and shooting made/attempted relationships.
- Raw original files are not stored in PostgreSQL. Metadata and SHA-256 references use `vision_raw_import`; bytes use the `nexus_raw_import_data` named volume.

## Stage 2 remediation migration

- Revision: `20261210_0003`
- File: `apps/api/alembic/versions/20261210_0003_stage2_remediation.py`
- Adds exact fixture participants and deferred PostgreSQL triggers.
- Adds fixture periods, source registry/lineage, import items, reconciliation decisions, apply operations, canonical revisions, corrections and storage-orphan records.
- Adds fixture lineups and composite player-stat relationships.
- Adds source-aware competition/season aliases and NULL-safe alias uniqueness.
- Adds scalar and cross-table constraints for result/status/verification, periods/overtime, participant sets, statistics and lineup evidence.
- Working database verified at `20261210_0003 (head)` after R0 backup/restore and isolated migration tests.
