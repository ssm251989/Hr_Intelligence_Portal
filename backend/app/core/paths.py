"""The request's path as the API sees it (Part 37). The one-port app (app/web.py) mounts the API at /_api, and
Starlette keeps that mount in request.url.path; every path rule (tenant-less pages, module and licence gates, rate
limits, agency access ...) is written for the API's own paths, so it must read this instead."""

from starlette.requests import Request


def app_path(request: Request) -> str:
    path = request.url.path
    root = request.scope.get("root_path") or ""
    if root and path.startswith(root):
        path = path[len(root):] or "/"
    return path
