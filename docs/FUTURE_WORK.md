# Future work

Items the owner has decided to do later, with where they came from. Each needs its own part when its time comes.

## Cloud / AWS phase

Logged 2026-11-21 (owner decisions after the Part 30 proofs, docs/ui/PART30.md 30.2h).

1. ~~**One-row settings tables per company.**~~ **Done in Part 37.1 (2026-12-07).** `interview_scheduling_settings`,
   `hr_integrations` and `local_import_settings` hold one row per company (unique `tenant_id`, RLS); the old row moved
   to ctd-techs; the mailbox secrets stay encrypted under `MASTER_KEY`. Test keys (sandbox) now schedule interviews too
   (docs/PUBLIC_API.md). Proof: docs/ui/PART37.md.
2. ~~**Separate-database companies are not reachable by the app.**~~ **Done in Part 37.2-37.4 (2026-12-07).** The
   company is picked by host name (`<slug>.<TENANT_HOST_SUFFIXES>`, e.g. `acme.localhost`) through the control plane;
   each dedicated-database company gets its own small connection pool (closed when idle, capped in number); migrations,
   the scheduler, Autopilot, webhooks and agents loop over every company in its own database; sign-up makes a
   dedicated-database company end to end (CTD approval still gates it); files live under `<tenant_id>/` in one store
   (local folder by default, S3-compatible with `FILE_STORAGE=s3`). Proof: docs/ui/PART37.md.

### What still waits for AWS (logged 2026-12-07, Part 37)

3. **Real domains.** On this PC companies are reached at `<slug>.localhost`. On AWS: a wildcard DNS record and TLS
   certificate (e.g. `*.hr.<domain>`), `TENANT_HOST_SUFFIXES=hr.<domain>`, and `FRONTEND_URL` / `PLATFORM_URL` per
   environment. A company's own domain (`TenantDomain`) also needs its certificate.
4. **The S3 bucket.** The code is ready (`FILE_STORAGE=s3`, `FILE_STORAGE_S3_BUCKET` / `_REGION` / `_PREFIX`; keys from
   the instance role, never from code). Needed: the bucket (private, encrypted, versioned), the IAM role, a lifecycle
   rule for backups, and `python -m hrctl.files move-to-companies --apply` before switching (it moves local files into
   each company's folder; 193 old files on this PC are referred to by no row and stay where they are, for the owner to
   look at).
5. **Secrets.** Company database DSNs live in the control plane's SecretStore (encrypted under `MASTER_KEY`). On AWS:
   `MASTER_KEY` and the database admin password in AWS Secrets Manager / KMS, not in `.env`.
6. **Databases at scale.** Each dedicated company is a database on the one PostgreSQL server here (pool 3 + 2 overflow
   per company, `TENANT_DB_MAX_ENGINES=64`). On AWS: RDS sizing for `max_connections`, RDS Proxy or PgBouncer in front
   when companies grow, per-company backups (`hrctl backup` already dumps each company database separately) and
   restore drills.

