"""Pengaturan global: daftar model dan lokasi folder data."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from platformdirs import user_data_dir, user_music_dir

APP_NAME = "CoverStudio"

DATA_DIR = Path(user_data_dir(APP_NAME, appauthor=False))
MODELS_DIR = DATA_DIR / "models"
SEPARATOR_MODELS_DIR = MODELS_DIR / "separator"
WHISPER_MODELS_DIR = MODELS_DIR / "whisper"
BIN_DIR = DATA_DIR / "bin"
TEMP_DIR = DATA_DIR / "temp"

try:
    DEFAULT_OUTPUT_DIR = Path(user_music_dir()) / APP_NAME
except Exception:  # beberapa Linux tanpa XDG
    DEFAULT_OUTPUT_DIR = Path.home() / APP_NAME

for _d in (SEPARATOR_MODELS_DIR, WHISPER_MODELS_DIR, BIN_DIR, TEMP_DIR):
    _d.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class WhisperOption:
    key: str          # id internal
    label: str        # nama di menu
    repo: str         # nama model untuk faster-whisper (alias atau repo Hugging Face)
    size_note: str    # perkiraan ukuran unduhan
    description: str


# Urutan = urutan di dropdown. Default: large-v3-turbo.
WHISPER_MODELS: list[WhisperOption] = [
    WhisperOption(
        "small", "Small (paling ringan)", "small", "~480 MB",
        "Cepat, tapi untuk nyanyian Jepang sering banyak salah. Untuk laptop yang sangat lemah.",
    ),
    WhisperOption(
        "medium", "Medium", "medium", "~1,5 GB (int8 di RAM ~750 MB)",
        "Ringan dan cukup layak.",
    ),
    WhisperOption(
        "large-v3-turbo", "Large-v3 Turbo (disarankan)", "large-v3-turbo", "~1,6 GB",
        "Hampir seakurat large-v3, jauh lebih cepat.",
    ),
    WhisperOption(
        "kotoba-v2", "Kotoba-Whisper v2 (khusus Jepang)", "kotoba-tech/kotoba-whisper-v2.0-faster", "~1,5 GB",
        "Distilasi large-v3 yang dilatih ulang untuk bahasa Jepang.",
    ),
    WhisperOption(
        "large-v3", "Large-v3 (paling berat)", "large-v3", "~3 GB",
        "Akurasi tertinggi, paling lambat. Sebaiknya pakai GPU.",
    ),
]
WHISPER_BY_KEY = {m.key: m for m in WHISPER_MODELS}
DEFAULT_WHISPER = "large-v3-turbo"


@dataclass(frozen=True)
class SeparatorOption:
    key: str
    label: str
    filename: str     # nama file model di python-audio-separator
    description: str


SEPARATOR_MODELS: list[SeparatorOption] = [
    SeparatorOption(
        "mdx-inst", "Ringan: MDX-Net Inst HQ 3", "UVR-MDX-NET-Inst_HQ_3.onnx",
        "Cepat di CPU, instrumen cukup bersih.",
    ),
    SeparatorOption(
        "mdx-kara", "Ringan: MDX-Net Karaoke 2", "UVR_MDXNET_KARA_2.onnx",
        "Cepat, khusus karaoke (backing vocal kadang ikut tersisa).",
    ),
    SeparatorOption(
        "roformer", "Kualitas tinggi: BS-Roformer", "model_bs_roformer_ep_317_sdr_12.9755.ckpt",
        "Paling bersih, tapi lambat tanpa GPU.",
    ),
]
SEPARATOR_BY_KEY = {m.key: m for m in SEPARATOR_MODELS}
DEFAULT_SEPARATOR = "mdx-inst"
