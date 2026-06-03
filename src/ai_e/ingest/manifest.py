"""Manifest structures produced by the Ingest Engine."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from uuid import NAMESPACE_URL, UUID, uuid5

from ai_e.domain import MediaAsset, MediaCategory, STANDARD_PROJECT_FOLDERS


@dataclass(frozen=True, slots=True)
class IngestFinding:
    """A validation finding emitted during project ingest."""

    code: str
    message: str
    severity: str = "warning"
    path: Path | None = None


@dataclass(frozen=True, slots=True)
class ProjectManifest:
    """A deterministic inventory of source media and project readiness."""

    project_id: UUID
    project_root: Path
    assets: tuple[MediaAsset, ...]
    findings: tuple[IngestFinding, ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def assets_by_category(self) -> dict[MediaCategory, tuple[MediaAsset, ...]]:
        """Group assets by professional media category."""

        grouped: dict[MediaCategory, list[MediaAsset]] = {
            category: [] for category in MediaCategory
        }
        for asset in self.assets:
            grouped[asset.category].append(asset)
        return {category: tuple(assets) for category, assets in grouped.items()}

    @classmethod
    def empty(cls, project_root: Path) -> "ProjectManifest":
        """Create an empty manifest for a project root."""

        return cls(
            project_id=uuid5(NAMESPACE_URL, project_root.resolve().as_posix()),
            project_root=project_root,
            assets=(),
            findings=(
                IngestFinding(
                    code="NO_MEDIA_FOUND",
                    message="No supported media files were discovered during ingest.",
                ),
            ),
        )


def missing_standard_folder_findings(project_root: Path) -> tuple[IngestFinding, ...]:
    """Return validation findings for missing professional project folders."""

    findings: list[IngestFinding] = []
    for folder_name in STANDARD_PROJECT_FOLDERS:
        folder_path = project_root / folder_name
        if not folder_path.exists():
            findings.append(
                IngestFinding(
                    code="MISSING_STANDARD_FOLDER",
                    message=f"Expected standard project folder '{folder_name}'.",
                    path=folder_path,
                )
            )
    return tuple(findings)
