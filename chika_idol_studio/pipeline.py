"""Menjalankan seluruh alur: input -> instrumen -> lirik -> romaji -> file."""
from __future__ import annotations

import re
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from . import aligner, exporters, romaji, separator, transcriber
from .config import TEMP_DIR
from .downloader import download_audio, is_url
from .ffmpeg_setup import to_mp3, to_wav
from .transcriber import Line

ProgressFn = Callable[[float, str], None]  # fraksi 0..1 (atau -1 = tak tentu), pesan

LYRICS_AUTO = "auto"    # AI menulis lirik sendiri
LYRICS_PASTE = "paste"  # pengguna menempel lirik resmi, AI hanya menghitung timing
LYRICS_NONE = "none"    # instrumen saja


@dataclass
class Job:
    source: str                       # URL atau path file
    output_root: Path
    separator_key: str
    whisper_key: str
    lyrics_mode: str = LYRICS_AUTO
    pasted_lyrics: str = ""
    export_mp3: bool = True


@dataclass
class Result:
    title: str
    folder: Path
    instrumental: Path
    vocals: Path
    lines: list[Line] = field(default_factory=list)
    transcript: list[Line] = field(default_factory=list)  # hasil mentah Whisper (untuk timing)
    files: list[Path] = field(default_factory=list)
    seconds: float = 0.0


class Cancelled(Exception):
    pass


def _safe_name(name: str) -> str:
    name = re.sub(r'[\\/:*?"<>|\r\n\t]+', " ", name).strip(" .")
    return (name or "lagu")[:80]


def _unique_folder(root: Path, name: str) -> Path:
    folder = root / name
    i = 2
    while folder.exists():
        folder = root / f"{name} ({i})"
        i += 1
    return folder


def run(job: Job, progress: ProgressFn, should_cancel: Callable[[], bool] = lambda: False) -> Result:
    t0 = time.time()
    with_lyrics = job.lyrics_mode != LYRICS_NONE
    # bobot tiap tahap untuk progress bar keseluruhan
    stages = {"input": 0.08, "sep": 0.42 if with_lyrics else 0.9, "lyrics": 0.45 if with_lyrics else 0, "save": 0.05}

    def stage(name: str, base: float):
        span = stages[name]

        def cb(frac: float, msg: str):
            if should_cancel():
                raise Cancelled()
            progress(-1 if frac < 0 else base + span * frac, msg)
        return cb

    def check():
        if should_cancel():
            raise Cancelled()

    work_tmp = Path(TEMP_DIR) / f"job_{int(t0)}"
    work_tmp.mkdir(parents=True, exist_ok=True)
    try:
        # 1. Input
        p = stage("input", 0.0)
        if is_url(job.source):
            p(0, "Mengambil audio dari link…")
            src, title = download_audio(job.source.strip(), work_tmp, p)
        else:
            src = Path(job.source)
            if not src.exists():
                raise FileNotFoundError(f"File tidak ditemukan: {src}")
            title = src.stem
        check()
        p(0.9, "Menyiapkan audio…")
        wav = to_wav(src, work_tmp / "source.wav")
        folder = _unique_folder(job.output_root, _safe_name(title))
        folder.mkdir(parents=True, exist_ok=True)

        # 2. Pisah vokal
        base = stages["input"]
        p = stage("sep", base)
        p(-1, "Memisahkan vokal dan instrumen… (lagu pertama lebih lama karena model diunduh)")
        inst, voc = separator.separate(wav, folder, job.separator_key, lambda m: p(-1, m))
        check()
        if job.export_mp3:
            p(0.95, "Membuat MP3 instrumen…")
            to_mp3(inst, folder / "instrumental.mp3")
        result = Result(title, folder, inst, voc)

        # 3. Lirik
        base += stages["sep"]
        if with_lyrics:
            p = stage("lyrics", base)
            prompt = None
            if job.lyrics_mode == LYRICS_PASTE and job.pasted_lyrics.strip():
                # potongan lirik asli membantu Whisper mengenali kata-katanya
                prompt = " ".join(job.pasted_lyrics.split())[:200]
            transcript = transcriber.transcribe(voc, job.whisper_key, p, should_cancel, prompt)
            result.transcript = transcript
            if job.lyrics_mode == LYRICS_PASTE and job.pasted_lyrics.strip():
                p(0.97, "Menyelaraskan lirik dengan lagu…")
                lines = aligner.align_lyrics(job.pasted_lyrics, transcript)
            else:
                lines = [Line(l.start, l.end, l.text, l.words) for l in transcript]
            p(0.99, f"Membuat romaji ({romaji.engine_name()})…")
            for ln in lines:
                ln.romaji = romaji.line_to_romaji(ln.text)
            result.lines = lines
            base += stages["lyrics"]

        # 4. Simpan
        progress(base, "Menyimpan file…")
        files = [inst, voc]
        if job.export_mp3:
            files.append(folder / "instrumental.mp3")
        if result.lines:
            files += exporters.export_all(result.lines, folder, title)
        result.files = files
        result.seconds = time.time() - t0
        progress(1.0, "Selesai")
        return result
    finally:
        shutil.rmtree(work_tmp, ignore_errors=True)


def apply_edits(result: Result, jp_text: str, romaji_text: str) -> list[Path]:
    """Simpan ulang setelah pengguna mengedit lirik/romaji di aplikasi."""
    jp_lines = [l for l in jp_text.splitlines() if l.strip()]
    ro_lines = [l for l in romaji_text.splitlines() if l.strip()]

    if len(jp_lines) == len(result.lines):
        lines = [Line(o.start, o.end, t, o.words) for o, t in zip(result.lines, jp_lines)]
    else:
        # jumlah baris berubah: hitung ulang timing dari hasil Whisper
        lines = aligner.align_lyrics("\n".join(jp_lines), result.transcript or result.lines)

    if len(ro_lines) == len(lines):
        for ln, r in zip(lines, ro_lines):
            ln.romaji = r.strip()
    else:
        for ln in lines:
            ln.romaji = romaji.line_to_romaji(ln.text)
    result.lines = lines
    return exporters.export_all(lines, result.folder, result.title)
