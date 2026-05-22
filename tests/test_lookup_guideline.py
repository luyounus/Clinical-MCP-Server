"""Tests for lookup_clinical_guideline tool."""

from server.models import LookupGuidelineInput
from server.tools.lookup_guideline import handle


def test_find_crc_screening_guideline(actor: str) -> None:
    out = handle(LookupGuidelineInput(condition="colorectal cancer"), actor)
    assert len(out.guidelines) >= 1
    assert any("USPSTF" in g.source for g in out.guidelines)


def test_find_ibs_guideline(actor: str) -> None:
    out = handle(LookupGuidelineInput(condition="irritable bowel"), actor)
    assert len(out.guidelines) >= 1
    assert any("ACG" in g.source for g in out.guidelines)


def test_age_filter_excludes_pediatric_from_crc(actor: str) -> None:
    out = handle(LookupGuidelineInput(condition="colorectal cancer", patient_age=10), actor)
    # CRC screening guideline applies 45-75, age 10 should be excluded
    assert all(
        g.age_range is None or g.age_range[0] <= 10 <= g.age_range[1]
        for g in out.guidelines
    )


def test_age_filter_includes_adult(actor: str) -> None:
    out = handle(LookupGuidelineInput(condition="colorectal cancer", patient_age=55), actor)
    assert len(out.guidelines) >= 1
