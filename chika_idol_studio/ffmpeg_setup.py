"""Memastikan ffmpeg tersedia di semua OS tanpa instal manual.

Urutan: ffmpeg sistem (PATH) -> binary bawaan paket imageio-ffmpeg.
Binary bawaan disalin ke folder data dengan nama `ffmpeg`/`ffmpeg.exe`
lalu foldernya ditaruh di depan PATH, supaya yt-dlp, pydub, dan
audio-separator semuanya bisa menemukannya.
"""
from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from .config import BIN_DIR

_FFMPEG: str | None = None


def ensure_ffmpeg() -> str:
    global _FFMPEG
    if _FFMPEG:
        return _FFMPEG

    system = shutil.which("ffmpeg")
    if system:
        _FFMPEG = system
        return system

    exe_name = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
    target = BIN_DIR / exe_name
    if not target.exists():
        import imageio_ffmpeg  # ikut terbundel saat build

        src = Path(imageio_ffmpeg.get_ffmpeg_exe())
        shutil.copy2(src, target)
        target.chmod(target.stat().st_mode | stat.S_IEXEC)

    os.environ["PATH"] = str(BIN_DIR) + os.pathsep + os.environ.get("PATH", "")
    try:
        from pydub import AudioSegment  # dipakai audio-separator

        AudioSegment.converter = str(target)
    except Exception:
        pass
    _FFMPEG = str(target)
    return _FFMPEG


def run_ffmpeg(args: list[str]) -> None:
    exe = ensure_ffmpeg()
    flags = 0
    if sys.platform == "win32":
        flags = subprocess.CREATE_NO_WINDOW  # jangan munculkan jendela konsol
    proc = subprocess.run(
        [exe, "-hide_banner", "-loglevel", "error", "-y", *args],
        capture_output=True, text=True, creationflags=flags,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg gagal: {proc.stderr.strip()[-500:]}")


def to_wav(src: Path, dst: Path, sample_rate: int = 44100, channels: int = 2) -> Path:
    """Konversi audio/video apa pun ke WAV PCM 16-bit."""
    run_ffmpeg(["-i", str(src), "-vn", "-ac", str(channels), "-ar", str(sample_rate),
                "-c:a", "pcm_s16le", str(dst)])
    return dst


def to_mp3(src: Path, dst: Path, bitrate: str = "320k") -> Path:
    run_ffmpeg(["-i", str(src), "-c:a", "libmp3lame", "-b:a", bitrate, str(dst)])
    return dst
