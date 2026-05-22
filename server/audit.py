"""Append-only audit log for every tool call.

In production this would write to a SIEM, a write-once S3 bucket, or a tamper-evident
database. For this reference implementation it writes structured JSON to stderr via
structlog, where it can be tailed into any log aggregator.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import structlog

_logger = structlog.get_logger("clinical_mcp.audit")


def audit_tool_call(
    *,
    tool_name: str,
    actor: str,
    input_summary: dict[str, Any],
    outcome: str,
    duration_ms: float,
    error: str | None = None,
) -> None:
    """Record one tool invocation.

    Args:
        tool_name: e.g. 'search_patients'
        actor: who or what invoked this tool. From the auth context for HTTP transport,
               or "local" for stdio.
        input_summary: redacted summary of the input. Never log raw PHI.
        outcome: 'success' | 'failure' | 'denied'
        duration_ms: tool execution time
        error: error message if outcome is 'failure'
    """
    _logger.info(
        "tool_invocation",
        timestamp=datetime.now(UTC).isoformat(),
        tool=tool_name,
        actor=actor,
        input=input_summary,
        outcome=outcome,
        duration_ms=round(duration_ms, 2),
        error=error,
    )


def configure_logging(level: str = "INFO") -> None:
    """Configure structlog for JSON logs to stderr."""
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.add_log_level,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(structlog.stdlib, level.upper(), 20)
        ),
    )
