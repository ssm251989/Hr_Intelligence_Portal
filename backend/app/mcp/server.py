"""Part 36: the MCP server - a company's own AI assistant (Claude, ChatGPT, Copilot ...) asks HR Automation questions
and starts work through the Model Context Protocol.

Every tool calls the SAME function the public API (app.public_api.router) or the screen uses - nothing is
re-implemented, so the same rules, approval cards and permissions apply. A screen route called directly skips its
FastAPI permission dependency, so those tools check the permission themselves (need_permission) first.

Safety (36.4): no tool deletes anything; a decision about a person happens only through decide_card with
confirm=true (without it the tool says what would happen and changes nothing); creating a job never publishes it;
every call is written to the audit log with the key's name (app.mcp.context.tool_call). Personal data is masked
unless the key has the "sensitive" scope (app.mcp.masking).
"""

import base64
import binascii
import io
from datetime import date
from typing import Any, Literal, Optional
from uuid import UUID

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.mcpserver.prompts.base import UserMessage
from mcp_types import ToolAnnotations

from app.mcp.context import tool_call
from app.mcp.masking import mask
from app.public_api.base import need_permission

INSTRUCTIONS = (
    "HR Automation for one company. Read tools look up candidates, applications, jobs, approval cards, the hiring "
    "funnel, joiners and the HR handbook. Act tools screen a resume, draft a JD, create a job (never published), add an "
    "application, send interview times and decide an approval card. Everything acts as the person who created the API "
    "key, with their permissions. Decisions about a person are approval cards: call decide_card without confirm first, "
    "show the person what will happen, and only then call it again with confirm=true. Nothing can be deleted here. "
    "Personal data is masked unless the key has the 'sensitive' scope."
)

mcp = MCPServer(name="HR Automation", title="HR Automation", version="1.0.0", instructions=INSTRUCTIONS)

READ = ToolAnnotations(read_only_hint=True, destructive_hint=False, open_world_hint=False)
ACT = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=False)
SENDS = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=True)


def _out(f, summary: str, **data: Any) -> dict:
    """Plain words first, then the ids and figures (encoded as the public API encodes them); masked unless the key has
    "sensitive"."""
    from fastapi.encoders import jsonable_encoder

    return mask(jsonable_encoder({"summary": summary, **data}), f.sensitive)


def _uuid(value: Optional[str], what: str) -> Optional[UUID]:
    if value in (None, ""):
        return None
    try:
        return UUID(str(value))
    except ValueError as exc:
        raise ToolError(f"invalid: {what} must be an id like 3f2b...-... (from another tool's answer).") from exc

