"""Part 36.1: `python -m app.mcp` - the MCP server over stdio, for a desktop AI client on the server machine.

    HRA_API_KEY=hra_live_...  HRA_COMPANY=<company slug or host>  python -m app.mcp

The key is a Part 30 API key (Settings > Developers); it is checked against the company before the server starts
and again on every call, with the same scopes, permissions, rate limit and audit log as over HTTP. HRA_COMPANY is
not needed when the install has one company (TENANCY_MODE=single). Logs go to stderr: stdout carries only MCP.
"""

import logging
import os
import sys


def _tenant(company: str):
    from app.core.config import settings
    from app.platform.tenancy.database_cp import ControlPlaneSessionLocal
    from app.platform.tenancy.middleware import _to_context
    from app.platform.tenancy.models_cp import Tenant, TenantDomain

    db = ControlPlaneSessionLocal()
    try:
        if company:
            row = db.query(Tenant).filter(Tenant.slug == company).first()
            if row is None:
                domain = db.query(TenantDomain).filter(TenantDomain.host == company.split(":")[0].lower()).first()
                row = db.get(Tenant, domain.tenant_id) if domain else None
        elif settings.TENANCY_MODE == "single":
            row = db.query(Tenant).order_by(Tenant.created_at.asc()).first()
        else:
            raise SystemExit("Set HRA_COMPANY to the company's slug or host (this install has many companies).")
        if row is None:
            raise SystemExit(f"No company '{company}' on this install.")
        if row.status != "active":
            raise SystemExit(f"The company '{row.slug}' is {row.status}.")
        return _to_context(row)
    finally:
        db.close()


def main() -> None:
    logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
    raw = (os.environ.get("HRA_API_KEY") or "").strip()
    if not raw:
        raise SystemExit("Set HRA_API_KEY to an API key from Settings > Developers.")
    tenant = _tenant((os.environ.get("HRA_COMPANY") or "").strip())

    from app.core.database import SessionLocal
    from app.mcp import context
    from app.platform.tenancy.context import set_current_tenant
    from app.public_api.base import ApiError, authenticate_key

    set_current_tenant(tenant)
    db = SessionLocal()
    try:
        key, _user = authenticate_key(db, tenant, raw)
    except ApiError as exc:
        raise SystemExit(f"API key refused: {exc.detail['message']}") from exc
    finally:
        db.close()
    print(f"HR Automation MCP: company {tenant.slug}, key '{key.name}' ({key.prefix}...), scopes {', '.join(key.scopes or [])}", file=sys.stderr)
    context.STDIO_CALLER = context.McpCaller(tenant=tenant, raw_key=raw)

    from app.mcp.server import mcp

    mcp.run("stdio")


if __name__ == "__main__":
    main()
