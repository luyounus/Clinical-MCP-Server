"""CLI entry point for clinical-mcp-server."""

from __future__ import annotations

import argparse
import asyncio
import sys

from server.server import build_server


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="clinical-mcp-server",
        description="Clinical MCP server. Exposes patient search, drug interactions, "
        "clinical guidelines, payer requirements, and ICD/CPT lookup to LLM clients.",
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "http"],
        default="stdio",
        help="Transport to expose the server on (default: stdio, for Claude Desktop and Cursor)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8765,
        help="Port to bind when transport=http (default: 8765)",
    )
    parser.add_argument(
        "--require-auth",
        action="store_true",
        help="Require OAuth 2.1 bearer tokens (recommended for HTTP transport)",
    )
    args = parser.parse_args()

    server = build_server(require_auth=args.require_auth)

    if args.transport == "stdio":
        # stdio is the default for Claude Desktop, Cursor, and other local MCP clients
        asyncio.run(server.run_stdio_async())
    else:
        # HTTP transport for remote agents and Vertex AI Agent Engine
        asyncio.run(server.run_http_async(port=args.port))


if __name__ == "__main__":
    sys.exit(main() or 0)
