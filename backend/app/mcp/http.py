"""Part 36.1: /mcp over Streamable HTTP, on the same app as the screens and the public API.

The main app's middlewares run first (the company comes from the host, as for the public API). Here the Bearer key
is checked before any MCP message is read, so a client with a wrong key gets a plain 401 at connect. Each request is
served by its own stateless session manager (JSON answers, no server-side session): nothing is shared between
requests or keys, it needs no start-up hook (also under app.web and in tests), and the tools run inside this
request's task, so they see this request's company and key (app.mcp.context).

DNS-rebinding protection is off on purpose: it only allows localhost hosts, while each company has its own host, and
the browser-cookie attack it protects against does not apply - every request needs the Bearer key.
"""

import anyio
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import JSONResponse

from app.mcp.context import McpCaller, _session, reset_caller, set_caller
from app.mcp.server import mcp
from app.platform.tenancy.context import get_current_tenant
from app.public_api.base import ApiError, authenticate_key, bearer

_SECURITY = TransportSecuritySettings(enable_dns_rebinding_protection=False)


def _check_key(tenant, raw: str) -> None:
    db, own = _session()
    try:
        authenticate_key(db, tenant, raw)
    finally:
        if own:
            db.close()


class McpEndpoint:
    """ASGI app for /mcp."""

    async def __call__(self, scope, receive, send) -> None:
        tenant = get_current_tenant()
        if tenant is None:
            await JSONResponse({"error": {"code": "not_found", "message": "No company is configured for this host."}}, status_code=404)(scope, receive, send)
            return
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope.get("headers", [])}
        raw = bearer(headers.get("authorization"))
        try:
            await anyio.to_thread.run_sync(_check_key, tenant, raw)
        except ApiError as exc:
            await JSONResponse({"error": exc.detail}, status_code=exc.status_code, headers=exc.headers)(scope, receive, send)
            return
        token = set_caller(McpCaller(tenant=tenant, raw_key=raw))
        try:
            manager = StreamableHTTPSessionManager(app=mcp._lowlevel_server, json_response=True, stateless=True, security_settings=_SECURITY)
            async with manager.run():
                await manager.handle_request(scope, receive, send)
        finally:
            reset_caller(token)


endpoint = McpEndpoint()
