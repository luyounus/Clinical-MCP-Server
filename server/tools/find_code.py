"""find_code tool handler."""

from __future__ import annotations

import time

from server.audit import audit_tool_call
from server.data import codes
from server.models import FindCodeInput, FindCodeOutput


def handle(payload: FindCodeInput, actor: str) -> FindCodeOutput:
    start = time.perf_counter()
    try:
        matches = codes.search(payload.query, payload.code_system, payload.limit)
        out = FindCodeOutput(matches=matches)
        audit_tool_call(
            tool_name="find_code",
            actor=actor,
            input_summary={
                "query": payload.query,
                "system": payload.code_system,
                "match_count": len(matches),
            },
            outcome="success",
            duration_ms=(time.perf_counter() - start) * 1000,
        )
        return out
    except Exception as e:
        audit_tool_call(
            tool_name="find_code",
            actor=actor,
            input_summary={"query": payload.query, "system": payload.code_system},
            outcome="failure",
            duration_ms=(time.perf_counter() - start) * 1000,
            error=str(e),
        )
        raise
