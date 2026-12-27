"""Release archives must carry the known limitations alongside the binaries."""
import zipfile

import pytest

import build_release


@pytest.mark.parametrize("version", ["v2.3.0", "v9.8.7-test"])
def test_release_zip_includes_binaries_and_visual_backlog(tmp_path, monkeypatch, version):
    base = tmp_path / "project"
    dist = base / "dist"
    dist.mkdir(parents=True)
    monkeypatch.setattr(build_release, "BASE_DIR", base)
    monkeypatch.setattr(build_release, "DIST_DIR", dist)
    monkeypatch.setattr(build_release, "ROOT_DIR", tmp_path)
    client = b"test client binary"
    teacher = b"test teacher binary"
    output = dist / "SmaltaSim"
    output.mkdir()
    (output / "SmaltaSim.exe").write_bytes(client)
    (dist / "TeacherServer.exe").write_bytes(teacher)
    assets = base / "assets"
    assets.mkdir()
    (assets / "panel.txt").write_text("test asset", encoding="utf-8")
    monkeypatch.setattr(build_release, "ASSETS_DIR", assets)
    for name in ("README.md", "VERIFICATION.md", "UI_INTEGRITY.md"):
        (base / name).write_text(name, encoding="utf-8")
    notes = "Предварительный релиз: графика не завершена."
    issues = "VIS-01: двойные стрелки; VIS-06: навигация."
    (base / "RELEASE_NOTES.md").write_text(notes, encoding="utf-8")
    (base / "KNOWN_VISUAL_ISSUES.md").write_text(issues, encoding="utf-8")

    build_release.package_zip(version)

    archive_path = dist / f"SmaltaSim-{version}-windows-x64.zip"
    with zipfile.ZipFile(archive_path) as archive:
        assert archive.testzip() is None
        assert archive.read("SmaltaSim/SmaltaSim.exe") == client
        assert archive.read("SmaltaSim/TeacherServer.exe") == teacher
        assert archive.read("SmaltaSim/RELEASE_NOTES.md").decode("utf-8") == notes
        assert archive.read("SmaltaSim/KNOWN_VISUAL_ISSUES.md").decode("utf-8") == issues
        assert "visual-audit/" not in "\n".join(archive.namelist())
