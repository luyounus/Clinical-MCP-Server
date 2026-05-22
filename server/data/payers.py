"""Payer requirements lookup.

A small table of prior-auth requirements for common GI and primary-care procedures
across major payers. Real systems integrate via Availity, Change Healthcare, or
direct payer APIs. This module fakes that surface for demo purposes.
"""

from __future__ import annotations

from server.models import PayerRequirement

# (payer, procedure_code, plan_type) -> PayerRequirement
_RULES: dict[tuple[str, str, str], PayerRequirement] = {}


def _add(
    payer: str,
    code: str,
    plan_type: str,
    prior_auth: bool,
    docs: list[str],
    turnaround_days: int,
    notes: str | None = None,
) -> None:
    key = (payer.lower(), code.upper(), plan_type.lower())
    _RULES[key] = PayerRequirement(
        payer=payer.lower(),
        procedure_code=code.upper(),
        plan_type=plan_type.lower(),
        prior_auth_required=prior_auth,
        documentation_required=docs,
        typical_turnaround_days=turnaround_days,
        notes=notes,
    )


# Colonoscopy (45378 diagnostic, 45380 with biopsy, G0121 screening high risk Medicare)
_add("aetna", "45378", "commercial", True,
     ["referring provider notes", "indication", "prior screening history"],
     3, "Screening colonoscopy may not require PA, check coding")
_add("cigna", "45378", "commercial", True,
     ["clinical notes documenting indication", "previous endoscopy report if applicable"],
     5, "Screening (Z12.11) typically does not require PA")
_add("bcbs", "45378", "commercial", False, [], 0,
     "Diagnostic colonoscopy typically does not require PA in commercial BCBS plans")
_add("united", "45378", "commercial", True,
     ["medical necessity documentation"], 3)
_add("medicare", "G0121", "medicare", False, [], 0,
     "Screening colonoscopy for average-risk patients does not require PA")

# Upper endoscopy (43235)
_add("aetna", "43235", "commercial", True,
     ["symptom documentation", "trial of PPI documented"], 3,
     "Often denied without documented PPI trial")
_add("cigna", "43235", "commercial", True,
     ["clinical notes", "indication"], 5)
_add("bcbs", "43235", "commercial", False, [], 0)
_add("united", "43235", "commercial", True,
     ["medical necessity"], 3)

# MRI abdomen with contrast (74183)
_add("aetna", "74183", "commercial", True,
     ["conservative therapy failure", "prior imaging results"], 5)
_add("cigna", "74183", "commercial", True,
     ["clinical notes", "prior ultrasound or CT if relevant"], 7)
_add("bcbs", "74183", "commercial", True,
     ["medical necessity"], 5)
_add("medicare", "74183", "medicare", False, [], 0,
     "Medicare FFS does not require PA for most imaging")


def lookup(payer: str, code: str, plan_type: str) -> PayerRequirement | None:
    key = (payer.lower(), code.upper(), plan_type.lower())
    return _RULES.get(key)
