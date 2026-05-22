"""Clinical guidelines seed data.

Real deployments would back this with a vector store and proper source documents.
This is a curated set chosen to be useful for the demo, sourced from public USPSTF,
ACG, and AHA guidance. For demonstration only, not clinical decision support.
"""

from __future__ import annotations

from datetime import date

from server.models import Guideline

_GUIDELINES: list[Guideline] = [
    Guideline(
        id="USPSTF-CRC-2021",
        title="Screening for Colorectal Cancer",
        source="USPSTF",
        recommendation=(
            "Screen for colorectal cancer in adults aged 45 to 75 years. "
            "Options include colonoscopy every 10 years, FIT annually, "
            "FIT-DNA every 1 to 3 years, CT colonography every 5 years."
        ),
        grade="B",
        age_range=(45, 75),
        last_updated=date(2021, 5, 18),
    ),
    Guideline(
        id="ACG-IBS-2021",
        title="ACG Clinical Guideline: Management of Irritable Bowel Syndrome",
        source="ACG",
        recommendation=(
            "Positive diagnostic strategy preferred over diagnosis of exclusion. "
            "Limited testing in patients without alarm features. "
            "First-line therapies include soluble fiber, peppermint oil, "
            "and trial of low FODMAP diet."
        ),
        grade=None,
        age_range=(18, 120),
        last_updated=date(2021, 1, 11),
    ),
    Guideline(
        id="ACG-GERD-2022",
        title="ACG Clinical Guideline for the Diagnosis and Management of GERD",
        source="ACG",
        recommendation=(
            "Lifestyle modifications plus 8 week trial of PPI for typical symptoms. "
            "Endoscopy if alarm features (dysphagia, GI bleeding, anemia, weight loss). "
            "Long-term PPI use should be at lowest effective dose."
        ),
        grade=None,
        age_range=(18, 120),
        last_updated=date(2022, 1, 1),
    ),
    Guideline(
        id="ACG-IBD-CD-2018",
        title="ACG Clinical Guideline: Management of Crohn's Disease in Adults",
        source="ACG",
        recommendation=(
            "Risk-stratify at diagnosis. Top-down therapy with biologics for high-risk patients. "
            "Step-up for low risk. Treat to target including endoscopic healing."
        ),
        grade=None,
        age_range=(18, 120),
        last_updated=date(2018, 4, 1),
    ),
    Guideline(
        id="USPSTF-DM-2021",
        title="Screening for Prediabetes and Type 2 Diabetes",
        source="USPSTF",
        recommendation=(
            "Screen adults aged 35 to 70 years who have overweight or obesity. "
            "Repeat every 3 years if results are normal."
        ),
        grade="B",
        age_range=(35, 70),
        last_updated=date(2021, 8, 24),
    ),
    Guideline(
        id="AHA-HTN-2017",
        title="ACC/AHA Hypertension Guideline",
        source="AHA",
        recommendation=(
            "Stage 1 HTN: 130-139 / 80-89. Stage 2: >=140 / >=90. "
            "Initiate antihypertensive if ASCVD risk >=10% or comorbid CVD/DM/CKD."
        ),
        grade=None,
        age_range=(18, 120),
        last_updated=date(2017, 11, 13),
    ),
    Guideline(
        id="USPSTF-LUNG-2021",
        title="Lung Cancer Screening",
        source="USPSTF",
        recommendation=(
            "Annual LDCT for adults aged 50 to 80 with 20 pack-year smoking history "
            "who currently smoke or have quit within the past 15 years."
        ),
        grade="B",
        age_range=(50, 80),
        last_updated=date(2021, 3, 9),
    ),
]


def all_guidelines() -> list[Guideline]:
    return list(_GUIDELINES)


def search(condition: str, patient_age: int | None = None) -> list[Guideline]:
    """Naive text search over guideline title and recommendation."""
    q = condition.strip().lower()
    if not q:
        return []

    out: list[Guideline] = []
    for g in _GUIDELINES:
        haystack = f"{g.title} {g.recommendation}".lower()
        if q in haystack:
            if patient_age is not None and g.age_range is not None:
                low, high = g.age_range
                if not (low <= patient_age <= high):
                    continue
            out.append(g)
    return out
