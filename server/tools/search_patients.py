"""search_patients tool handler."""

from __future__ import annotations

import time

from server.audit import audit_tool_call
from server.data import patients
from server.models import SearchPatientsInput, SearchPatientsOutput


def handle(payload: SearchPatientsInput, actor: str) -> SearchPatientsOutput:
    start = time.perf_counter()
    try:
        matches, truncated = patients.search(payload.query, payload.limit)
        out = SearchPatientsOutput(patients=matches, truncated=truncated)
        audit_tool_call(
            tool_name="search_patients",
            actor=actor,
            input_summary={"query_len": len(payload.query), "limit": payload.limit},
            outcome="success",
            duration_ms=(time.perf_counter() - start) * 1000,
        )
        return out
    except Exception as e:
        audit_tool_call(
            tool_name="search_patients",
            actor=actor,
            input_summary={"query_len": len(payload.query), "limit": payload.limit},
            outcome="failure",
            duration_ms=(time.perf_counter() - start) * 1000,
            error=str(e),
        )
        raise
