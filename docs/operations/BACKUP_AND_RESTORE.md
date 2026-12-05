# Backup and restore policy

Back up PostgreSQL, critical configuration (excluding plaintext secrets), raw/normalized dataset archives, model registry metadata and required model artifacts. Keep backups outside the primary Docker volume where possible. Define retention and disk-space alerts.

A backup is not accepted until a restore test succeeds in an isolated environment. Record backup ID, timestamp, database schema/version, checksum, artifact references and restore test outcome. Never overwrite the only valid backup during a failed restore.

Do not automatically delete prediction, odds, settlement, audit or provenance history to free disk. Use explicit retention policies approved by the owner. Exports should include machine-readable JSON/CSV where useful.
