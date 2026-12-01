"""Side-effect-free helpers for MCP server configuration env vars."""

# Accepted WHATSAPP_MCP_TRANSPORT values mapped to FastMCP transport names.
# "http" is a friendly alias for the spec's current "streamable-http" transport.
TRANSPORT_ALIASES = {
    "stdio": "stdio",
    "http": "streamable-http",
    "streamable-http": "streamable-http",
    "streamable_http": "streamable-http",
    "sse": "sse",
}
DEFAULT_MCP_HOST = "127.0.0.1"
DEFAULT_MCP_PORT = 8000


def resolve_transport(value: str | None) -> str:
    """Map a WHATSAPP_MCP_TRANSPORT value to a FastMCP transport name.

    Unset or whitespace-only values default to "stdio".
    Raises ValueError for unrecognized values.
    """
    normalized = (value or "").strip().lower() or "stdio"
    try:
        return TRANSPORT_ALIASES[normalized]
    except KeyError:
        accepted = ", ".join(sorted(TRANSPORT_ALIASES))
        raise ValueError(
            f"Invalid WHATSAPP_MCP_TRANSPORT={value!r}; recommended values: stdio, http, sse "
            f"(http maps to the spec's streamable-http transport; all accepted inputs: {accepted})"
        ) from None


def resolve_host(value: str | None) -> str:
    """Parse WHATSAPP_MCP_HOST, defaulting to DEFAULT_MCP_HOST."""
    return (value or "").strip() or DEFAULT_MCP_HOST


def resolve_port(value: str | None) -> int:
    """Parse WHATSAPP_MCP_PORT, defaulting to DEFAULT_MCP_PORT.

    Unset or whitespace-only values default to DEFAULT_MCP_PORT.
    Raises ValueError for non-integer or out-of-range values.
    """
    value = (value or "").strip()
    if not value:
        return DEFAULT_MCP_PORT
    try:
        port = int(value)
    except ValueError:
        raise ValueError(f"Invalid WHATSAPP_MCP_PORT={value!r}; must be an integer") from None
    if not 1 <= port <= 65535:
        raise ValueError(f"Invalid WHATSAPP_MCP_PORT={value!r}; must be between 1 and 65535") from None
    return port


LOOPBACK_HOSTS = ["127.0.0.1:*", "localhost:*", "[::1]:*"]


def resolve_allowed_hosts(value: str | None) -> list[str]:
    """Parse WHATSAPP_MCP_ALLOWED_HOSTS, a comma-separated list of public hostnames.

    Hostnames only (no scheme, no port), e.g. "vita-1.taild3204f.ts.net".
    Unset or blank returns an empty list.
    """
    return [h.strip().lower() for h in (value or "").split(",") if h.strip()]


def resolve_allowed_origins(value: str | None) -> list[str]:
    """Parse WHATSAPP_MCP_ALLOWED_ORIGINS, a comma-separated list of full origins.

    Each entry is scheme + host (+ optional port), e.g. "https://claude.ai".
    Unset or blank returns an empty list.
    """
    return [o.strip().rstrip("/").lower() for o in (value or "").split(",") if o.strip()]


def build_allowed_hosts_and_origins(
    hostnames: list[str], extra_origins: list[str] | None = None
) -> tuple[list[str], list[str]]:
    """Expand hostnames into Host-header and Origin patterns, keeping loopback allowed.

    Each hostname matches with or without a port. Origins derived from hostnames are
    https only; extra_origins (e.g. https://claude.ai) are appended as given.
    """
    hosts = list(LOOPBACK_HOSTS)
    origins = ["http://127.0.0.1:*", "http://localhost:*", "http://[::1]:*"]
    for name in hostnames:
        hosts += [name, f"{name}:*"]
        origins += [f"https://{name}", f"https://{name}:*"]
    origins += extra_origins or []
    return hosts, origins
