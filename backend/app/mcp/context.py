"""Part 36: who is calling an MCP tool, and the frame every tool call runs in.

A call comes with a Part 30 API key (HTTP: `Authorization: Bearer <key>` checked by app.mcp.http; stdio: the
HRA_API_KEY / HRA_COMPANY environment of `python -m app.mcp`). Each tool call then goes through the same checks as
the public API (app.public_api.base.check_caller): the key's scope, the module, the per-key rate limit shared with
the public API, the AI usage counted for the key's owner. The key acts as its creator: their permissions, their
company only. Every call adds a usage row (metering, method "MCP") and an audit row with the key's name.
"""

import contextvars
import time
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterator, Optional
from uuid import UUID

from mcp.server.mcpserver.exceptions import ToolError

from app.platform.tenancy.context import TenantContext, reset_current_tenant, set_current_tenant
from app.public_api.base import ApiError, Caller, authenticate_key, check_caller


@dataclass(frozen=True)
class McpCaller:
    """The company and the raw key of this connection (the key is checked again on every call, so a revoked key
    stops working at once)."""

    tenant: TenantContext
    raw_key: str


_CALLER: "contextvars.ContextVar[Optional[McpCaller]]" = contextvars.ContextVar("mcp_caller", default=None)
STDIO_CALLER: Optional[McpCaller] = None  # set once by `python -m app.mcp`
SESSION_FACTORY = None  # tests: a callable returning their own session (the default opens and closes one)


def set_caller(c: Optional[McpCaller]) -> contextvars.Token:
    return _CALLER.set(c)


def reset_caller(token: contextvars.Token) -> None:
    _CALLER.reset(token)


def current_caller() -> McpCaller:
    c = _CALLER.get() or STDIO_CALLER
    if c is None:
        raise ToolError("unauthorized: send your API key as 'Authorization: Bearer <key>' (Settings > Developers > MCP).")
    return c


def _session():
    if SESSION_FACTORY is not None:
        return SESSION_FACTORY(), False
    from app.core.database import SessionLocal

    return SessionLocal(), True


# argument names whose values never go into the audit log (resume text, files, free text a person wrote)
_NOT_LOGGED = ("resume_text", "resume_base64", "jd_text", "question", "payload", "key_responsibilities", "consent_text")


def _safe_args(args: dict) -> dict:
    out = {}
    for k, v in (args or {}).items():
        if k in _NOT_LOGGED:
            out[k] = f"({len(str(v or ''))} characters)" if v else None
        elif isinstance(v, (str, int, float, bool, type(None))):
            out[k] = v if not isinstance(v, str) else v[:200]
        elif isinstance(v, UUID):
            out[k] = str(v)
        else:
            out[k] = str(v)[:200]
    return out


def _record(db, tenant: TenantContext, caller: Caller, tool: str, status: int, ms: int, args: dict, entity_id: Optional[UUID],
            error: Optional[str]) -> None:
    """Usage row (shared metering with the public API) + audit row with the key's name. Never breaks the call."""
    from app.audit.service import log_action
    from app.models.public_api import ApiUsage

    try:
        if not db.is_active:  # a failed tool left the session in a failed transaction
            db.rollback()
        db.add(ApiUsage(tenant_id=tenant.tenant_id, api_key_id=caller.key.id, method="MCP", endpoint=f"mcp/{tool}", status_code=status, ms=ms,
                        created_at=datetime.now(timezone.utc)))
        db.commit()
        details: dict[str, Any] = {"api_key_id": str(caller.key.id), "key_name": caller.key.name, "key_prefix": caller.key.prefix,
                                   "acts_as": caller.user.email, "tool": tool, "arguments": _safe_args(args), "status": status}
        if error:
            details["error"] = error[:300]
        log_action(db, "mcp_tool", entity_id, f"mcp_{tool}", f"mcp:{caller.key.name}"[:50], details)
    except Exception:  # noqa: BLE001 -- metering and the audit row never break a call
        db.rollback()


class CallFrame:
    """What a tool body gets: the session, the public API's Caller, and a place to say which record it touched."""

    def __init__(self, db, caller: Caller):
        self.db, self.caller = db, caller
        self.entity_id: Optional[UUID] = None

    @property
    def sensitive(self) -> bool:
        return "sensitive" in (self.caller.key.scopes or [])


@contextmanager
def tool_call(tool: str, scope: str, args: Optional[dict] = None) -> Iterator[CallFrame]:
    """Run one tool call as the key's owner, in their company. ApiError / HTTPException / ValueError become a plain
    ToolError the AI tool can show; anything else becomes a generic error (the detail stays in the server log)."""
    from fastapi import HTTPException

    from app.public_api.router import _from_http

    mc = current_caller()
    token = set_current_tenant(mc.tenant)
    db, own = _session()
    start = time.perf_counter()
    caller: Optional[Caller] = None
    frame: Optional[CallFrame] = None
    status, error = 200, None
    try:
        try:
            key, user = authenticate_key(db, mc.tenant, mc.raw_key)
            caller = Caller(key, user, mc.tenant)  # metered from here on, as the public API meters a refused call
            caller = check_caller(db, mc.tenant, key, user, scope)
            frame = CallFrame(db, caller)
            yield frame
        except ApiError as exc:
            status, error = exc.status_code, (exc.detail or {}).get("message", str(exc.detail))
            raise ToolError(f"{(exc.detail or {}).get('code', 'error')}: {error}") from exc
        except HTTPException as exc:
            api = _from_http(exc)
            status, error = api.status_code, api.detail["message"]
            raise ToolError(f"{api.detail['code']}: {error}") from exc
        except PermissionError as exc:
            status, error = 403, f"The key's owner is not allowed to do this ({exc})."
            raise ToolError(f"forbidden: {error}") from exc
        except ToolError as exc:
            status, error = 400, str(exc)
            raise
        except ValueError as exc:
            status, error = 409, str(exc)
            raise ToolError(f"conflict: {exc}") from exc
        except Exception as exc:
            from app.platform.connectors.router import NoConnectionForPurposeError

            if isinstance(exc, NoConnectionForPurposeError):
                status, error = 503, str(exc)
                raise ToolError(f"ai_unavailable: {exc}") from exc
            import logging

            logging.getLogger(__name__).exception("MCP tool %s failed", tool)
            status, error = 500, type(exc).__name__
            raise ToolError("server_error: Something went wrong on our side. Try again later.") from exc
    finally:
        if caller is not None:
            _record(db, mc.tenant, caller, tool, status, int((time.perf_counter() - start) * 1000), args or {},
                    frame.entity_id if frame else None, error)
        if own:
            db.close()
        reset_current_tenant(token)
