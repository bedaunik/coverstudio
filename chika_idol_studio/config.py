"""Pengaturan global: daftar model dan lokasi folder data."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from platformdirs import user_data_dir, user_music_dir

APP_NAME = "Chika Idol Studio"   # nama yang tampil
APP_SLUG = "ChikaIdolStudio"     # nama folder data (tanpa spasi)
_OLD_SLUG = "CoverStudio"        # nama lama (v0.1.0)

DATA_DIR = Path(user_data_dir(APP_SLUG, appauthor=False))


def _migrate_old_data() -> None:
    """Pindahkan model & pengaturan dari folder lama supaya tidak perlu unduh ulang."""
    old = Path(user_data_dir(_OLD_SLUG, appauthor=False))
    if old.exists() and not DATA_DIR.exists():
        try:
            DATA_DIR.parent.mkdir(parents=True, exist_ok=True)
            old.rename(DATA_DIR)
        except OSError:
            pass  # beda drive / sedang dipakai: biarkan, model akan diunduh ulang


_migrate_old_data()
MODELS_DIR = DATA_DIR / "models"
SEPARATOR_MODELS_DIR = MODELS_DIR / "separator"
WHISPER_MODELS_DIR = MODELS_DIR / "whisper"
BIN_DIR = DATA_DIR / "bin"
TEMP_DIR = DATA_DIR / "temp"
LOG_DIR = DATA_DIR / "logs"
LOG_FILE = LOG_DIR / "app.log"

try:
    DEFAULT_OUTPUT_DIR = Path(user_music_dir()) / APP_NAME
except Exception:  # beberapa Linux tanpa XDG
    DEFAULT_OUTPUT_DIR = Path.home() / APP_NAME

for _d in (SEPARATOR_MODELS_DIR, WHISPER_MODELS_DIR, BIN_DIR, TEMP_DIR, LOG_DIR):
    _d.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class WhisperOption:
    key: str          # id internal
    label: str        # nama di menu
    repo: str         # nama model untuk faster-whisper (alias atau repo Hugging Face)
    size_note: str    # perkiraan ukuran unduhan
    description: str
    download_mb: float = 0  # perkiraan ukuran unduhan dalam MB (untuk progress)


# Urutan = urutan di dropdown. Default: large-v3-turbo.
WHISPER_MODELS: list[WhisperOption] = [
    WhisperOption(
        "small", "Small (paling ringan)", "small", "~480 MB",
        "Cepat, tapi untuk nyanyian Jepang sering banyak salah. Untuk laptop yang sangat lemah.",
        download_mb=484,
    ),
    WhisperOption(
        "medium", "Medium", "medium", "~1,5 GB (int8 di RAM ~750 MB)",
        "Ringan dan cukup layak.",
        download_mb=1530,
    ),
    WhisperOption(
        "large-v3-turbo", "Large-v3 Turbo (disarankan)", "large-v3-turbo", "~1,6 GB",
        "Hampir seakurat large-v3, jauh lebih cepat.",
        download_mb=1620,
    ),
    WhisperOption(
        "kotoba-v2", "Kotoba-Whisper v2 (khusus Jepang)", "kotoba-tech/kotoba-whisper-v2.0-faster", "~1,5 GB",
        "Distilasi large-v3 yang dilatih ulang untuk bahasa Jepang.",
        download_mb=1520,
    ),
    WhisperOption(
        "large-v3", "Large-v3 (paling berat)", "large-v3", "~3 GB",
        "Akurasi tertinggi, paling lambat. Sebaiknya pakai GPU.",
        download_mb=3090,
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
    download_mb: float = 0


SEPARATOR_MODELS: list[SeparatorOption] = [
    SeparatorOption(
        "mdx-inst", "Ringan: MDX-Net Inst HQ 3", "UVR-MDX-NET-Inst_HQ_3.onnx",
        "Cepat di CPU, instrumen cukup bersih.",
        download_mb=66,
    ),
    SeparatorOption(
        "mdx-kara", "Ringan: MDX-Net Karaoke 2", "UVR_MDXNET_KARA_2.onnx",
        "Cepat, khusus karaoke (backing vocal kadang ikut tersisa).",
        download_mb=51,
    ),
    SeparatorOption(
        "roformer", "Kualitas tinggi: BS-Roformer", "model_bs_roformer_ep_317_sdr_12.9755.ckpt",
        "Paling bersih, tapi lambat tanpa GPU.",
        download_mb=640,
    ),
]
SEPARATOR_BY_KEY = {m.key: m for m in SEPARATOR_MODELS}
DEFAULT_SEPARATOR = "mdx-inst"
