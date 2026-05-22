"""OAuth 2.1 authentication per the November 2025 MCP specification.

The November 2025 spec added MCP servers as OAuth 2.1 Resource Servers, which means:
- The server validates bearer tokens issued by an external Authorization Server.
- Tokens MUST include a resource indicator (RFC 8707) identifying THIS server.
- The server rejects tokens whose audience does not match.

This module provides a minimal token validator. In production, you would configure
JWKS URLs for your IdP (Okta, Auth0, Microsoft Entra, Google Identity Platform).

Reference: https://modelcontextprotocol.io/specification/2025-11-05/basic/authorization
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from jose import JWTError, jwt


class AuthError(Exception):
    """Raised when token validation fails. The server returns 401 to the client."""


@dataclass(frozen=True)
class AuthContext:
    """Verified information about the calling agent.

    `actor` is logged into the audit trail for every tool call.
    """

    actor: str
    scopes: frozenset[str]
    raw_claims: dict[str, Any]


def get_expected_resource() -> str:
    """The resource URI that tokens must target.

    This is the URI a well-behaved Authorization Server includes as the `aud` claim
    when issuing tokens for this MCP server.
    """
    return os.getenv("MCP_RESOURCE_URI", "https://clinical-mcp.local/")


def get_jwks_url() -> str | None:
    return os.getenv("OAUTH_JWKS_URL")


def get_required_scopes() -> frozenset[str]:
    raw = os.getenv("MCP_REQUIRED_SCOPES", "clinical:read")
    return frozenset(s.strip() for s in raw.split() if s.strip())


def validate_token(
    bearer_token: str,
    *,
    expected_resource: str | None = None,
    required_scopes: frozenset[str] | None = None,
    signing_key: str | None = None,
) -> AuthContext:
    """Validate an OAuth 2.1 bearer token and return an AuthContext.

    Raises AuthError on any validation failure.

    For the reference implementation we accept an HS256 signing key via env var
    (OAUTH_SIGNING_KEY). In production you would fetch the JWKS from your IdP and
    cache it, then validate RS256/ES256 tokens against the live keys.
    """
    expected_resource = expected_resource or get_expected_resource()
    required_scopes = required_scopes or get_required_scopes()
    signing_key = signing_key or os.getenv("OAUTH_SIGNING_KEY")

    if not signing_key:
        raise AuthError(
            "Server has no signing key configured. Set OAUTH_SIGNING_KEY or wire JWKS."
        )

    try:
        claims = jwt.decode(
            bearer_token,
            signing_key,
            algorithms=["HS256", "RS256", "ES256"],
            audience=expected_resource,
            options={"verify_aud": True},
        )
    except JWTError as e:
        raise AuthError(f"Token validation failed: {e}") from e

    actor = claims.get("sub") or claims.get("client_id")
    if not actor:
        raise AuthError("Token missing both 'sub' and 'client_id' claims")

    scope_str = claims.get("scope", "")
    token_scopes = frozenset(scope_str.split())
    if not required_scopes.issubset(token_scopes):
        missing = required_scopes - token_scopes
        raise AuthError(f"Token missing required scopes: {sorted(missing)}")

    return AuthContext(actor=str(actor), scopes=token_scopes, raw_claims=claims)
