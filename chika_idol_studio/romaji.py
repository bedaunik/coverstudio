"""Lirik Jepang -> romaji (Hepburn).

Pakai cutlet + kamus unidic-lite (lebih akurat). Kalau gagal dimuat,
otomatis jatuh ke pykakasi. Bacaan khusus lagu (本気 = "maji", dsb.)
tidak bisa ditebak library, jadi hasilnya tetap bisa diedit di aplikasi.
"""
from __future__ import annotations

import re
import unicodedata

_engine = None
_engine_name = ""


def _get_engine():
    global _engine, _engine_name
    if _engine is not None:
        return _engine
    try:
        import cutlet

        k = cutlet.Cutlet("hepburn")
        k.use_foreign_spelling = False  # コーヒー -> koohii, bukan "coffee"
        _engine, _engine_name = k.romaji, "cutlet"
    except Exception:
        import pykakasi

        kks = pykakasi.kakasi()

        def _kakasi(text: str) -> str:
            return " ".join(i["hepburn"] for i in kks.convert(text) if i["hepburn"].strip())

        _engine, _engine_name = _kakasi, "pykakasi"
    return _engine


def engine_name() -> str:
    _get_engine()
    return _engine_name


def _has_japanese(text: str) -> bool:
    return any("\u3040" <= c <= "\u30ff" or "\u4e00" <= c <= "\u9fff" for c in text)


def line_to_romaji(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).strip()
    if not text or not _has_japanese(text):
        return text  # baris bahasa Inggris dibiarkan apa adanya
    r = _get_engine()(text)
    r = r.lower()
    r = re.sub(r"\s+([,.!?])", r"\1", r)
    return re.sub(r"\s{2,}", " ", r).strip()


def to_romaji_lines(text: str) -> str:
    """Romaji per baris, mempertahankan baris kosong (pemisah bait)."""
    return "\n".join(line_to_romaji(ln) if ln.strip() else "" for ln in text.splitlines())
