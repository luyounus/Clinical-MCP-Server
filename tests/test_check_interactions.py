"""Tests for check_drug_interactions tool."""

from server.models import CheckInteractionsInput
from server.tools.check_interactions import handle


def test_warfarin_aspirin_is_major(actor: str) -> None:
    out = handle(CheckInteractionsInput(medications=["warfarin", "aspirin"]), actor)
    assert out.checked_count == 1
    assert len(out.interactions) == 1
    assert out.interactions[0].severity == "major"


def test_simvastatin_clarithromycin_is_contraindicated(actor: str) -> None:
    out = handle(
        CheckInteractionsInput(medications=["simvastatin", "clarithromycin"]),
        actor,
    )
    assert out.interactions[0].severity == "contraindicated"


def test_multiple_meds_check_all_pairs(actor: str) -> None:
    # 4 meds = 6 pairs
    out = handle(
        CheckInteractionsInput(
            medications=["warfarin", "aspirin", "ibuprofen", "metformin"]
        ),
        actor,
    )
    assert out.checked_count == 6
    # warfarin-aspirin and warfarin-ibuprofen are known interactions
    severities = {
        (i.drug_a, i.drug_b, i.severity) for i in out.interactions
    }
    assert ("aspirin", "warfarin", "major") in severities
    assert ("ibuprofen", "warfarin", "major") in severities


def test_no_interactions_for_safe_combo(actor: str) -> None:
    out = handle(
        CheckInteractionsInput(medications=["acetaminophen", "loratadine"]),
        actor,
    )
    assert out.checked_count == 1
    assert out.interactions == []


def test_case_insensitive(actor: str) -> None:
    out = handle(CheckInteractionsInput(medications=["WARFARIN", "Aspirin"]), actor)
    assert len(out.interactions) == 1
