"""Drug-drug interaction database.

A small but real set of interactions, normalized to lowercase. For demonstration only.
Production deployments should use a licensed clinical decision support database
(First Databank, Wolters Kluwer Lexicomp, Micromedex) which require BAAs and licensing.
"""

from __future__ import annotations

from itertools import combinations

from server.models import Interaction


def _norm(name: str) -> str:
    return name.strip().lower()


# Key is a sorted tuple of normalized drug names
_INTERACTIONS: dict[tuple[str, str], Interaction] = {}


def _add(a: str, b: str, severity: str, mechanism: str, recommendation: str) -> None:
    a_n, b_n = sorted([_norm(a), _norm(b)])
    _INTERACTIONS[(a_n, b_n)] = Interaction(
        drug_a=a_n,
        drug_b=b_n,
        severity=severity,  # type: ignore[arg-type]
        mechanism=mechanism,
        recommendation=recommendation,
    )


_add(
    "warfarin", "aspirin",
    "major",
    "Additive anticoagulant and antiplatelet effects",
    "Avoid concurrent use unless cardiology directed. Monitor INR and bleeding signs.",
)
_add(
    "warfarin", "ibuprofen",
    "major",
    "NSAID inhibits platelet aggregation and may displace warfarin from protein binding",
    "Avoid NSAID. Use acetaminophen instead. If unavoidable, monitor INR closely.",
)
_add(
    "warfarin", "ciprofloxacin",
    "moderate",
    "Ciprofloxacin inhibits CYP1A2 and CYP3A4, increasing warfarin levels",
    "Monitor INR more frequently. Reduce warfarin dose if INR rises.",
)
_add(
    "metformin", "contrast media",
    "moderate",
    "Risk of contrast-induced nephropathy plus lactic acidosis with reduced renal clearance",
    "Hold metformin at time of contrast and for 48 hours after if eGFR < 60.",
)
_add(
    "simvastatin", "clarithromycin",
    "contraindicated",
    "Clarithromycin is a potent CYP3A4 inhibitor, dramatically raising simvastatin levels",
    "Do not combine. Choose an alternative antibiotic (azithromycin) or hold simvastatin.",
)
_add(
    "ssri-sertraline", "tramadol",
    "major",
    "Both increase serotonin. Serotonin syndrome risk.",
    "Avoid combination if possible. If used, monitor for hyperthermia, clonus, agitation.",
)
_add(
    "lisinopril", "potassium",
    "moderate",
    "ACE inhibitors reduce aldosterone, supplemental potassium can cause hyperkalemia",
    "Monitor serum potassium. Avoid potassium-sparing diuretics in combination.",
)
_add(
    "azithromycin", "ondansetron",
    "moderate",
    "Both prolong QT interval",
    "Use cautiously in patients with prolonged QT or on other QT-prolonging drugs. Check ECG.",
)


def check(medications: list[str]) -> tuple[list[Interaction], int]:
    """Check all pairs of meds for interactions.

    Returns (interactions found, total pairs checked).
    """
    normed = [_norm(m) for m in medications]
    pairs = list(combinations(normed, 2))
    found: list[Interaction] = []
    for a, b in pairs:
        key = tuple(sorted([a, b]))
        if key in _INTERACTIONS:
            found.append(_INTERACTIONS[key])
    return found, len(pairs)
