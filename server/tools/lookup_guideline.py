"""lookup_clinical_guideline tool handler."""

from __future__ import annotations

import time

from server.audit import audit_tool_call
from server.data import guidelines
from server.models import LookupGuidelineInput, LookupGuidelineOutput


def handle(payload: LookupGuidelineInput, actor: str) -> LookupGuidelineOutput:
    start = time.perf_counter()
    try:
        matches = guidelines.search(payload.condition, payload.patient_age)
        out = LookupGuidelineOutput(guidelines=matches)
        audit_tool_call(
            tool_name="lookup_clinical_guideline",
            actor=actor,
            input_summary={
                "condition": payload.condition,
                "age_filter": payload.patient_age,
                "match_count": len(matches),
            },
            outcome="success",
            duration_ms=(time.perf_counter() - start) * 1000,
        )
        return out
    except Exception as e:
        audit_tool_call(
            tool_name="lookup_clinical_guideline",
            actor=actor,
            input_summary={"condition": payload.condition},
            outcome="failure",
            duration_ms=(time.perf_counter() - start) * 1000,
            error=str(e),
        )
        raise
