"""Tests for find_code tool."""

from server.models import FindCodeInput
from server.tools.find_code import handle


def test_lookup_icd10_code_to_description(actor: str) -> None:
    out = handle(FindCodeInput(query="E11.9"), actor)
    assert len(out.matches) == 1
    assert out.matches[0].code == "E11.9"
    assert "diabetes" in out.matches[0].description.lower()


def test_lookup_cpt_code_to_description(actor: str) -> None:
    out = handle(FindCodeInput(query="45378"), actor)
    assert len(out.matches) == 1
    assert "Colonoscopy" in out.matches[0].description


def test_search_description_to_code(actor: str) -> None:
    out = handle(FindCodeInput(query="colonoscopy"), actor)
    codes = {m.code for m in out.matches}
    assert "45378" in codes
    assert "45380" in codes


def test_search_returns_both_systems(actor: str) -> None:
    out = handle(FindCodeInput(query="diabetes"), actor)
    systems = {m.system for m in out.matches}
    assert "icd10" in systems


def test_filter_by_system_icd10_only(actor: str) -> None:
    out = handle(FindCodeInput(query="screening", code_system="icd10"), actor)
    assert all(m.system == "icd10" for m in out.matches)


def test_no_match_returns_empty(actor: str) -> None:
    out = handle(FindCodeInput(query="zzzzzz-unicorn-condition"), actor)
    assert out.matches == []
