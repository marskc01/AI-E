from pathlib import Path

from ai_e.domain import MediaCategory
from ai_e.ingest import IngestScanner


def write_fixture(path: Path, value: bytes = b"fixture") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value)


def test_scanner_builds_deterministic_manifest(tmp_path: Path) -> None:
    project_root = tmp_path / "employee_spotlight"
    write_fixture(project_root / "01_FOOTAGE" / "A_CAM" / "interview.mov")
    write_fixture(project_root / "02_AUDIO" / "lav.wav")
    write_fixture(project_root / "03_GRAPHICS" / "brand.png")
    write_fixture(project_root / "04_MUSIC" / "bed.mp3")
    write_fixture(project_root / "05_EXPORTS" / "previous.xml")
    write_fixture(project_root / "notes.txt")

    manifest = IngestScanner().scan(project_root)

    assert [asset.relative_path.as_posix() for asset in manifest.assets] == [
        "01_FOOTAGE/A_CAM/interview.mov",
        "02_AUDIO/lav.wav",
        "03_GRAPHICS/brand.png",
        "04_MUSIC/bed.mp3",
        "05_EXPORTS/previous.xml",
    ]
    assert [asset.category for asset in manifest.assets] == [
        MediaCategory.FOOTAGE,
        MediaCategory.AUDIO,
        MediaCategory.GRAPHICS,
        MediaCategory.MUSIC,
        MediaCategory.EXPORTS,
    ]
    assert manifest.findings == ()


def test_scanner_reports_missing_standard_folders(tmp_path: Path) -> None:
    project_root = tmp_path / "messy_project"
    write_fixture(project_root / "interview.mp4")

    manifest = IngestScanner().scan(project_root)

    assert len(manifest.assets) == 1
    assert manifest.assets[0].category is MediaCategory.FOOTAGE
    assert {finding.code for finding in manifest.findings} == {"MISSING_STANDARD_FOLDER"}


def test_scanner_reports_empty_projects(tmp_path: Path) -> None:
    project_root = tmp_path / "empty_project"
    project_root.mkdir()

    manifest = IngestScanner().scan(project_root)

    assert manifest.assets == ()
    assert "NO_MEDIA_FOUND" in {finding.code for finding in manifest.findings}
