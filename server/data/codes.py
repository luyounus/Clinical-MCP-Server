"""ICD-10 and CPT code lookup.

A curated set focused on GI / primary care. Real systems would back this with a
full code set under license. This module supports two query modes:
- code -> description (when query matches a code pattern)
- description -> matching codes (substring match)
"""

from __future__ import annotations

import re
from typing import Literal

from server.models import CodeMatch

_ICD10: dict[str, str] = {
    "E11.9": "Type 2 diabetes mellitus without complications",
    "E11.65": "Type 2 diabetes mellitus with hyperglycemia",
    "E78.5": "Hyperlipidemia, unspecified",
    "I10": "Essential (primary) hypertension",
    "K21.9": "Gastro-esophageal reflux disease without esophagitis",
    "K21.0": "Gastro-esophageal reflux disease with esophagitis",
    "K58.0": "Irritable bowel syndrome with diarrhea",
    "K58.1": "Irritable bowel syndrome with constipation",
    "K58.9": "Irritable bowel syndrome without diarrhea",
    "K50.90": "Crohn's disease, unspecified, without complications",
    "K51.90": "Ulcerative colitis, unspecified, without complications",
    "K57.30": "Diverticulosis of large intestine without perforation or abscess",
    "K59.00": "Constipation, unspecified",
    "K92.2": "Gastrointestinal hemorrhage, unspecified",
    "R10.13": "Epigastric pain",
    "R19.7": "Diarrhea, unspecified",
    "Z12.11": "Encounter for screening for malignant neoplasm of colon",
    "Z85.038": "Personal history of other malignant neoplasm of large intestine",
    "Z87.19": "Personal history of other diseases of the digestive system",
}

_CPT: dict[str, str] = {
    "45378": "Colonoscopy, flexible; diagnostic",
    "45380": "Colonoscopy, flexible; with biopsy, single or multiple",
    "45385": "Colonoscopy, flexible; with removal of polyp(s) by snare technique",
    "43235": "Esophagogastroduodenoscopy, flexible, transoral; diagnostic",
    "43239": "Esophagogastroduodenoscopy, flexible, transoral; with biopsy",
    "74183": "MRI abdomen with contrast",
    "74176": "CT abdomen and pelvis without contrast",
    "74177": "CT abdomen and pelvis with contrast",
    "76700": "Ultrasound abdomen complete",
    "G0121": "Colorectal cancer screening colonoscopy on individual not meeting criteria for high risk",
    "G0105": "Colorectal cancer screening colonoscopy on individual at high risk",
    "99213": "Office or other outpatient visit for established patient, low complexity",
    "99214": "Office or other outpatient visit for established patient, moderate complexity",
}

_ICD10_CODE_PATTERN = re.compile(r"^[A-TV-Z][0-9][0-9A-Z](\.[0-9A-Z]{1,4})?$", re.IGNORECASE)
_CPT_CODE_PATTERN = re.compile(r"^([0-9]{4,5}|[A-Z][0-9]{4})$", re.IGNORECASE)


def _looks_like_icd10(q: str) -> bool:
    return bool(_ICD10_CODE_PATTERN.match(q))


def _looks_like_cpt(q: str) -> bool:
    return bool(_CPT_CODE_PATTERN.match(q))


def search(
    query: str,
    system: Literal["icd10", "cpt", "auto"] = "auto",
    limit: int = 10,
) -> list[CodeMatch]:
    """Search by code or description.

    If system is 'auto', the query shape determines the path. Otherwise the
    requested system is searched.
    """
    q = query.strip()
    if not q:
        return []

    matches: list[CodeMatch] = []

    if system in ("icd10", "auto") and _looks_like_icd10(q):
        # Code to description
        upper = q.upper()
        if upper in _ICD10:
            matches.append(CodeMatch(code=upper, description=_ICD10[upper], system="icd10"))

    if system in ("cpt", "auto") and _looks_like_cpt(q):
        upper = q.upper()
        if upper in _CPT:
            matches.append(CodeMatch(code=upper, description=_CPT[upper], system="cpt"))

    if matches:
        return matches[:limit]

    # Description search
    q_lower = q.lower()

    if system in ("icd10", "auto"):
        for code, desc in _ICD10.items():
            if q_lower in desc.lower():
                matches.append(CodeMatch(code=code, description=desc, system="icd10"))

    if system in ("cpt", "auto"):
        for code, desc in _CPT.items():
            if q_lower in desc.lower():
                matches.append(CodeMatch(code=code, description=desc, system="cpt"))

    return matches[:limit]
