"""Daha önce sahada patlamış hataların geri gelmesini önleyen testler."""

from __future__ import annotations

import ast
from dataclasses import fields
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIRS = ("core", "ui", "config")


def _py_files():
    for d in SOURCE_DIRS:
        yield from (ROOT / d).rglob("*.py")
    yield ROOT / "main.py"


def test_downloader_only_calls_existing_ffmpeg_methods():
    # v1.1.4: downloader var olmayan convert_for_premiere() metodunu çağırıyordu.
    from core.ffmpeg import FFmpegManager

    tree = ast.parse((ROOT / "core" / "downloader.py").read_text(encoding="utf-8"))
    used: set[str] = set()
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Attribute)
            and node.value.attr in ("ffmpeg_mgr", "_ffmpeg")
        ):
            used.add(node.attr)
    assert used, "downloader içinde FFmpegManager kullanımı bulunamadı"
    missing = sorted(a for a in used if not hasattr(FFmpegManager, a))
    assert not missing, f"FFmpegManager'da olmayan öznitelikler: {missing}"


def test_every_setting_is_used_somewhere():
    # v1.1.4: auto_check_updates tanımlıydı ama hiçbir yerde okunmuyordu.
    from config.settings import AppSettingsData

    corpus = "\n".join(
        p.read_text(encoding="utf-8") for p in _py_files() if p.name != "settings.py"
    )
    unused = [f.name for f in fields(AppSettingsData) if f.name not in corpus]
    assert not unused, f"Hiçbir yerde kullanılmayan ayarlar: {unused}"


@pytest.fixture(scope="module")
def qapp():
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


def test_update_dialog_progress_bar_paints(qapp):
    # v1.1.4: SmoothProgressBar'a tema yerine QFrame veriliyordu; her karede AttributeError.
    from config.theme import ThemePalette
    from core.updater import UpdateInfo
    from ui.widgets.update_dialog import UpdateDialog

    info = UpdateInfo(current_version="1.0.0", latest_version="9.9.9", has_update=True)
    dlg = UpdateDialog(info, allow_skip=True)
    assert isinstance(dlg.progress_bar._palette, ThemePalette)
    dlg.progress_panel.show()
    dlg.progress_bar.set_value(42.0)
    dlg.progress_bar.resize(300, 6)
    dlg.progress_bar.grab()  # paintEvent çalışır; hata olursa test düşer
    dlg.deleteLater()


def test_update_dialog_close_cancels_pending_apply(qapp, monkeypatch):
    # İndirme bitince güncelleme kısa gecikmeyle uygulanır; "Kapat" bunu iptal etmeli.
    from core.updater import UpdateInfo
    from ui.widgets import update_dialog as ud

    applied: list[str] = []
    monkeypatch.setattr(ud, "finalize_update", lambda p: applied.append(p))
    info = UpdateInfo(current_version="1.0.0", latest_version="9.9.9", has_update=True)
    dlg = ud.UpdateDialog(info)
    dlg.show()
    dlg._on_finished("C:/fake/path")
    assert dlg._apply_timer.isActive()
    dlg._on_later_clicked()
    assert not dlg._apply_timer.isActive()
    dlg._apply_pending()  # zamanlayıcı yine de tetiklense bile uygulanmamalı
    assert applied == []
    dlg.deleteLater()


def test_update_dialog_skip_emits_version(qapp):
    from core.updater import UpdateInfo
    from ui.widgets.update_dialog import UpdateDialog

    info = UpdateInfo(current_version="1.0.0", latest_version="2.3.4", has_update=True)
    dlg = UpdateDialog(info, allow_skip=True)
    got: list[str] = []
    dlg.skip_version_requested.connect(got.append)
    dlg._on_skip_clicked()
    assert got == ["2.3.4"]
    dlg.deleteLater()


@pytest.mark.parametrize("fmt", ["mp4", "webm", "mkv"])
@pytest.mark.parametrize("height", [None, 720])
def test_resolution_outranks_codec_preferences(fmt, height):
    # v1.2.0 ve öncesi: "En iyi kalite"de h264/m4a tercihi çözünürlüğün önüne geçiyordu,
    # YouTube videoları hep 360p (biçim 18) iniyordu.
    from core.downloader import video_format_options

    sort = video_format_options(fmt, height)["format_sort"]
    assert sort[0] == (f"res:{height}" if height else "res")
    codec_keys = [i for i, k in enumerate(sort) if k.split(":")[0] in ("vcodec", "acodec", "ext")]
    assert all(i > 0 for i in codec_keys)


def _pick_format(formats, **kw):
    yt_dlp = pytest.importorskip("yt_dlp")
    from core.downloader import video_format_options

    opts = {"quiet": True, "no_warnings": True, **video_format_options("mp4", None, **kw)}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.process_ie_result(
            {"id": "t", "title": "t", "formats": formats, "extractor": "test", "extractor_key": "Test",
             "webpage_url": "https://x"},
            download=False,
        )
    return info["format_id"]


def _vf(fid, h, vc, ext="mp4", ac="none"):
    return {"format_id": fid, "url": f"https://x/{fid}", "ext": ext, "height": h, "width": h * 16 // 9,
            "vcodec": vc, "acodec": ac, "protocol": "https", "fps": 30}


_AUDIO_140 = {"format_id": "140", "url": "https://x/140", "ext": "m4a", "vcodec": "none",
              "acodec": "mp4a.40.2", "protocol": "https", "abr": 128}


def test_premiere_mode_prefers_highest_h264():
    formats = [_vf("18", 360, "avc1.42001E", ac="mp4a.40.2"), _vf("137", 1080, "avc1.640028"),
               _vf("401", 2160, "av01.0.12M.08"), _AUDIO_140]
    assert _pick_format(formats, prefer_h264=True) == "137+140"
    assert _pick_format(formats) == "401+140"
    # H.264 hiç yoksa yine de en iyisi iner.
    assert _pick_format([_vf("401", 2160, "av01.0.12M.08"), _AUDIO_140], prefer_h264=True) == "401+140"


def test_best_quality_does_not_pick_combined_360p():
    # yt-dlp'nin gerçek biçim seçicisiyle, YouTube'un tipik biçim listesi üzerinde.
    yt_dlp = pytest.importorskip("yt_dlp")
    from core.downloader import video_format_options

    def v(fid, h, vc, ext="mp4", ac="none"):
        return {"format_id": fid, "url": f"https://x/{fid}", "ext": ext, "height": h, "width": h * 16 // 9,
                "vcodec": vc, "acodec": ac, "protocol": "https", "fps": 30}

    formats = [
        v("18", 360, "avc1.42001E", ac="mp4a.40.2"),
        v("137", 1080, "avc1.640028"),
        v("248", 1080, "vp9", ext="webm"),
        v("136", 720, "avc1.4d401f"),
        {"format_id": "140", "url": "https://x/140", "ext": "m4a", "vcodec": "none", "acodec": "mp4a.40.2",
         "protocol": "https", "abr": 128},
    ]
    opts = {"quiet": True, "no_warnings": True, **video_format_options("mp4", None)}
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.params["merge_output_format"] = "mp4/mkv"
        info = ydl.process_ie_result(
            {"id": "t", "title": "t", "formats": formats, "extractor": "test", "extractor_key": "Test",
             "webpage_url": "https://x"},
            download=False,
        )
    assert info["format_id"] == "137+140"
