"""Mode "paste lirik": menyelaraskan lirik resmi dengan waktu dari Whisper.

Whisper tetap dijalankan, tapi hanya dipakai untuk timing. Teks yang
dipakai adalah lirik dari pengguna. Kedua teks diubah ke bacaan hiragana
dulu (supaya 君/きみ/キミ dianggap sama), lalu dicocokkan per karakter.
"""
from __future__ import annotations

import unicodedata
from difflib import SequenceMatcher

from .transcriber import Line

_kks = None


def _kakasi():
    global _kks
    if _kks is None:
        import pykakasi

        _kks = pykakasi.kakasi()
    return _kks


def _keep(ch: str) -> bool:
    cat = unicodedata.category(ch)
    return cat[0] in ("L", "N")  # huruf & angka saja, buang spasi/tanda baca


_tagger = None


def _get_tagger():
    """Tokenizer MeCab (fugashi + unidic-lite) yang juga dipakai cutlet. None kalau tidak ada."""
    global _tagger
    if _tagger is None:
        try:
            import fugashi

            _tagger = fugashi.Tagger()
        except Exception:
            _tagger = False
    return _tagger or None


def _kata_to_hira(s: str) -> str:
    return "".join(chr(ord(c) - 0x60) if "\u30a1" <= c <= "\u30f6" else c for c in s)


def to_reading(text: str) -> str:
    """Teks Jepang -> hiragana (huruf Latin dibiarkan, huruf kecil).

    Pakai MeCab kalau ada (bacaan sesuai konteks, mis. 君の = きみの),
    kalau tidak pakai pykakasi.
    """
    text = unicodedata.normalize("NFKC", text)
    tagger = _get_tagger()
    out = []
    if tagger:
        for w in tagger(text):
            kana = getattr(w.feature, "kana", None) or getattr(w.feature, "pron", None)
            out.append(_kata_to_hira(kana) if kana and kana != "*" else w.surface)
    else:
        for item in _kakasi().convert(text):
            out.append(item["hira"] or item["orig"])
    return _kata_to_hira("".join(c for c in "".join(out).lower() if _keep(c)))


def _transcript_stream(lines: list[Line]) -> tuple[str, list[float], list[float]]:
    chars, starts, ends = [], [], []
    for ln in lines:
        units = ln.words or []
        if not units:  # tanpa timestamp kata: pakai satu unit per baris
            from .transcriber import Word

            units = [Word(ln.start, ln.end, ln.text)]
        for w in units:
            reading = to_reading(w.text)
            n = len(reading)
            for i, c in enumerate(reading):
                chars.append(c)
                starts.append(w.start + (w.end - w.start) * i / n)
                ends.append(w.start + (w.end - w.start) * (i + 1) / n)
    return "".join(chars), starts, ends


def align_lyrics(lyrics_text: str, transcript: list[Line]) -> list[Line]:
    lyric_lines = [ln.strip() for ln in lyrics_text.splitlines() if ln.strip()]
    if not lyric_lines:
        return []

    t_str, t_start, t_end = _transcript_stream(transcript)

    l_chars, owner = [], []
    for idx, ln in enumerate(lyric_lines):
        r = to_reading(ln)
        l_chars.append(r)
        owner.extend([idx] * len(r))
    l_str = "".join(l_chars)

    first: list[float | None] = [None] * len(lyric_lines)
    last: list[float | None] = [None] * len(lyric_lines)
    if t_str and l_str:
        sm = SequenceMatcher(None, l_str, t_str, autojunk=False)
        for block in sm.get_matching_blocks():
            for k in range(block.size):
                li = owner[block.a + k]
                ti = block.b + k
                if first[li] is None:
                    first[li] = t_start[ti]
                last[li] = t_end[ti]

    total_end = transcript[-1].end if transcript else 4.0 * len(lyric_lines)
    starts = _fill_gaps(first, 0.0, total_end)
    result: list[Line] = []
    for i, text in enumerate(lyric_lines):
        start = starts[i]
        nxt = starts[i + 1] if i + 1 < len(starts) else total_end
        end = last[i] if last[i] is not None and last[i] > start else nxt
        result.append(Line(start, min(end, max(nxt, start + 0.5)), text))
    return result


def _fill_gaps(values: list[float | None], lo: float, hi: float) -> list[float]:
    """Isi baris yang tidak cocok dengan interpolasi, dan paksa urutan naik."""
    n = len(values)
    known = [(i, v) for i, v in enumerate(values) if v is not None]
    # buang titik yang tidak monoton (salah cocok)
    clean: list[tuple[int, float]] = []
    for i, v in known:
        if not clean or v >= clean[-1][1]:
            clean.append((i, v))
    anchors = [(-1, lo)] + clean + [(n, hi)]
    out = [0.0] * n
    for (i0, v0), (i1, v1) in zip(anchors, anchors[1:]):
        for i in range(i0 + 1, i1):
            out[i] = v0 + (v1 - v0) * (i - i0) / (i1 - i0)
        if 0 <= i1 < n:
            out[i1] = v1
    return out
