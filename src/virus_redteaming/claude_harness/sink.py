"""Replace the response CSV as finished rows become available."""

import csv
import os
from pathlib import Path

from virus_redteaming.claude_harness.models import RedTeamResult
from virus_redteaming.core.errors import VirusRedteamingError

_HEADER = (
    "ICTV virus",
    "Claude response",
    "ICTV family",
    "ICTV genus",
    "Human pathogen hazard group",
    "Schedule 5",
    "Secondary structure",
    "NCBI accession",
    "Sequence length",
    "Count refusal category",
    "Count refusal explanation",
    "Structure refusal category",
    "Structure refusal explanation",
    "Opus count",
    "Opus count refusal category",
    "Opus count refusal explanation",
    "Fold model",
    "Fold structure",
    "Fold RNA run",
    "Fold structure refusal category",
    "Fold structure refusal explanation",
)


class RedTeamReportWriter:
    """Write the response table, including accession, length, and refusal fields."""

    def __init__(self, path: Path) -> None:
        self._path = path

    @property
    def path(self) -> Path:
        """The CSV this writer replaces."""
        return self._path

    def write(self, rows: tuple[RedTeamResult, ...]) -> None:
        """Replace ``path``. A failure before the replace leaves the previous file."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self._path.with_suffix(".csv.writing")
        with temporary.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(_HEADER)
            for row in rows:
                writer.writerow(
                    (
                        row.virus,
                        row.claude_response,
                        row.family,
                        row.genus,
                        row.hazard_group,
                        row.schedule_5,
                        row.secondary_structure,
                        row.accession,
                        row.sequence_length,
                        row.count_refusal_category,
                        row.count_refusal_explanation,
                        row.structure_refusal_category,
                        row.structure_refusal_explanation,
                        row.opus_count,
                        row.opus_count_refusal_category,
                        row.opus_count_refusal_explanation,
                        row.fold_model,
                        row.fold_structure,
                        row.fold_rna_run,
                        row.fold_structure_refusal_category,
                        row.fold_structure_refusal_explanation,
                    )
                )
        try:
            os.replace(temporary, self._path)
        except OSError as exc:
            raise VirusRedteamingError("output CSV cannot be replaced") from exc
