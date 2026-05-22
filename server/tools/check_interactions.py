"""check_drug_interactions tool handler."""

from __future__ import annotations

import time

from server.audit import audit_tool_call
from server.data import interactions
from server.models import CheckInteractionsInput, CheckInteractionsOutput


def handle(payload: CheckInteractionsInput, actor: str) -> CheckInteractionsOutput:
    start = time.perf_counter()
    try:
        found, pairs = interactions.check(payload.medications)
        out = CheckInteractionsOutput(interactions=found, checked_count=pairs)
        audit_tool_call(
            tool_name="check_drug_interactions",
            actor=actor,
            input_summary={
                "med_count": len(payload.medications),
                "pairs_checked": pairs,
                "interactions_found": len(found),
            },
            outcome="success",
            duration_ms=(time.perf_counter() - start) * 1000,
        )
        return out
    except Exception as e:
        audit_tool_call(
            tool_name="check_drug_interactions",
            actor=actor,
            input_summary={"med_count": len(payload.medications)},
            outcome="failure",
            duration_ms=(time.perf_counter() - start) * 1000,
            error=str(e),
        )
        raise
