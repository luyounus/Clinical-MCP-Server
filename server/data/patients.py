"""Synthetic patient store. Twenty patients designed to exercise every search path.

Real deployments would replace this module with an adapter to your patient index
(EHR, MPI, or warehouse). Keep the function signatures the same and the rest of the
server keeps working.
"""

from __future__ import annotations

from datetime import date

from server.models import Patient

_PATIENTS: list[Patient] = [
    Patient(mrn="MRN-001", name="Eleanor Park", dob=date(1948, 3, 12), sex="female",
            insurance_payer="medicare", insurance_member_id="1EG4-TE5-MK72",
            primary_care_provider_id="PRV-101"),
    Patient(mrn="MRN-002", name="Marcus Holloway", dob=date(1975, 8, 24), sex="male",
            insurance_payer="aetna", insurance_member_id="W123456789",
            primary_care_provider_id="PRV-102"),
    Patient(mrn="MRN-003", name="Priya Raghunathan", dob=date(1989, 1, 30), sex="female",
            insurance_payer="cigna", insurance_member_id="U98765432",
            primary_care_provider_id="PRV-103"),
    Patient(mrn="MRN-004", name="Tomás Aguilar", dob=date(1962, 11, 5), sex="male",
            insurance_payer="bcbs", insurance_member_id="XOH123456789",
            primary_care_provider_id="PRV-101"),
    Patient(mrn="MRN-005", name="Janet Okafor", dob=date(1955, 6, 17), sex="female",
            insurance_payer="medicare", insurance_member_id="2KM9-CD3-LP41"),
    Patient(mrn="MRN-006", name="Daniel Levi", dob=date(1992, 4, 9), sex="male",
            insurance_payer="united", insurance_member_id="987654321",
            primary_care_provider_id="PRV-104"),
    Patient(mrn="MRN-007", name="Hannah Whitfield", dob=date(1980, 12, 21), sex="female",
            insurance_payer="aetna", insurance_member_id="W234567890"),
    Patient(mrn="MRN-008", name="Yuki Tanaka", dob=date(1970, 2, 14), sex="female",
            insurance_payer="cigna", insurance_member_id="U87654321",
            primary_care_provider_id="PRV-105"),
    Patient(mrn="MRN-009", name="Andre Bellingham", dob=date(1958, 9, 3), sex="male",
            insurance_payer="medicaid", insurance_member_id="MCD-998877",
            primary_care_provider_id="PRV-102"),
    Patient(mrn="MRN-010", name="Sofia Almeida", dob=date(1995, 7, 28), sex="female",
            insurance_payer="exchange-bcbs", insurance_member_id="EXC-445566"),
    Patient(mrn="MRN-011", name="Kenji Watanabe", dob=date(1944, 5, 15), sex="male",
            insurance_payer="medicare", insurance_member_id="3RT8-FK9-VQ02"),
    Patient(mrn="MRN-012", name="Amara Diallo", dob=date(1983, 10, 7), sex="female",
            insurance_payer="united", insurance_member_id="876543210",
            primary_care_provider_id="PRV-103"),
    Patient(mrn="MRN-013", name="Leon Park", dob=date(1979, 1, 22), sex="male",
            insurance_payer="aetna", insurance_member_id="W345678901"),
    Patient(mrn="MRN-014", name="Olivia Reyes", dob=date(2001, 6, 11), sex="female",
            insurance_payer="exchange-cigna", insurance_member_id="EXC-778899"),
    Patient(mrn="MRN-015", name="Ravi Bhatt", dob=date(1966, 4, 19), sex="male",
            insurance_payer="bcbs", insurance_member_id="XOH234567890",
            primary_care_provider_id="PRV-101"),
    Patient(mrn="MRN-016", name="Beatrice Cole", dob=date(1951, 8, 2), sex="female",
            insurance_payer="medicare", insurance_member_id="4UV2-GH7-WX13"),
    Patient(mrn="MRN-017", name="Mateo Vargas", dob=date(1988, 12, 6), sex="male",
            insurance_payer="united", insurance_member_id="765432109"),
    Patient(mrn="MRN-018", name="Ngozi Adeyemi", dob=date(1973, 3, 30), sex="female",
            insurance_payer="aetna", insurance_member_id="W456789012",
            primary_care_provider_id="PRV-104"),
    Patient(mrn="MRN-019", name="Christopher Quinn", dob=date(1960, 11, 18), sex="male",
            insurance_payer="medicare", insurance_member_id="5WY1-IJ5-OP86"),
    Patient(mrn="MRN-020", name="Aisha Khan", dob=date(1996, 9, 25), sex="female",
            insurance_payer="cigna", insurance_member_id="U76543210"),
]


def all_patients() -> list[Patient]:
    """Return a copy of the patient list."""
    return list(_PATIENTS)


def search(query: str, limit: int = 10) -> tuple[list[Patient], bool]:
    """Search patients by name, MRN, DOB (YYYY-MM-DD), or insurance member ID.

    Returns (matches, truncated).
    """
    q = query.strip().lower()
    if not q:
        return [], False

    matches: list[Patient] = []
    for p in _PATIENTS:
        if (
            q in p.name.lower()
            or q == p.mrn.lower()
            or q == p.dob.isoformat()
            or q == p.insurance_member_id.lower()
        ):
            matches.append(p)

    truncated = len(matches) > limit
    return matches[:limit], truncated
