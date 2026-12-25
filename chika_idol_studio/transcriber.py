"""Transkripsi lirik dengan faster-whisper. Model dipilih pengguna."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from .config import WHISPER_BY_KEY, WHISPER_MODELS_DIR

ProgressFn = Callable[[float, str], None]


@dataclass
class Word:
    start: float
    end: float
    text: str


@dataclass
class Line:
    start: float
    end: float
    text: str
    words: list[Word] = field(default_factory=list)
    romaji: str = ""


_loaded: dict[str, object] = {}


def detect_device() -> tuple[str, str]:
    """(device, compute_type). GPU NVIDIA dipakai otomatis kalau ada."""
    try:
        import ctranslate2

        if ctranslate2.get_cuda_device_count() > 0:
            return "cuda", "float16"
    except Exception:
        pass
    return "cpu", "int8"


def is_downloaded(model_key: str) -> bool:
    from faster_whisper.utils import _MODELS  # alias -> repo Hugging Face

    repo = WHISPER_BY_KEY[model_key].repo
    slug = _MODELS.get(repo, repo)
    folder = WHISPER_MODELS_DIR / ("models--" + slug.replace("/", "--"))
    return folder.exists() and any(folder.rglob("model.bin"))


def load_model(model_key: str, progress: ProgressFn | None = None):
    from faster_whisper import WhisperModel

    if model_key in _loaded:
        return _loaded[model_key]
    opt = WHISPER_BY_KEY[model_key]
    from .download_watch import watch_download

    downloaded = is_downloaded(model_key)
    report = (lambda msg: progress(-1, msg)) if progress else (lambda msg: None)
    report(f"{'Memuat' if downloaded else 'Menyiapkan unduhan'} model Whisper: {opt.label}…")
    device, compute = detect_device()
    with watch_download(WHISPER_MODELS_DIR, f"model Whisper {opt.label}", report,
                        None if downloaded else opt.download_mb):
        model = WhisperModel(opt.repo, device=device, compute_type=compute,
                             download_root=str(WHISPER_MODELS_DIR), cpu_threads=0)
    _loaded.clear()  # satu model di RAM
    _loaded[model_key] = model
    return model


def transcribe(vocals_wav: Path, model_key: str, progress: ProgressFn | None = None,
               should_cancel: Callable[[], bool] | None = None,
               initial_prompt: str | None = None) -> list[Line]:
    model = load_model(model_key, progress)
    segments, info = model.transcribe(
        str(vocals_wav),
        language="ja",
        task="transcribe",
        beam_size=5,
        word_timestamps=True,
        vad_filter=True,                     # buang bagian tanpa vokal (intro, interlude)
        vad_parameters={"min_silence_duration_ms": 500},
        condition_on_previous_text=False,    # mengurangi lirik "berulang" / halusinasi
        no_speech_threshold=0.5,
        initial_prompt=initial_prompt,
    )
    duration = max(info.duration or 1.0, 1.0)
    lines: list[Line] = []
    for seg in segments:
        if should_cancel and should_cancel():
            raise InterruptedError("Dibatalkan")
        text = seg.text.strip()
        if not text:
            continue
        words = [Word(w.start, w.end, w.word) for w in (seg.words or [])]
        lines.append(Line(seg.start, seg.end, text, words))
        if progress:
            progress(min(seg.end / duration, 1.0), f"Menulis lirik… {_fmt(seg.end)} / {_fmt(duration)}")
    return lines


def _fmt(sec: float) -> str:
    m, s = divmod(int(sec), 60)
    return f"{m}:{s:02d}"
