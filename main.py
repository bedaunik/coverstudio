"""Titik masuk aplikasi. Jalankan: python main.py

`CoverStudio.exe --selftest` memeriksa semua komponen tanpa membuka jendela
(dipakai GitHub Actions untuk memastikan hasil build tidak rusak).
"""
import multiprocessing
import sys


def selftest() -> int:
    import os
    import traceback

    # .exe tanpa konsol tidak punya stdout: tulis hasil ke file di sebelah .exe
    log_path = os.path.join(os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__)), "selftest.log")
    log = open(log_path, "w", encoding="utf-8")
    sys.stdout = sys.stderr = log

    checks = []

    def check(name, fn):
        try:
            info = fn()
            checks.append((name, True, info or ""))
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            checks.append((name, False, repr(e)))

    def _sep():
        from audio_separator.separator import Separator  # noqa: F401
        import onnxruntime
        import torch
        return f"torch {torch.__version__}, onnxruntime {onnxruntime.__version__}"

    def _whisper():
        import ctranslate2
        import faster_whisper
        from faster_whisper.vad import get_vad_model  # model VAD bawaan harus ikut terbundel
        get_vad_model()
        return f"faster-whisper {faster_whisper.__version__}, ctranslate2 {ctranslate2.__version__}"

    def _romaji():
        from cover_studio import aligner, romaji
        r = romaji.line_to_romaji("君の笑顔が好きだよ")
        assert r == "kimi no egao ga suki da yo", r
        assert aligner.to_reading("君の") == "きみの"
        return f"{romaji.engine_name()}: {r}"

    def _ffmpeg():
        import tempfile
        from pathlib import Path
        from cover_studio.ffmpeg_setup import ensure_ffmpeg, run_ffmpeg
        out = Path(tempfile.mkdtemp()) / "t.wav"
        run_ffmpeg(["-f", "lavfi", "-i", "sine=duration=1", str(out)])
        assert out.stat().st_size > 1000
        return ensure_ffmpeg()

    def _ytdlp():
        from cover_studio.downloader import current_ytdlp_version
        return current_ytdlp_version()

    def _ui():
        import flet  # noqa: F401
        from cover_studio import ui  # noqa: F401
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        font = os.path.join(base, "assets", "fonts", "NotoSansJP-Regular.ttf")
        assert os.path.getsize(font) > 1_000_000, "font Jepang tidak ikut terbundel"
        return "ok, font Jepang ada"

    for name, fn in [("pemisah vokal", _sep), ("whisper", _whisper), ("romaji", _romaji),
                     ("ffmpeg", _ffmpeg), ("yt-dlp", _ytdlp), ("ui", _ui)]:
        check(name, fn)

    for name, ok, info in checks:
        print(f"[{'OK' if ok else 'GAGAL'}] {name}: {info}")
    log.flush()
    return 0 if all(ok for _, ok, _ in checks) else 1


if __name__ == "__main__":
    multiprocessing.freeze_support()  # wajib untuk PyInstaller di Windows
    if "--selftest" in sys.argv:
        sys.exit(selftest())

    import os

    import flet as ft

    from cover_studio.ui import main

    # folder assets (font Jepang); saat dibuild PyInstaller ada di sys._MEIPASS
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    ft.run(main, assets_dir=os.path.join(base, "assets"))
