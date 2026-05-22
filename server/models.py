"""Pydantic models for tool inputs and outputs.

Every tool has an input model and an output model, so the JSON schema in the MCP
tool definition is generated automatically from these classes.
"""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


# --- search_patients ---

class SearchPatientsInput(BaseModel):
    query: str = Field(
        ...,
        description="Search by name, MRN, date of birth (YYYY-MM-DD), or insurance member ID",
        min_length=1,
        max_length=200,
    )
    limit: int = Field(
        default=10,
        ge=1,
        le=50,
        description="Maximum number of patients to return",
    )


class Patient(BaseModel):
    mrn: str = Field(..., description="Medical record number")
    name: str
    dob: date
    sex: Literal["male", "female", "other", "unknown"]
    insurance_payer: str
    insurance_member_id: str
    primary_care_provider_id: str | None = None


class SearchPatientsOutput(BaseModel):
    patients: list[Patient]
    truncated: bool = Field(
        default=False,
        description="True if results were truncated by the limit",
    )


# --- lookup_clinical_guideline ---

class LookupGuidelineInput(BaseModel):
    condition: str = Field(
        ...,
        description="Clinical condition or procedure (e.g. 'colorectal cancer screening')",
        min_length=2,
        max_length=200,
    )
    patient_age: int | None = Field(
        default=None,
        ge=0,
        le=120,
        description="If provided, filter guidelines applicable to this age",
    )


class Guideline(BaseModel):
    id: str
    title: str
    source: str = Field(..., description="USPSTF, ACG, AHA, etc")
    recommendation: str
    grade: str | None = Field(
        default=None,
        description="Strength of recommendation (A, B, C, D, I) per USPSTF or equivalent",
    )
    age_range: tuple[int, int] | None = None
    last_updated: date


class LookupGuidelineOutput(BaseModel):
    guidelines: list[Guideline]
    disclaimer: str = Field(
        default="Clinical guidelines are summaries for decision support. "
        "Final clinical decisions remain with the licensed provider.",
    )


# --- check_drug_interactions ---

class CheckInteractionsInput(BaseModel):
    medications: list[str] = Field(
        ...,
        description="List of medication names (generic or brand)",
        min_length=2,
        max_length=20,
    )


class Interaction(BaseModel):
    drug_a: str
    drug_b: str
    severity: Literal["minor", "moderate", "major", "contraindicated"]
    mechanism: str
    recommendation: str


class CheckInteractionsOutput(BaseModel):
    interactions: list[Interaction]
    checked_count: int = Field(
        ...,
        description="Number of drug pairs checked",
    )


# --- lookup_payer_requirements ---

class LookupPayerInput(BaseModel):
    payer: str = Field(..., description="Payer name (e.g. 'aetna', 'cigna', 'bcbs')")
    procedure_code: str = Field(
        ...,
        description="CPT or HCPCS code for the procedure",
        pattern=r"^[A-Z0-9]{4,7}$",
    )
    plan_type: Literal["commercial", "medicare", "medicaid", "exchange"] = "commercial"


class PayerRequirement(BaseModel):
    payer: str
    procedure_code: str
    plan_type: str
    prior_auth_required: bool
    documentation_required: list[str]
    typical_turnaround_days: int
    notes: str | None = None


class LookupPayerOutput(BaseModel):
    requirement: PayerRequirement | None
    found: bool


# --- find_code ---

class FindCodeInput(BaseModel):
    query: str = Field(
        ...,
        description="Either a description to search ('type 2 diabetes') or a code to translate ('E11.9')",
        min_length=1,
        max_length=200,
    )
    code_system: Literal["icd10", "cpt", "auto"] = Field(
        default="auto",
        description="Which code system to search. Auto detects by query shape.",
    )
    limit: int = Field(default=10, ge=1, le=50)


class CodeMatch(BaseModel):
    code: str
    description: str
    system: Literal["icd10", "cpt"]


class FindCodeOutput(BaseModel):
    matches: list[CodeMatch]
