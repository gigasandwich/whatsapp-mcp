"""ASGI middleware for the streamable-http transport.

- Answers a ``GET`` on the MCP path that does not accept ``text/event-stream`` with
  405 + ``Allow``. The MCP spec says a server without a standalone SSE stream must
  answer such a GET with 405; the SDK's 406 makes some clients (e.g. claude.ai
  connectors) conclude the URL is not an MCP server.
- Logs one line per request (method, path, a few non-secret headers) to stderr so a
  failing remote client can be diagnosed. Authorization and cookies are never logged.
"""

import sys

from starlette.responses import Response

LOGGED_HEADERS = ("accept", "content-type", "user-agent", "origin", "mcp-protocol-version")


class McpCompatMiddleware:
    def __init__(self, app, path: str = "/mcp") -> None:
        self.app = app
        self.path = path

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope["headers"]}
        shown = " ".join(f"{h}={headers[h]!r}" for h in LOGGED_HEADERS if h in headers)
        print(f"[mcp-req] {scope['method']} {scope['path']} {shown}", file=sys.stderr, flush=True)

        if (
            scope["method"] == "GET"
            and scope["path"] == self.path
            and "text/event-stream" not in headers.get("accept", "")
        ):
            response = Response(status_code=405, headers={"Allow": "POST, DELETE"})
            await response(scope, receive, send)
            return

        await self.app(scope, receive, send)
