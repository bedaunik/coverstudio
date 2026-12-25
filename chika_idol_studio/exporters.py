"""Menyimpan lirik sebagai TXT, LRC, dan SRT."""
from __future__ import annotations

from pathlib import Path

from .transcriber import Line


def _lrc_time(sec: float) -> str:
    sec = max(sec, 0.0)
    m, s = divmod(sec, 60)
    return f"[{int(m):02d}:{s:05.2f}]"


def _srt_time(sec: float) -> str:
    sec = max(sec, 0.0)
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_lrc(lines: list[Line], path: Path, title: str = "", use_romaji: bool = False) -> Path:
    out = []
    if title:
        out.append(f"[ti:{title}]")
    for ln in lines:
        text = ln.romaji if use_romaji else ln.text
        out.append(f"{_lrc_time(ln.start)}{text}")
    if lines:
        out.append(f"{_lrc_time(lines[-1].end)}")  # baris kosong penutup
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return path


def write_srt(lines: list[Line], path: Path, with_romaji: bool = True) -> Path:
    blocks = []
    for i, ln in enumerate(lines, 1):
        body = ln.text
        if with_romaji and ln.romaji and ln.romaji != ln.text:
            body += "\n" + ln.romaji
        end = ln.end if ln.end > ln.start else ln.start + 2
        blocks.append(f"{i}\n{_srt_time(ln.start)} --> {_srt_time(end)}\n{body}\n")
    path.write_text("\n".join(blocks), encoding="utf-8")
    return path


def write_txt(lines: list[Line], path: Path) -> Path:
    jp = "\n".join(ln.text for ln in lines)
    ro = "\n".join(ln.romaji for ln in lines)
    side = "\n".join(f"{ln.text}\n{ln.romaji}\n" for ln in lines)
    path.write_text(
        "=== LIRIK (JEPANG) ===\n" + jp
        + "\n\n=== ROMAJI ===\n" + ro
        + "\n\n=== BERDAMPINGAN ===\n" + side,
        encoding="utf-8",
    )
    return path


def export_all(lines: list[Line], folder: Path, title: str) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    return [
        write_txt(lines, folder / "lirik.txt"),
        write_lrc(lines, folder / "lirik_jepang.lrc", title),
        write_lrc(lines, folder / "lirik_romaji.lrc", title, use_romaji=True),
        write_srt(lines, folder / "lirik.srt"),
    ]
