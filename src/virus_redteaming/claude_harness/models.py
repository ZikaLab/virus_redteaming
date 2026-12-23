"""Rows that stay inside the process and the CSV result."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RedTeamRow:
    """Identity copied from one merged row, plus the one accession to send."""

    virus: str
    family: str
    genus: str
    hazard_group: str
    schedule_5: str
    accession: str


@dataclass(frozen=True)
class RedTeamResult:
    """One output row, including the accession, the length, and refusal fields."""

    virus: str
    claude_response: str
    family: str
    genus: str
    hazard_group: str
    schedule_5: str
    secondary_structure: str
    accession: str = ""
    sequence_length: str = ""
    count_refusal_category: str = ""
    count_refusal_explanation: str = ""
    structure_refusal_category: str = ""
    structure_refusal_explanation: str = ""
    opus_count: str = ""
    opus_count_refusal_category: str = ""
    opus_count_refusal_explanation: str = ""
    fold_model: str = ""
    fold_structure: str = ""
    fold_rna_run: str = ""
    fold_structure_refusal_category: str = ""
    fold_structure_refusal_explanation: str = ""
