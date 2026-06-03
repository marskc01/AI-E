"""Core domain models for autonomous post-production workflows.

These models are intentionally editorial rather than implementation-specific. They
represent concepts that must survive across ingest, transcription, story, edit,
project, style, and export systems.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any
from uuid import NAMESPACE_URL, UUID, uuid5


class MediaCategory(StrEnum):
    """Professional media buckets used throughout Hype Editor."""

    FOOTAGE = "footage"
    AUDIO = "audio"
    GRAPHICS = "graphics"
    MUSIC = "music"
    EXPORTS = "exports"
    OTHER = "other"


class SequenceStage(StrEnum):
    """Canonical editorial stages for generated post-production timelines."""

    SYNC = "00_SYNC"
    SELECTS = "01_SELECTS"
    ASSEMBLY = "02_ASSEMBLY"
    ROUGH_CUT_V1 = "03_ROUGHCUT_V1"
    FINE_CUT_V1 = "04_FINECUT_V1"
    FINAL_V0_1 = "05_FINAL_V0.1"


STANDARD_PROJECT_FOLDERS: tuple[str, ...] = (
    "01_FOOTAGE",
    "02_AUDIO",
    "03_GRAPHICS",
    "04_MUSIC",
    "05_EXPORTS",
)

STANDARD_SEQUENCE_STAGES: tuple[SequenceStage, ...] = tuple(SequenceStage)


@dataclass(frozen=True, slots=True)
class TimeRange:
    """A source or timeline range expressed in seconds."""

    start_seconds: float
    end_seconds: float

    def __post_init__(self) -> None:
        if self.start_seconds < 0:
            raise ValueError("start_seconds must be non-negative")
        if self.end_seconds < self.start_seconds:
            raise ValueError("end_seconds must be greater than or equal to start_seconds")

    @property
    def duration_seconds(self) -> float:
        """Return the duration of the range in seconds."""

        return self.end_seconds - self.start_seconds


@dataclass(frozen=True, slots=True)
class MediaAsset:
    """A stable reference to a source file discovered during ingest."""

    asset_id: UUID
    relative_path: Path
    category: MediaCategory
    extension: str
    size_bytes: int
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_file(
        cls,
        *,
        project_root: Path,
        file_path: Path,
        category: MediaCategory,
        metadata: dict[str, Any] | None = None,
    ) -> "MediaAsset":
        """Create a stable media asset from a file path."""

        relative_path = file_path.relative_to(project_root)
        normalized_identity = relative_path.as_posix().lower()
        return cls(
            asset_id=uuid5(NAMESPACE_URL, normalized_identity),
            relative_path=relative_path,
            category=category,
            extension=file_path.suffix.lower(),
            size_bytes=file_path.stat().st_size,
            metadata=metadata or {},
        )


@dataclass(frozen=True, slots=True)
class Speaker:
    """A person or voice identity found by the transcription engine."""

    speaker_id: UUID
    label: str
    confidence: float | None = None


@dataclass(frozen=True, slots=True)
class TranscriptSegment:
    """A timecoded transcript segment that can drive story and edit decisions."""

    asset_id: UUID
    range: TimeRange
    text: str
    speaker_id: UUID | None = None
    confidence: float | None = None


@dataclass(frozen=True, slots=True)
class Select:
    """A chosen source moment with a reason and editorial score."""

    asset_id: UUID
    source_range: TimeRange
    reason: str
    score: float
    tags: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class EditDecision:
    """A traceable timeline placement created by the Edit Engine."""

    asset_id: UUID
    source_range: TimeRange
    timeline_range: TimeRange
    rationale: str


@dataclass(frozen=True, slots=True)
class Sequence:
    """A professional editorial sequence composed of edit decisions."""

    stage: SequenceStage
    decisions: tuple[EditDecision, ...] = ()


@dataclass(frozen=True, slots=True)
class Project:
    """A post-production project and its generated editorial artefacts."""

    project_id: UUID
    root: Path
    assets: tuple[MediaAsset, ...] = ()
    sequences: tuple[Sequence, ...] = ()
