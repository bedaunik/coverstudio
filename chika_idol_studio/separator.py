"""Memisahkan vokal dan instrumen dengan python-audio-separator (model UVR)."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Callable

from .config import SEPARATOR_BY_KEY, SEPARATOR_MODELS_DIR
from .ffmpeg_setup import ensure_ffmpeg

_cache: dict[str, object] = {}  # model yang sudah dimuat, supaya lagu berikutnya lebih cepat


def separate(wav: Path, out_dir: Path, model_key: str,
             report: Callable[[str], None] = lambda msg: None) -> tuple[Path, Path]:
    """Mengembalikan (instrumental.wav, vocals.wav)."""
    ensure_ffmpeg()
    from audio_separator.separator import Separator  # import berat, ditunda

    option = SEPARATOR_BY_KEY[model_key]
    out_dir.mkdir(parents=True, exist_ok=True)

    sep = _cache.get(option.filename)
    if sep is None:
        sep = Separator(
            log_level=logging.WARNING,
            model_file_dir=str(SEPARATOR_MODELS_DIR),
            output_dir=str(out_dir),
            output_format="WAV",
            use_soundfile=True,  # tulis WAV langsung, tanpa memanggil ffmpeg (tanpa jendela konsol berkedip)
        )
        from .download_watch import watch_download

        need_download = not (SEPARATOR_MODELS_DIR / option.filename).exists()
        with watch_download(SEPARATOR_MODELS_DIR, "model pemisah vokal", report,
                            option.download_mb if need_download else None):
            sep.load_model(model_filename=option.filename)  # unduh otomatis saat pertama
        report("Memisahkan vokal dan instrumen…")
        _cache.clear()  # simpan satu model saja agar RAM tidak penuh
        _cache[option.filename] = sep
    else:
        sep.output_dir = str(out_dir)
        if hasattr(sep, "model_instance") and sep.model_instance is not None:
            sep.model_instance.output_dir = str(out_dir)

    outputs = [Path(p) for p in sep.separate(str(wav))]
    outputs = [p if p.is_absolute() else out_dir / p for p in outputs]

    vocals = next((p for p in outputs if "vocal" in p.name.lower()), None)
    inst = next((p for p in outputs if "instrument" in p.name.lower()), None)
    if inst is None:  # beberapa model memberi nama "No Vocals" / "Other"
        inst = next((p for p in outputs if p != vocals), None)
    if not vocals or not inst:
        raise RuntimeError(f"Hasil pemisahan tidak dikenali: {[p.name for p in outputs]}")

    final_inst = out_dir / "instrumental.wav"
    final_voc = out_dir / "vocals.wav"
    for src, dst in ((inst, final_inst), (vocals, final_voc)):
        if dst.exists():
            dst.unlink()
        src.replace(dst)
    return final_inst, final_voc
