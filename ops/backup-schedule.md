# Backup Schedule

## PostgreSQL

Run `scripts/backup-postgres.ps1` hourly for production databases and retain:

- Hourly backups for 48 hours
- Daily backups for 30 days
- Monthly backups for 13 months

Verify restore monthly in a non-production environment.

## Object Storage

Enable S3 bucket versioning and lifecycle transition to infrequent access after 30 days. Enable object lock where compliance requires immutable retention.
