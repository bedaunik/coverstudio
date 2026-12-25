"""Menampilkan berapa MB model yang sudah terunduh.

Library pengunduh (huggingface_hub, audio-separator) tidak memberi callback
progress yang stabil antar versi, jadi kita cukup memantau ukuran folder
model setiap detik selama proses berjalan.
"""
from __future__ import annotations

import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Callable


def folder_size(folder: Path) -> int:
    total = 0
    try:
        for f in folder.rglob("*"):
            try:
                if f.is_file() and not f.is_symlink():
                    total += f.stat().st_size
            except OSError:
                pass
    except OSError:
        pass
    return total


@contextmanager
def watch_download(folder: Path, label: str, report: Callable[[str], None], expected_mb: float | None = None):
    """Selama blok `with` berjalan, laporkan pertambahan ukuran `folder`."""
    start = folder_size(folder)
    stop = threading.Event()

    def loop():
        last = -1
        while not stop.wait(1.0):
            mb = (folder_size(folder) - start) / 1_048_576
            if mb < 1 or int(mb) == last:
                continue
            last = int(mb)
            if expected_mb:
                pct = min(mb / expected_mb * 100, 99)
                report(f"Mengunduh {label}… {mb:,.0f} / ~{expected_mb:,.0f} MB ({pct:.0f}%), hanya sekali")
            else:
                report(f"Mengunduh {label}… {mb:,.0f} MB, hanya sekali")

    t = threading.Thread(target=loop, daemon=True)
    t.start()
    try:
        yield
    finally:
        stop.set()
        t.join(timeout=2)
