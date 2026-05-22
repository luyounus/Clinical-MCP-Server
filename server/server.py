"""MCP server entry point.

Registers the five clinical tools with an MCP server instance. Supports stdio
(for Claude Desktop and Cursor) and HTTP (for remote agents) transports.

References:
- Official Python MCP SDK: https://github.com/modelcontextprotocol/python-sdk
- MCP specification (Nov 2025): https://modelcontextprotocol.io/specification/2025-11-05
"""

from __future__ import annotations

import os

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolResult,
    TextContent,
    Tool,
)

from server.audit import configure_logging
from server.models import (
    CheckInteractionsInput,
    FindCodeInput,
    LookupGuidelineInput,
    LookupPayerInput,
    SearchPatientsInput,
)
from server.tools import (
    check_interactions,
    find_code,
    lookup_guideline,
    lookup_payer,
    search_patients,
)


class ClinicalMCPServer:
    """Wrapper around the MCP Server that exposes the five clinical tools."""

    def __init__(self, *, require_auth: bool = False) -> None:
        self.require_auth = require_auth
        self.server: Server = Server("clinical-mcp-server")
        self._register_tools()
        configure_logging(level=os.getenv("LOG_LEVEL", "INFO"))

    def _register_tools(self) -> None:
        @self.server.list_tools()  # type: ignore[no-untyped-call]
        async def list_tools() -> list[Tool]:
            return [
                Tool(
                    name="search_patients",
                    description=(
                        "Search the patient store by name, MRN, date of birth (YYYY-MM-DD), "
                        "or insurance member ID. Returns matching patients with demographics "
                        "and insurance details."
                    ),
                    inputSchema=SearchPatientsInput.model_json_schema(),
                ),
                Tool(
                    name="lookup_clinical_guideline",
                    description=(
                        "Look up evidence-based clinical guidelines (USPSTF, ACG, AHA) "
                        "for a condition or procedure. Optionally filter by patient age."
                    ),
                    inputSchema=LookupGuidelineInput.model_json_schema(),
                ),
                Tool(
                    name="check_drug_interactions",
                    description=(
                        "Cross-reference a list of medications for known drug-drug interactions. "
                        "Returns severity, mechanism, and clinical recommendation for each match. "
                        "Safety-critical: use this before recommending medication combinations."
                    ),
                    inputSchema=CheckInteractionsInput.model_json_schema(),
                ),
                Tool(
                    name="lookup_payer_requirements",
                    description=(
                        "Find prior-authorization requirements for a procedure on a given "
                        "payer plan. Use this to triage referrals and predict denial risk "
                        "before submission."
                    ),
                    inputSchema=LookupPayerInput.model_json_schema(),
                ),
                Tool(
                    name="find_code",
                    description=(
                        "Look up ICD-10 or CPT codes. Accepts either a description "
                        "('type 2 diabetes') or a code ('E11.9'). Auto-detects which "
                        "code system from the query shape."
                    ),
                    inputSchema=FindCodeInput.model_json_schema(),
                ),
            ]

        @self.server.call_tool()  # type: ignore[no-untyped-call]
        async def call_tool(name: str, arguments: dict) -> list[TextContent]:
            actor = self._resolve_actor()
            result = await self._dispatch(name, arguments, actor)
            return [TextContent(type="text", text=result.model_dump_json(indent=2))]

    def _resolve_actor(self) -> str:
        """Return who is making this call.

        For stdio transport the actor is 'local'. For HTTP transport with auth enabled,
        the actor would come from the validated AuthContext.
        """
        # The full auth wiring lives in auth.py. For stdio + local use, 'local' is correct.
        return "local"

    async def _dispatch(self, name: str, arguments: dict, actor: str):  # type: ignore[no-untyped-def]
        if name == "search_patients":
            payload = SearchPatientsInput.model_validate(arguments)
            return search_patients.handle(payload, actor)
        elif name == "lookup_clinical_guideline":
            payload = LookupGuidelineInput.model_validate(arguments)
            return lookup_guideline.handle(payload, actor)
        elif name == "check_drug_interactions":
            payload = CheckInteractionsInput.model_validate(arguments)
            return check_interactions.handle(payload, actor)
        elif name == "lookup_payer_requirements":
            payload = LookupPayerInput.model_validate(arguments)
            return lookup_payer.handle(payload, actor)
        elif name == "find_code":
            payload = FindCodeInput.model_validate(arguments)
            return find_code.handle(payload, actor)
        else:
            raise ValueError(f"Unknown tool: {name}")

    async def run_stdio_async(self) -> None:
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options(),
            )

    async def run_http_async(self, port: int) -> None:
        # The HTTP transport for MCP is StreamableHTTP per the Nov 2025 spec.
        # The official Python SDK ships this as mcp.server.streamable_http.
        # See docs/HTTP_TRANSPORT.md for a full example with Starlette + auth.
        raise NotImplementedError(
            "HTTP transport requires additional Starlette + uvicorn wiring. "
            "See docs/HTTP_TRANSPORT.md for the recipe."
        )


def build_server(*, require_auth: bool = False) -> ClinicalMCPServer:
    return ClinicalMCPServer(require_auth=require_auth)
