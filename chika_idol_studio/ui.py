"""Tampilan aplikasi (Flet 1.x): Windows, macOS, Linux dari satu kode."""
from __future__ import annotations

import os
import subprocess
import sys
import threading
from pathlib import Path

import logging

import flet as ft

from . import pipeline, romaji
from .config import (LOG_DIR, APP_NAME, DEFAULT_OUTPUT_DIR, DEFAULT_SEPARATOR, DEFAULT_WHISPER,
                     SEPARATOR_BY_KEY, SEPARATOR_MODELS, WHISPER_BY_KEY, WHISPER_MODELS)
from .downloader import current_ytdlp_version, update_ytdlp
from .settings import load_settings, save_settings
from .transcriber import detect_device, is_downloaded

log = logging.getLogger("app")

AUDIO_EXT = ["mp3", "wav", "flac", "m4a", "aac", "ogg", "opus", "wma", "mp4", "mkv", "webm", "mov"]


def open_folder(path: Path) -> None:
    if sys.platform == "win32":
        os.startfile(path)  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])


def main(page: ft.Page) -> None:
    settings = load_settings()
    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.SYSTEM
    # font Jepang ikut dibundel supaya kanji/kana tidak jadi kotak di komputer mana pun
    page.fonts = {"Noto Sans JP": "fonts/NotoSansJP-Regular.ttf"}
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.PINK, font_family="Noto Sans JP")
    page.dark_theme = ft.Theme(color_scheme_seed=ft.Colors.PINK, font_family="Noto Sans JP")
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO
    page.window.width = 1180
    page.window.height = 820
    page.window.min_width = 860

    picker = ft.FilePicker()
    page.services.append(picker)

    state = {"result": None, "cancel": threading.Event(), "running": False}

    def toast(msg: str, error: bool = False):
        page.show_dialog(ft.SnackBar(
            ft.Text(msg, color=ft.Colors.ON_ERROR_CONTAINER if error else None),
            bgcolor=ft.Colors.ERROR_CONTAINER if error else None,
            show_close_icon=True,
            close_icon_color=ft.Colors.ON_ERROR_CONTAINER if error else None))

    # ---------- Input ----------
    source = ft.TextField(
        label="Link YouTube atau path file audio",
        hint_text="https://www.youtube.com/watch?v=…   atau pilih file →",
        expand=True, value=settings.get("last_source", ""),
    )

    async def pick_file(_):
        files = await picker.pick_files(dialog_title="Pilih lagu",
                                        file_type=ft.FilePickerFileType.CUSTOM,
                                        allowed_extensions=AUDIO_EXT)
        if files:
            source.value = files[0].path
            page.update()

    # ---------- Pengaturan ----------
    sep_dd = ft.Dropdown(
        label="Model pemisah vokal",
        value=settings.get("separator", DEFAULT_SEPARATOR),
        options=[ft.DropdownOption(key=m.key, text=m.label) for m in SEPARATOR_MODELS],
        expand=True,
    )
    sep_info = ft.Text(size=12, color=ft.Colors.ON_SURFACE_VARIANT)

    whisper_dd = ft.Dropdown(
        label="Model Whisper (lirik)",
        value=settings.get("whisper", DEFAULT_WHISPER),
        options=[ft.DropdownOption(key=m.key, text=m.label) for m in WHISPER_MODELS],
        expand=True,
    )
    whisper_info = ft.Text(size=12, color=ft.Colors.ON_SURFACE_VARIANT)

    def refresh_info(_=None):
        s = SEPARATOR_BY_KEY[sep_dd.value]
        sep_info.value = s.description
        w = WHISPER_BY_KEY[whisper_dd.value]
        status = "✓ sudah diunduh" if is_downloaded(w.key) else f"belum diunduh, {w.size_note}"
        whisper_info.value = f"{w.description} ({status})"
        page.update()

    sep_dd.on_select = refresh_info
    whisper_dd.on_select = refresh_info

    pasted = ft.TextField(
        hint_text="Tempel lirik bahasa Jepang di sini. Satu baris = satu baris lirik.",
        multiline=True, min_lines=6, max_lines=12, text_size=15, expand=True,
    )

    def mode_changed(_):
        pasted_card.visible = mode.value == pipeline.LYRICS_PASTE
        whisper_dd.disabled = mode.value == pipeline.LYRICS_NONE
        page.update()

    mode = ft.RadioGroup(
        value=settings.get("lyrics_mode", pipeline.LYRICS_AUTO),
        on_change=mode_changed,
        content=ft.Column([
            ft.Radio(value=pipeline.LYRICS_AUTO, label="AI menulis lirik sendiri"),
            ft.Radio(value=pipeline.LYRICS_PASTE, label="Saya tempel lirik resmi (paling akurat, AI hanya mengatur timing)"),
            ft.Radio(value=pipeline.LYRICS_NONE, label="Instrumen saja, tanpa lirik"),
        ], spacing=0),
    )

    mp3_cb = ft.Checkbox(label="Buat juga MP3 instrumen (320 kbps)", value=settings.get("mp3", True))
    out_dir = ft.TextField(label="Folder hasil", value=settings.get("output_dir", str(DEFAULT_OUTPUT_DIR)), expand=True)

    async def pick_out(_):
        d = await picker.get_directory_path(dialog_title="Pilih folder hasil")
        if d:
            out_dir.value = d
            page.update()

    # ---------- Progress ----------
    bar = ft.ProgressBar(value=0, visible=False)
    status = ft.Text("", selectable=True)
    log_btn = ft.TextButton("Buka folder log (untuk laporan bug)", icon=ft.Icons.BUG_REPORT,
                            visible=False, on_click=lambda _: open_folder(LOG_DIR))
    run_btn = ft.FilledButton("Proses", icon=ft.Icons.PLAY_ARROW)
    cancel_btn = ft.OutlinedButton("Batalkan", icon=ft.Icons.STOP, visible=False)

    # ---------- Hasil ----------
    jp_box = ft.TextField(label="Lirik Jepang (bisa diedit)", multiline=True, min_lines=14,
                          max_lines=30, expand=True, text_size=15)
    ro_box = ft.TextField(label="Romaji (bisa diedit)", multiline=True, min_lines=14,
                          max_lines=30, expand=True, text_size=15)
    result_title = ft.Text("", size=16, weight=ft.FontWeight.BOLD)

    def save_edits(_):
        res = state["result"]
        if not res:
            return
        try:
            pipeline.apply_edits(res, jp_box.value or "", ro_box.value or "")
            jp_box.value = "\n".join(l.text for l in res.lines)
            ro_box.value = "\n".join(l.romaji for l in res.lines)
            toast("Lirik disimpan ulang (TXT, LRC, SRT).")
        except Exception as e:
            toast(f"Gagal menyimpan: {e}", error=True)
        page.update()

    def regen_romaji(_):
        ro_box.value = romaji.to_romaji_lines(
            "\n".join(l for l in (jp_box.value or "").splitlines() if l.strip()))
        page.update()

    result_panel = ft.Container(
        visible=False,
        padding=16,
        border_radius=12,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        content=ft.Column([
            ft.Row([result_title,
                    ft.OutlinedButton("Buka folder", icon=ft.Icons.FOLDER_OPEN,
                                      on_click=lambda _: state["result"] and open_folder(state["result"].folder))],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Row([jp_box, ro_box], vertical_alignment=ft.CrossAxisAlignment.START),
            ft.Row([
                ft.OutlinedButton("Buat ulang romaji dari lirik Jepang", icon=ft.Icons.AUTORENEW, on_click=regen_romaji),
                ft.FilledButton("Simpan perubahan lirik", icon=ft.Icons.SAVE, on_click=save_edits),
            ]),
            ft.Text("Tips: kanji dengan bacaan khusus lagu (mis. 本気 dibaca \"maji\") perlu dibetulkan manual "
                    "di kolom romaji. Kalau jumlah baris lirik Jepang diubah, timing dihitung ulang otomatis.",
                    size=12, color=ft.Colors.ON_SURFACE_VARIANT),
        ]),
    )

    # ---------- Jalankan ----------
    def set_running(on: bool):
        state["running"] = on
        run_btn.disabled = on
        cancel_btn.visible = on
        bar.visible = on
        for c in (source, sep_dd, whisper_dd, mode, out_dir, mp3_cb):
            c.disabled = on
        if not on:
            whisper_dd.disabled = mode.value == pipeline.LYRICS_NONE
        page.update()

    def on_progress(frac: float, msg: str):
        bar.value = None if frac < 0 else frac  # None = animasi tak tentu
        if msg != status.value and not msg.startswith(("Mengunduh", "Menulis lirik…")):
            log.info(msg)
        status.value = msg
        page.update()

    def worker(job: pipeline.Job):
        try:
            res = pipeline.run(job, on_progress, state["cancel"].is_set)
            state["result"] = res
            mins, secs = divmod(int(res.seconds), 60)
            result_title.value = f"✓ {res.title}  ({mins}m {secs}s)"
            jp_box.value = "\n".join(l.text for l in res.lines)
            ro_box.value = "\n".join(l.romaji for l in res.lines)
            jp_box.visible = ro_box.visible = bool(res.lines)
            result_panel.visible = True
            status.value = f"Selesai. File tersimpan di: {res.folder}"
        except pipeline.Cancelled:
            status.value = "Dibatalkan."
        except InterruptedError:
            status.value = "Dibatalkan."
        except Exception as e:
            log.exception("Proses gagal")
            status.value = f"Gagal: {e}"
            status.color = ft.Colors.ERROR
            log_btn.visible = True
            toast(f"Gagal: {e}", error=True)
        finally:
            set_running(False)
            refresh_info()

    def start(_):
        src = (source.value or "").strip()
        if not src:
            toast("Isi link YouTube atau pilih file dulu.", error=True)
            return
        if mode.value == pipeline.LYRICS_PASTE and not (pasted.value or "").strip():
            toast("Tempel liriknya dulu, atau pilih mode lain.", error=True)
            return
        save_settings({
            "last_source": src if not src.startswith("http") else "",
            "separator": sep_dd.value, "whisper": whisper_dd.value,
            "lyrics_mode": mode.value, "mp3": mp3_cb.value, "output_dir": out_dir.value,
        })
        job = pipeline.Job(
            source=src, output_root=Path(out_dir.value or DEFAULT_OUTPUT_DIR),
            separator_key=sep_dd.value, whisper_key=whisper_dd.value,
            lyrics_mode=mode.value, pasted_lyrics=pasted.value or "",
            export_mp3=bool(mp3_cb.value),
        )
        state["cancel"].clear()
        result_panel.visible = False
        log_btn.visible = False
        status.color = None
        log.info("Mulai: sumber=%s, pemisah=%s, whisper=%s, mode=%s", "URL" if src.startswith("http") else "file",
                 sep_dd.value, whisper_dd.value, mode.value)
        set_running(True)
        on_progress(0, "Memulai…")
        page.run_thread(worker, job)

    def cancel(_):
        state["cancel"].set()
        status.value = "Membatalkan… (menunggu langkah yang sedang berjalan selesai)"
        page.update()

    run_btn.on_click = start
    cancel_btn.on_click = cancel

    # ---------- yt-dlp ----------
    ytdlp_text = ft.Text(f"yt-dlp: {current_ytdlp_version()}", size=12, color=ft.Colors.ON_SURFACE_VARIANT)

    def do_update(_):
        ytdlp_text.value = "yt-dlp: mengunduh versi terbaru…"
        page.update()

        def job():
            try:
                v = update_ytdlp()
                ytdlp_text.value = f"yt-dlp: {v}"
                toast("yt-dlp sudah versi terbaru.")
            except Exception as e:
                ytdlp_text.value = f"yt-dlp: {current_ytdlp_version()}"
                toast(f"Gagal update yt-dlp: {e}", error=True)
            page.update()

        page.run_thread(job)

    device, _ = detect_device()
    device_text = "GPU NVIDIA terdeteksi ⚡" if device == "cuda" else "Mode CPU (tanpa GPU), proses lebih lama"

    def card(title: str, *controls):
        return ft.Container(
            padding=16, border_radius=12, bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
            content=ft.Column([ft.Text(title, weight=ft.FontWeight.BOLD), *controls], spacing=10),
        )

    pasted_card = card("Lirik resmi", ft.Row([pasted]))
    pasted_card.visible = False

    page.add(
        ft.Row([
            ft.Text(APP_NAME, size=26, weight=ft.FontWeight.BOLD),
            ft.Text(device_text, size=12, color=ft.Colors.ON_SURFACE_VARIANT),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ft.Text("Buat file instrumen, lirik Jepang, dan romaji dari lagu untuk perform cover.",
                color=ft.Colors.ON_SURFACE_VARIANT),
        card("1. Lagu",
             ft.Row([source, ft.OutlinedButton("Pilih file", icon=ft.Icons.AUDIO_FILE, on_click=pick_file)]),
             ft.Row([ytdlp_text, ft.TextButton("Update yt-dlp", on_click=do_update)])),
        ft.Row([
            ft.Container(expand=True, content=card("2. Pemisah vokal", sep_dd, sep_info, mp3_cb)),
            ft.Container(expand=True, content=card("3. Lirik", whisper_dd, whisper_info, mode)),
        ], vertical_alignment=ft.CrossAxisAlignment.START),
        pasted_card,
        card("4. Simpan ke",
             ft.Row([out_dir, ft.OutlinedButton("Pilih folder", icon=ft.Icons.FOLDER, on_click=pick_out)])),
        ft.Row([run_btn, cancel_btn]),
        bar,
        status,
        log_btn,
        result_panel,
    )
    mode_changed(None)
    refresh_info()
