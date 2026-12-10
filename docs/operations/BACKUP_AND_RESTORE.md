# Backup and restore policy

Back up PostgreSQL, critical configuration (excluding plaintext secrets), raw/normalized dataset archives, model registry metadata and required model artifacts. Keep backups outside the primary Docker volume where possible. Define retention and disk-space alerts.

A backup is not accepted until a restore test succeeds in an isolated environment. Record backup ID, timestamp, database schema/version, checksum, artifact references and restore test outcome. Never overwrite the only valid backup during a failed restore.

Do not automatically delete prediction, odds, settlement, audit or provenance history to free disk. Use explicit retention policies approved by the owner. Exports should include machine-readable JSON/CSV where useful.

## Stage 2 remediation backup evidence

- R0 backup ID: `20261210T052130Z`.
- Database dump and raw archive were stored outside the working Docker volumes and old application resources.
- Database and raw archive checksums were independently verified with PowerShell and `certutil`.
- The database dump was restored into a uniquely named disposable PostgreSQL resource.
- The raw archive was restored into a separately named disposable raw volume.
- A test API was started against only those isolated resources and verified live/database-ready.
- Working database and raw-volume counts remained unchanged by restoration testing.
- A later R7 restore from the same R0 dump upgraded to `20261210_0003` and passed the full backend suite.
