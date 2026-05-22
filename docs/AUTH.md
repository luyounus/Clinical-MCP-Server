# Authentication

This server implements OAuth 2.1 with Resource Indicators per the November 2025 MCP specification. Stdio transport runs unauthenticated by local-process trust. HTTP transport should always require auth in production.

## Quick Start with HS256 (Development)

For local testing, you can use a symmetric HS256 signing key.

```bash
export OAUTH_SIGNING_KEY="dev-key-replace-with-real-secret-min-32-chars"
export MCP_RESOURCE_URI="https://clinical-mcp.local/"
export MCP_REQUIRED_SCOPES="clinical:read clinical:write"

clinical-mcp-server --transport http --port 8765 --require-auth
```

Issue a test token (anywhere that can sign HS256):

```python
from jose import jwt
from datetime import datetime, timedelta, UTC

token = jwt.encode(
    {
        "sub": "agent:planner-1",
        "aud": "https://clinical-mcp.local/",
        "scope": "clinical:read",
        "exp": int((datetime.now(UTC) + timedelta(hours=1)).timestamp()),
    },
    "dev-key-replace-with-real-secret-min-32-chars",
    algorithm="HS256",
)
print(token)
```

Pass it as a Bearer token in the Authorization header.

## Production with RS256 + JWKS

In production you would.

1. Register the MCP server as a Resource in your IdP (Okta, Auth0, Microsoft Entra, Google Identity Platform).
2. The IdP gives you a JWKS URL like `https://acme.okta.com/.well-known/jwks.json`.
3. Set `OAUTH_JWKS_URL` to that URL.
4. Issue tokens with `aud` set to your MCP server's canonical URI and `scope` set to the scopes the calling agent needs.

The Resource Indicator (`aud` claim) is what prevents a token issued for one MCP server from being replayed against another.

## Scopes

The server expects at least one of these scopes on every token.

| Scope | What it grants |
|---|---|
| `clinical:read` | All five lookup tools |
| `clinical:write` | (Reserved for future tools that mutate state, e.g. submit_referral) |
| `clinical:admin` | (Reserved for admin tools like rotate audit log) |

Adjust `MCP_REQUIRED_SCOPES` to enforce stricter requirements per environment.

## What This Does Not Yet Handle

This is a reference implementation. For a real production deployment you would also.

- Cache the JWKS with a sensible TTL (5 minutes is a good starting point).
- Implement token introspection for stateful revocation.
- Add per-actor rate limiting.
- Wire OpenTelemetry trace context propagation so auth events correlate with tool calls.

PRs welcome on any of the above.
