"""File-system scanner for the Hype Editor Ingest Engine."""

from __future__ import annotations

from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from ai_e.domain import MediaAsset, MediaCategory
from ai_e.ingest.manifest import (
    IngestFinding,
    ProjectManifest,
    missing_standard_folder_findings,
)

VIDEO_EXTENSIONS = {
    ".3gp",
    ".avi",
    ".m4v",
    ".mkv",
    ".mov",
    ".mp4",
    ".mpeg",
    ".mpg",
    ".mxf",
    ".r3d",
}

AUDIO_EXTENSIONS = {
    ".aac",
    ".aif",
    ".aiff",
    ".flac",
    ".m4a",
    ".mp3",
    ".ogg",
    ".wav",
}

GRAPHIC_EXTENSIONS = {
    ".ai",
    ".bmp",
    ".eps",
    ".gif",
    ".jpeg",
    ".jpg",
    ".pdf",
    ".png",
    ".psd",
    ".svg",
    ".tif",
    ".tiff",
}

EXPORT_EXTENSIONS = {
    ".edl",
    ".fcpxml",
    ".otio",
    ".prproj",
    ".xml",
}

IGNORED_DIRECTORIES = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}


class IngestScanner:
    """Discover and categorise project media into a deterministic manifest."""

    def scan(self, project_root: Path | str) -> ProjectManifest:
        """Scan a project root and return a media manifest."""

        root = Path(project_root).expanduser().resolve()
        if not root.exists():
            raise FileNotFoundError(f"Project root does not exist: {root}")
        if not root.is_dir():
            raise NotADirectoryError(f"Project root is not a directory: {root}")

        assets: list[MediaAsset] = []
        findings: list[IngestFinding] = list(missing_standard_folder_findings(root))

        for file_path in self._iter_files(root):
            category = self._categorise(root, file_path)
            if category is MediaCategory.OTHER:
                continue
            assets.append(
                MediaAsset.from_file(
                    project_root=root,
                    file_path=file_path,
                    category=category,
                    metadata={"source": "ingest_scanner"},
                )
            )

        assets.sort(key=lambda asset: asset.relative_path.as_posix().lower())

        if not assets:
            findings.append(
                IngestFinding(
                    code="NO_MEDIA_FOUND",
                    message="No supported media files were discovered during ingest.",
                )
            )

        return ProjectManifest(
            project_id=uuid5(NAMESPACE_URL, root.as_posix()),
            project_root=root,
            assets=tuple(assets),
            findings=tuple(findings),
            metadata={"scanner": self.__class__.__name__},
        )

    def _iter_files(self, root: Path) -> tuple[Path, ...]:
        discovered: list[Path] = []
        for path in root.rglob("*"):
            if any(part in IGNORED_DIRECTORIES for part in path.parts):
                continue
            if path.is_file():
                discovered.append(path)
        return tuple(discovered)

    def _categorise(self, root: Path, file_path: Path) -> MediaCategory:
        extension = file_path.suffix.lower()
        top_level_folder = self._top_level_folder(root, file_path)

        if top_level_folder == "01_FOOTAGE":
            return MediaCategory.FOOTAGE if extension in VIDEO_EXTENSIONS else MediaCategory.OTHER
        if top_level_folder == "02_AUDIO":
            return MediaCategory.AUDIO if extension in AUDIO_EXTENSIONS else MediaCategory.OTHER
        if top_level_folder == "03_GRAPHICS":
            return MediaCategory.GRAPHICS if extension in GRAPHIC_EXTENSIONS else MediaCategory.OTHER
        if top_level_folder == "04_MUSIC":
            return MediaCategory.MUSIC if extension in AUDIO_EXTENSIONS else MediaCategory.OTHER
        if top_level_folder == "05_EXPORTS":
            return MediaCategory.EXPORTS if extension in EXPORT_EXTENSIONS else MediaCategory.OTHER

        if extension in VIDEO_EXTENSIONS:
            return MediaCategory.FOOTAGE
        if extension in AUDIO_EXTENSIONS:
            return MediaCategory.AUDIO
        if extension in GRAPHIC_EXTENSIONS:
            return MediaCategory.GRAPHICS
        if extension in EXPORT_EXTENSIONS:
            return MediaCategory.EXPORTS
        return MediaCategory.OTHER

    def _top_level_folder(self, root: Path, file_path: Path) -> str | None:
        relative = file_path.relative_to(root)
        return relative.parts[0] if relative.parts else None
