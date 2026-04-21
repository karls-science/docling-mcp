"""This module defines shared resources."""

import os

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from docling_core.types.doc.document import (
    DoclingDocument,
    NodeItem,
)

_TRUTHY = {"1", "true", "yes", "on"}


def _split_csv(raw: str | None) -> list[str]:
    """Parse a comma-separated env var into a list of trimmed, non-empty values."""
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def _transport_security_from_env() -> TransportSecuritySettings | None:
    """Build ``TransportSecuritySettings`` from environment variables.

    Recognized variables:

    - ``DOCLING_MCP_ALLOWED_HOSTS``: comma-separated list of allowed ``Host``
      header values (e.g. ``"localhost:8000,10.0.0.5:8000"``). Wildcard ports
      are supported by the SDK (e.g. ``"localhost:*"``).
    - ``DOCLING_MCP_ALLOWED_ORIGINS``: comma-separated list of allowed
      ``Origin`` header values.
    - ``DOCLING_MCP_DISABLE_DNS_REBINDING_PROTECTION``: set to a truthy value
      (``1``/``true``/``yes``/``on``) to disable DNS-rebinding protection
      entirely. Intended for trusted-network deployments.

    Returns ``None`` when no variables are set, preserving the default
    ``FastMCP`` behavior (auto-enable localhost-only protection).
    """
    disable = os.environ.get("DOCLING_MCP_DISABLE_DNS_REBINDING_PROTECTION", "")
    if disable.strip().lower() in _TRUTHY:
        return TransportSecuritySettings(enable_dns_rebinding_protection=False)

    allowed_hosts = _split_csv(os.environ.get("DOCLING_MCP_ALLOWED_HOSTS"))
    allowed_origins = _split_csv(os.environ.get("DOCLING_MCP_ALLOWED_ORIGINS"))
    if not allowed_hosts and not allowed_origins:
        return None

    return TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    )


# Create a single shared FastMCP instance
mcp = FastMCP("docling", transport_security=_transport_security_from_env())

# Define your shared cache here if it's used by multiple tools
local_document_cache: dict[str, DoclingDocument] = {}
local_stack_cache: dict[str, list[NodeItem]] = {}
