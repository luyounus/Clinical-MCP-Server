"""Tests for search_patients tool."""

from server.models import SearchPatientsInput
from server.tools.search_patients import handle


def test_search_by_mrn(actor: str) -> None:
    out = handle(SearchPatientsInput(query="MRN-001"), actor)
    assert len(out.patients) == 1
    assert out.patients[0].name == "Eleanor Park"


def test_search_by_name_partial(actor: str) -> None:
    out = handle(SearchPatientsInput(query="park"), actor)
    names = [p.name for p in out.patients]
    assert "Eleanor Park" in names
    assert "Leon Park" in names


def test_search_by_dob(actor: str) -> None:
    out = handle(SearchPatientsInput(query="1948-03-12"), actor)
    assert len(out.patients) == 1
    assert out.patients[0].mrn == "MRN-001"


def test_search_by_insurance_member_id(actor: str) -> None:
    out = handle(SearchPatientsInput(query="W123456789"), actor)
    assert len(out.patients) == 1
    assert out.patients[0].name == "Marcus Holloway"


def test_search_no_match(actor: str) -> None:
    out = handle(SearchPatientsInput(query="zzzzzz-no-match"), actor)
    assert out.patients == []
    assert out.truncated is False


def test_search_respects_limit(actor: str) -> None:
    # 'a' appears in many names, so this will be capped by the limit
    out = handle(SearchPatientsInput(query="a", limit=3), actor)
    assert len(out.patients) <= 3
