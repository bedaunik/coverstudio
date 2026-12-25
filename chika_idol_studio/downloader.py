"""Mengambil audio dari link YouTube (atau situs lain yang didukung yt-dlp).

yt-dlp harus sering diperbarui karena YouTube rutin berubah. Aplikasi yang
sudah dibuild tidak bisa meng-update paket Python di dalamnya, jadi:
- tombol "Update yt-dlp" mengunduh binary resmi terbaru ke folder data;
- kalau binary itu ada, binary itulah yang dipakai;
- kalau tidak ada, dipakai modul yt_dlp yang ikut terbundel.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Callable

from .config import BIN_DIR
from .ffmpeg_setup import ensure_ffmpeg

ProgressFn = Callable[[float, str], None]

_RELEASE_BASE = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/"


def _binary_name() -> str:
    if sys.platform == "win32":
        return "yt-dlp.exe"
    if sys.platform == "darwin":
        return "yt-dlp_macos"
    return "yt-dlp_linux"


def _local_binary() -> Path:
    return BIN_DIR / _binary_name()


def update_ytdlp() -> str:
    """Unduh binary yt-dlp terbaru. Mengembalikan versinya."""
    target = _local_binary()
    tmp = target.with_suffix(".download")
    urllib.request.urlretrieve(_RELEASE_BASE + _binary_name(), tmp)
    tmp.replace(target)
    target.chmod(0o755)
    return current_ytdlp_version()


def current_ytdlp_version() -> str:
    b = _local_binary()
    if b.exists():
        out = subprocess.run([str(b), "--version"], capture_output=True, text=True,
                             creationflags=_no_window())
        return f"{out.stdout.strip()} (binary terbaru)"
    try:
        from yt_dlp.version import __version__

        return f"{__version__} (bawaan aplikasi)"
    except Exception:
        return "tidak tersedia"


def _no_window() -> int:
    return subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0


def is_url(text: str) -> bool:
    return bool(re.match(r"^https?://", text.strip(), re.I))


def download_audio(url: str, out_dir: Path, progress: ProgressFn | None = None) -> tuple[Path, str]:
    """Unduh audio terbaik dari URL. Mengembalikan (path file, judul)."""
    ffmpeg = ensure_ffmpeg()
    out_dir.mkdir(parents=True, exist_ok=True)
    template = str(out_dir / "source.%(ext)s")

    if _local_binary().exists():
        return _download_with_binary(url, out_dir, template, ffmpeg, progress)
    return _download_with_module(url, out_dir, template, ffmpeg, progress)


def _download_with_module(url, out_dir, template, ffmpeg, progress):
    import yt_dlp

    def hook(d):
        if progress and d.get("status") == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            done = d.get("downloaded_bytes") or 0
            if total:
                progress(done / total, "Mengunduh audio…")

    opts = {
        "format": "bestaudio/best",
        "outtmpl": template,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "ffmpeg_location": ffmpeg,
        "progress_hooks": [hook],
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        path = Path(ydl.prepare_filename(info))
    return path, info.get("title") or "lagu"


def _download_with_binary(url, out_dir, template, ffmpeg, progress):
    cmd = [str(_local_binary()), "-f", "bestaudio/best", "--no-playlist",
           "--ffmpeg-location", ffmpeg, "-o", template, "--newline",
           "--print", "after_move:%(.{filepath,title})j", url]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, creationflags=_no_window())
    result = None
    tail: list[str] = []
    for line in proc.stdout:  # type: ignore[union-attr]
        line = line.strip()
        tail = (tail + [line])[-10:]
        m = re.search(r"\[download\]\s+([\d.]+)%", line)
        if m and progress:
            progress(float(m.group(1)) / 100, "Mengunduh audio…")
        if line.startswith("{"):
            result = json.loads(line)
    proc.wait()
    if proc.returncode != 0 or not result:
        raise RuntimeError("yt-dlp gagal:\n" + "\n".join(tail))
    return Path(result["filepath"]), result.get("title") or "lagu"
