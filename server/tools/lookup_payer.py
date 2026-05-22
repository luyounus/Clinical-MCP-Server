"""lookup_payer_requirements tool handler."""

from __future__ import annotations

import time

from server.audit import audit_tool_call
from server.data import payers
from server.models import LookupPayerInput, LookupPayerOutput


def handle(payload: LookupPayerInput, actor: str) -> LookupPayerOutput:
    start = time.perf_counter()
    try:
        result = payers.lookup(payload.payer, payload.procedure_code, payload.plan_type)
        out = LookupPayerOutput(requirement=result, found=result is not None)
        audit_tool_call(
            tool_name="lookup_payer_requirements",
            actor=actor,
            input_summary={
                "payer": payload.payer,
                "code": payload.procedure_code,
                "plan_type": payload.plan_type,
                "found": result is not None,
            },
            outcome="success",
            duration_ms=(time.perf_counter() - start) * 1000,
        )
        return out
    except Exception as e:
        audit_tool_call(
            tool_name="lookup_payer_requirements",
            actor=actor,
            input_summary={"payer": payload.payer, "code": payload.procedure_code},
            outcome="failure",
            duration_ms=(time.perf_counter() - start) * 1000,
            error=str(e),
        )
        raise
