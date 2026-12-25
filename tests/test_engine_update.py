"""yt-dlp ile YouTube çözücüsünün (yt-dlp-ejs) birlikte güncellenmesi."""

from __future__ import annotations

import zipfile

import pytest

from core import ytdlp_updater as up

_INFO = "yt_dlp/extractor/youtube/jsc/_builtin/vendor/_info.py"


def _package(root, version, solver, ejs=None):
    files = {"yt_dlp/__init__.py": "", "yt_dlp/version.py": f"__version__ = '{version}'\n", _INFO: f"VERSION = '{solver}'\n"}
    if ejs:
        files["yt_dlp_ejs/__init__.py"] = ""
        files["yt_dlp_ejs/_version.py"] = f"__version__ = version = '{ejs}'\n"
    for name, text in files.items():
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


@pytest.fixture
def engine(tmp_path, monkeypatch):
    monkeypatch.setattr(up, "DATA_DIR", tmp_path)
    monkeypatch.setattr(up, "PKG_DIR", tmp_path / "ytdlp_pkg")
    monkeypatch.setattr(up, "_STAMP_FILE", tmp_path / "stamp.txt")
    monkeypatch.setattr(up, "_last_attempt", 0.0)
    monkeypatch.setattr(up, "_dist_version", lambda n: {"yt-dlp": "2026.11.23", "yt-dlp-ejs": "0.8.0"}[n])
    return tmp_path


def test_override_without_matching_solver_is_rejected(engine):
    # v1.2.1: yalnızca yt-dlp güncelleniyor, gömülü eski çözücü reddediliyordu.
    _package(up.PKG_DIR, "2026.12.12", "0.9.0")
    assert up.override_problem() == "solver"
    assert up.usable_override_version() == ""


def test_override_with_matching_solver_is_used(engine):
    _package(up.PKG_DIR, "2026.12.12", "0.9.0", ejs="0.9.0")
    assert up.override_problem() == ""
    assert up.usable_override_version() == "2026.12.12"


def test_override_older_than_bundled_is_ignored(engine):
    _package(up.PKG_DIR, "2026.10.1", "0.8.0")
    assert up.override_problem() == "stale"


def test_broken_override_is_repaired_without_waiting_a_day(engine, monkeypatch):
    up._write_stamp()
    monkeypatch.setattr(up, "install_latest", lambda: (True, "x", "ok"))
    assert up.run_in_background() is False
    _package(up.PKG_DIR, "2026.12.12", "0.9.0")
    assert up.run_in_background() is True


def test_install_brings_the_solver_ytdlp_asks_for(engine, monkeypatch):
    main_whl, ejs_whl = engine / "main.whl", engine / "ejs_src.whl"
    with zipfile.ZipFile(main_whl, "w") as zf:
        zf.writestr("yt_dlp/__init__.py", "")
        zf.writestr("yt_dlp/version.py", "__version__ = '2026.12.12'\n")
        zf.writestr(_INFO, "VERSION = '0.9.0'\n")
        zf.writestr("yt_dlp-2026.12.12.dist-info/METADATA", "Name: yt-dlp\nRequires-Dist: yt-dlp-ejs==0.9.0; extra == 'default'\n")
    with zipfile.ZipFile(ejs_whl, "w") as zf:
        zf.writestr("yt_dlp_ejs/__init__.py", "")
        zf.writestr("yt_dlp_ejs/_version.py", "__version__ = version = '0.9.0'\n")
    asked: list[str] = []
    monkeypatch.setattr(up, "running_version", lambda: "2026.11.23")
    monkeypatch.setattr(up, "fetch_latest_release", lambda: ("2026.12.12", "main", "h"))
    monkeypatch.setattr(up, "_fetch_solver_wheel", lambda v: (asked.append(v), ("ejs", "h"))[1])
    monkeypatch.setattr(
        up, "_download_wheel", lambda url, sha, dest: dest.write_bytes((main_whl if url == "main" else ejs_whl).read_bytes())
    )
    installed, version, _ = up.install_latest()
    assert installed and version == "2026.12.12" and asked == ["0.9.0"]
    assert up.override_problem() == ""
