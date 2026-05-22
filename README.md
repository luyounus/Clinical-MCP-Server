# Clinical MCP Server

A production-shaped Model Context Protocol server that exposes clinical knowledge and workflow primitives to any MCP-compatible LLM client. Built in Python with FastMCP, with a TypeScript reference client and OAuth 2.1 authentication per the November 2025 MCP spec.

```
Claude Desktop / Cursor / Custom Agent
              |
              |  MCP (stdio or HTTP)
              v
       Clinical MCP Server
       |        |       |       |       |
       v        v       v       v       v
   Patient   Refer-   Drug   Clinical  Code
   Search    rals    Inter-  Guide-   Lookup
                     actions  lines    (ICD/CPT)
```

## Why This Exists

LLMs are excellent at clinical reasoning when they have the right context. The bottleneck in 2026 is not the model, it is the structured retrieval layer that grounds the model in real clinical data. This server provides that layer through MCP, so any agent (Claude Desktop, Cursor, a custom LangGraph app, a Vertex AI Agent Engine deployment) can use it without writing custom integration code.

The use cases this enables.

- A clinician asks an agent "what is the prior auth path for a colonoscopy on this Cigna plan" and the agent calls `lookup_payer_requirements` to ground the answer.
- A health system FDE builds an agent that triages incoming referrals using `search_patients`, `check_drug_interactions`, and `lookup_clinical_guideline` as composable primitives.
- A patient-facing care navigator agent uses `find_code` to translate clinical jargon into plain language using ICD-10 and CPT crosswalks.

## What This Repo Demonstrates

This repo is a portfolio artifact. It demonstrates four things.

1. **MCP server fluency.** Five tools, a resource, and a prompt template, all conforming to the November 2025 MCP spec.
2. **Production hygiene.** OAuth 2.1 with Resource Indicators (RFC 8707), structured logging, request tracing, full pytest coverage, GitHub Actions CI, multi-stage Docker.
3. **Cross-language craft.** Python server with FastMCP plus a TypeScript reference client showing end-to-end integration.
4. **Healthcare domain awareness.** PHI handling, audit log architecture, BAA-conscious design notes that make compliance reviewers happy.

## Quick Start

### Run the server locally

```bash
git clone git@github.com:luyounus/clinical-mcp-server.git
cd clinical-mcp-server
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
clinical-mcp-server
```

The server starts on stdio by default. To run over HTTP:

```bash
clinical-mcp-server --transport http --port 8765
```

### Hook to Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "clinical": {
      "command": "clinical-mcp-server"
    }
  }
}
```

Restart Claude Desktop. Open a new conversation. Claude should now show "clinical" in the tools menu.

### Hook to Cursor

Add to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "clinical": {
      "command": "clinical-mcp-server"
    }
  }
}
```

### Try it with the TypeScript client

```bash
cd client
npm install
npm run demo
```

This spawns the server, lists its tools, and runs a sample clinical workflow.

## The Five Tools

| Tool | What it does | Why it matters |
|---|---|---|
| `search_patients` | Search the synthetic patient store by name, MRN, DOB, or insurance | The primitive any clinical agent needs first |
| `lookup_clinical_guideline` | Retrieve evidence-based guidelines by condition (ACG, USPSTF) | Grounds LLM advice in real medical guidance |
| `check_drug_interactions` | Cross-reference medications for known interactions | Safety-critical, exactly the kind of thing you do NOT want the LLM to hallucinate |
| `lookup_payer_requirements` | Find prior-auth requirements for a procedure on a given payer plan | The Tennr/Innovaccer wedge in tool form |
| `find_code` | Look up ICD-10 or CPT codes by description, or translate code to description | The jargon translator |

Each tool is fully typed with Pydantic v2, validated on input, audit-logged on use.

## Architecture

```
server/
  __init__.py
  __main__.py           # CLI entry point, stdio vs http transport selection
  server.py             # FastMCP server, tool registration
  auth.py               # OAuth 2.1 with Resource Indicators
  audit.py              # Append-only audit log (every tool call captured)
  models.py             # Pydantic schemas for every input/output shape
  data/
    patients.py         # Synthetic patient store (replace with real data via env var)
    guidelines.py       # In-memory guideline corpus
    interactions.py     # Drug-drug interaction database (simplified)
    payers.py           # Payer requirement rules
    codes.py            # ICD-10 / CPT lookup tables
  tools/
    search_patients.py
    lookup_guideline.py
    check_interactions.py
    lookup_payer.py
    find_code.py
```

Each tool lives in its own module with input model, output model, the handler function, and an audit trail hook.

## Security and Compliance

This repo ships with synthetic data only. Before connecting it to real PHI, you must.

1. Run on infrastructure covered by a Business Associate Agreement with your model provider (Anthropic, OpenAI, and Google all sign BAAs at enterprise tier as of 2026).
2. Enable OAuth 2.1 authentication (see `docs/AUTH.md`).
3. Configure the audit log destination to a tamper-evident store (your SIEM, an append-only S3 bucket, or a write-once database).
4. Review the OWASP MCP Top 10 against your deployment (see `docs/SECURITY.md`).
5. Have your compliance team sign off.

See `docs/COMPLIANCE.md` for the full checklist.

## Development

```bash
# Setup
pip install -e ".[dev]"

# Tests
pytest

# Lint and typecheck
ruff check .
mypy server/

# Run with verbose audit logging
LOG_LEVEL=DEBUG clinical-mcp-server

# Build the Docker image
docker build -t clinical-mcp-server .
docker run -p 8765:8765 clinical-mcp-server --transport http
```

## Roadmap

- [x] Five core tools with synthetic data
- [x] OAuth 2.1 with Resource Indicators
- [x] TypeScript reference client
- [x] Docker multi-stage build
- [x] GitHub Actions CI
- [ ] HL7 v2 message parser as a tool
- [ ] FHIR R4 resource adapter (Patient, Encounter, Observation, DocumentReference)
- [ ] pgvector-backed semantic search across guidelines
- [ ] Streaming responses for long lookups

## Credits and Inspiration

Built by Luay Younus (luayyounus.com) as part of a transition from Microsoft Intune backend engineering to Forward Deployed Engineering and health tech founding. The architecture choices draw on Anthropic's MCP best practices, the November 2025 MCP specification, and the OWASP MCP Top 10. The clinical knowledge in the seed data is sourced from public guidelines (USPSTF, ACG, NIH) and is for demonstration only.

## License

MIT. See LICENSE.
