"""Mengingat pilihan terakhir pengguna (model, folder hasil, dll.)."""
from __future__ import annotations

import json

from .config import DATA_DIR

_PATH = DATA_DIR / "settings.json"


def load_settings() -> dict:
    try:
        return json.loads(_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_settings(values: dict) -> None:
    data = load_settings()
    data.update(values)
    try:
        _PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass
