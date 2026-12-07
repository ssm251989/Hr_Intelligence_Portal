import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Migration/admin DSN (a Postgres superuser locally) -- Alembic's own env.py files read
    # this one, since DDL (ALTER TABLE, CREATE POLICY, ...) needs rights beyond what the
    # runtime app role below has. Never used for ordinary request/query traffic.
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")
    # Part 2 (docs/HRMS_COMPLETE_SPEC.txt): the control plane's own database -- tenants,
    # plans, module enablement -- deliberately separate from DATABASE_URL (tenant #1's own
    # data) even under TENANCY_MODE=single, so control-plane and tenant migrations/backups
    # stay independent from day one rather than needing a later split. Also a migration/
    # admin DSN -- see APP_CONTROL_PLANE_DATABASE_URL for the runtime one.
    CONTROL_PLANE_DATABASE_URL: str = os.getenv("CONTROL_PLANE_DATABASE_URL", "")
    # Part 2's actual runtime connections -- a non-superuser role (RLS is unconditionally
    # bypassed for a Postgres superuser, FORCE ROW LEVEL SECURITY or not, so the app must
    # never query as one -- see app.platform.tenancy.rls's own comment). Falls back to the
    # admin DSNs above only so a fresh clone that hasn't set these up yet doesn't hard-crash
    # on import; every real environment (including this repo's own local dev, see .env)
    # sets both explicitly.
    APP_DATABASE_URL: str = os.getenv("APP_DATABASE_URL") or DATABASE_URL
    APP_CONTROL_PLANE_DATABASE_URL: str = os.getenv("APP_CONTROL_PLANE_DATABASE_URL") or CONTROL_PLANE_DATABASE_URL
    # single (the only mode deployed at launch, decision A1 -- one installation per client)
    # or multi (kept in the code, not deployed -- section B). A deployment-shape choice,
    # not tenant data, per section A's own carve-out.
    TENANCY_MODE: str = os.getenv("TENANCY_MODE", "single")
    # Part 37.2 (multi mode): a company is found by its host name <slug>.<suffix> (besides control_plane.tenant_domains),
    # e.g. <slug>.localhost on this PC, <slug>.<domain> in the cloud. Comma-separated suffixes.
    TENANT_HOST_SUFFIXES: tuple = tuple(s.strip().lower().lstrip(".") for s in os.getenv("TENANT_HOST_SUFFIXES", "localhost").split(",") if s.strip())
    # Part 37.2: a connection pool per dedicated-database company -- small, closed when idle, capped in number.
    TENANT_DB_POOL_SIZE: int = int(os.getenv("TENANT_DB_POOL_SIZE", "3"))
    TENANT_DB_MAX_OVERFLOW: int = int(os.getenv("TENANT_DB_MAX_OVERFLOW", "2"))
    TENANT_DB_IDLE_CLOSE_SECONDS: int = int(os.getenv("TENANT_DB_IDLE_CLOSE_SECONDS", "600"))
    TENANT_DB_MAX_ENGINES: int = int(os.getenv("TENANT_DB_MAX_ENGINES", "64"))
    # Part 37.4: where company files live -- "local" (a folder, default) or "s3" (an S3-compatible bucket: AWS S3,
    # MinIO, the client's own storage). Inside it every file is <tenant_id>/<kind>/<name>.
    FILE_STORAGE: str = os.getenv("FILE_STORAGE", "local").strip().lower()
    FILE_STORAGE_ROOT: str = os.getenv("FILE_STORAGE_ROOT", "")  # local: the folder (default backend/uploads)
    FILE_STORAGE_S3_BUCKET: str = os.getenv("FILE_STORAGE_S3_BUCKET", "")
    FILE_STORAGE_S3_ENDPOINT: str = os.getenv("FILE_STORAGE_S3_ENDPOINT", "")  # empty = AWS; e.g. http://127.0.0.1:9000 for MinIO
    FILE_STORAGE_S3_REGION: str = os.getenv("FILE_STORAGE_S3_REGION", "ap-south-1")
    FILE_STORAGE_S3_PREFIX: str = os.getenv("FILE_STORAGE_S3_PREFIX", "")  # keys go under this prefix in the bucket
    # development | staging | production -- destructive tools (hrctl data reset) refuse to run in production
    ENV: str = os.getenv("ENV", "development")
    # platform/secrets/store.py's backend selector; MASTER_KEY wraps DbEncryptedSecretStore's
    # per-tenant data-encryption key (envelope encryption), never used to encrypt secrets
    # directly. This pair is deployment/infra config (per-installation, MODE 1), not tenant
    # data -- allowed to live in env per section A's own carve-out.
    SECRET_BACKEND: str = os.getenv("SECRET_BACKEND", "db_encrypted")
    MASTER_KEY: str = os.getenv("MASTER_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    # HR Agent Platform Phase 0: AI calls can go through Amazon Bedrock (AWS SDK credential chain:
    # AWS_ACCESS_KEY_ID/AWS_SECRET_ACCESS_KEY, an AWS profile, or the server's IAM role -- no key here).
    # AI_PROVIDER is only the fallback when no tenant setting (ai.provider) can be read.
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "anthropic")  # anthropic | amazon_bedrock
    AWS_REGION: str = os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION") or "ap-south-1"
    BEDROCK_INFERENCE_PREFIX: str = os.getenv("BEDROCK_INFERENCE_PREFIX", "global.")  # global. | in. | none
    SECRET_KEY: str = os.getenv("SECRET_KEY", "")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480"))
    GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "")
    GOOGLE_CLIENT_SECRET: str = os.getenv("GOOGLE_CLIENT_SECRET", "")
    GOOGLE_REDIRECT_URI: str = os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/google/callback")
    DOCUSIGN_INTEGRATION_KEY: str = os.getenv("DOCUSIGN_INTEGRATION_KEY", "")
    DOCUSIGN_SECRET_KEY: str = os.getenv("DOCUSIGN_SECRET_KEY", "")
    DOCUSIGN_ACCOUNT_ID: str = os.getenv("DOCUSIGN_ACCOUNT_ID", "")
    DOCUSIGN_AUTH_BASE_URL: str = os.getenv("DOCUSIGN_AUTH_BASE_URL", "https://account-d.docusign.com")
    DOCUSIGN_API_BASE_URL: str = os.getenv("DOCUSIGN_API_BASE_URL", "https://demo.docusign.net")
    DOCUSIGN_REDIRECT_URI: str = os.getenv("DOCUSIGN_REDIRECT_URI", "http://localhost:8000/auth/docusign/callback")
    LINKEDIN_CLIENT_ID: str = os.getenv("LINKEDIN_CLIENT_ID", "")
    LINKEDIN_CLIENT_SECRET: str = os.getenv("LINKEDIN_CLIENT_SECRET", "")
    LINKEDIN_REDIRECT_URI: str = os.getenv("LINKEDIN_REDIRECT_URI", "http://localhost:8000/auth/linkedin/callback")
    # LinkedIn deprecates API versions on a rolling schedule (YYYYMM format) -- bump this
    # via env var if LinkedIn starts rejecting requests with an "unsupported version" error,
    # no code change needed.
    LINKEDIN_API_VERSION: str = os.getenv("LINKEDIN_API_VERSION", "202507")
    # Used to build the job link included in the LinkedIn hiring-announcement post
    # (backend has no other way to know the frontend's origin).
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
    # Used to build the interview confirmation link emailed to candidates (Part 3) -- that
    # link is served directly by this backend (GET /interview-confirm/{token}, a self-
    # contained HTML page), not by the frontend SPA, so it needs the backend's own origin
    # rather than FRONTEND_URL.
    APP_BASE_URL: str = os.getenv("APP_BASE_URL", "http://localhost:8000")

    # ---- Part 13: deployment / reliability / security (per-installation infra config,
    # never tenant data -- section A's carve-out) ----
    REDIS_URL: str = os.getenv("REDIS_URL", "")
    CELERY_ALWAYS_EAGER: bool = os.getenv("CELERY_ALWAYS_EAGER", "true").lower() == "true"
    RATE_LIMIT_ENABLED: bool = os.getenv("RATE_LIMIT_ENABLED", "true").lower() == "true"
    RATE_LIMIT_USER_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_USER_PER_MINUTE", "1200"))
    RATE_LIMIT_ANON_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_ANON_PER_MINUTE", "300"))
    RATE_LIMIT_TENANT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_TENANT_PER_MINUTE", "20000"))
    HSTS_ENABLED: bool = os.getenv("HSTS_ENABLED", "false").lower() == "true"
    CLAMAV_HOST: str = os.getenv("CLAMAV_HOST", "")
    CLAMAV_PORT: int = int(os.getenv("CLAMAV_PORT", "3310"))
    AV_SCAN_REQUIRED: bool = os.getenv("AV_SCAN_REQUIRED", "false").lower() == "true"  # fail closed if the scanner is unreachable
    LOG_FORMAT: str = os.getenv("LOG_FORMAT", "text")  # text | json
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    METRICS_TOKEN: str = os.getenv("METRICS_TOKEN", "")  # if set, /metrics requires "Authorization: Bearer <token>"
    SENTRY_DSN: str = os.getenv("SENTRY_DSN", "")
    OTEL_EXPORTER_OTLP_ENDPOINT: str = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "")
    # Data residency (section E): regions a tenant may be pinned to. India-only by default.
    ALLOWED_REGIONS: tuple = tuple(r.strip() for r in os.getenv("ALLOWED_REGIONS", "ap-south-1,ap-south-2").split(",") if r.strip())
    SUPERADMIN_SESSION_MINUTES: int = int(os.getenv("SUPERADMIN_SESSION_MINUTES", "30"))
    IMPERSONATION_MAX_MINUTES: int = int(os.getenv("IMPERSONATION_MAX_MINUTES", "30"))

    # ---- Part 19.2: module activation codes go to CTD Techs (platform-level, never editable by
    # a client admin; `hrctl activation set-approver` overrides the list in the control plane).
    # Every approver must be in ACTIVATION_ALLOWED_DOMAIN, which must be ctdtechs.com or under it.
    ACTIVATION_APPROVER_EMAILS: tuple = tuple(e.strip().lower() for e in os.getenv("ACTIVATION_APPROVER_EMAILS", "kg@ctdtechs.com").split(",") if e.strip())
    ACTIVATION_ALLOWED_DOMAIN: str = os.getenv("ACTIVATION_ALLOWED_DOMAIN", "ctdtechs.com").strip().lower()
    ACTIVATION_CODE_DAYS: int = int(os.getenv("ACTIVATION_CODE_DAYS", "7"))
    # The PLATFORM system mailbox (not a client's mailbox): activation emails go out through it.
    PLATFORM_SMTP_HOST: str = os.getenv("PLATFORM_SMTP_HOST", "")
    PLATFORM_SMTP_PORT: int = int(os.getenv("PLATFORM_SMTP_PORT", "587"))
    PLATFORM_SMTP_USER: str = os.getenv("PLATFORM_SMTP_USER", "")
    PLATFORM_SMTP_PASSWORD: str = os.getenv("PLATFORM_SMTP_PASSWORD", "")
    PLATFORM_SMTP_STARTTLS: bool = os.getenv("PLATFORM_SMTP_STARTTLS", "true").lower() == "true"
    PLATFORM_MAIL_FROM: str = os.getenv("PLATFORM_MAIL_FROM", "HR Platform <no-reply@ctdtechs.com>")
    # Part 28.5: cloud sign-up. Companies get <slug>.<PLATFORM_DOMAIN>; the confirmation link points at PLATFORM_URL.
    PLATFORM_DOMAIN: str = os.getenv("PLATFORM_DOMAIN", "localhost")
    PLATFORM_URL: str = os.getenv("PLATFORM_URL", "http://localhost:5173")
    # fix 2026-10-04: run interview scheduling's background work (undo-window release, mailbox
    # retries) inside the web app. Default: on when there is no Celery worker (no REDIS_URL).
    # Development only: "127.0.0.1:1025" sends EVERY email (HR mailbox, connections) to a local
    # capture such as mailpit instead of the real mail server. Empty in production.
    DEV_MAIL_CAPTURE: str = os.getenv("DEV_MAIL_CAPTURE", "")
    # L3 (Part 27, owner decision: CLOSE): no public sign-up. The first admin comes from the installer; everyone
    # else is invited by HR. Only the test suite turns this on (its helpers create users through /auth/register).
    PUBLIC_SIGNUP_ENABLED: bool = os.getenv("PUBLIC_SIGNUP_ENABLED", "false").lower() == "true"
    # Background work inside the backend (owner 2026-10-04): every Celery-beat job (reminders, 24 h salary-form
    # reminder, document / joining reminders, timers, report schedules ...) runs in-process when there is no
    # Celery worker. Default: on when REDIS_URL isn't set. Never run both (the worker's beat would double them).
    JOBS_IN_APP: bool = os.getenv("JOBS_IN_APP", "true" if not os.getenv("REDIS_URL") else "false").lower() == "true"
    INTERVIEW_JOBS_IN_APP: bool = os.getenv("INTERVIEW_JOBS_IN_APP", str(JOBS_IN_APP)).lower() == "true"


settings = Settings()
