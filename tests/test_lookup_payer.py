"""Tests for lookup_payer_requirements tool."""

from server.models import LookupPayerInput
from server.tools.lookup_payer import handle


def test_aetna_colonoscopy_requires_pa(actor: str) -> None:
    out = handle(
        LookupPayerInput(payer="aetna", procedure_code="45378", plan_type="commercial"),
        actor,
    )
    assert out.found is True
    assert out.requirement is not None
    assert out.requirement.prior_auth_required is True


def test_bcbs_colonoscopy_no_pa(actor: str) -> None:
    out = handle(
        LookupPayerInput(payer="bcbs", procedure_code="45378", plan_type="commercial"),
        actor,
    )
    assert out.requirement is not None
    assert out.requirement.prior_auth_required is False


def test_unknown_combination_returns_not_found(actor: str) -> None:
    out = handle(
        LookupPayerInput(payer="aetna", procedure_code="00001", plan_type="commercial"),
        actor,
    )
    assert out.found is False
    assert out.requirement is None


def test_medicare_screening_no_pa(actor: str) -> None:
    out = handle(
        LookupPayerInput(payer="medicare", procedure_code="G0121", plan_type="medicare"),
        actor,
    )
    assert out.requirement is not None
    assert out.requirement.prior_auth_required is False
