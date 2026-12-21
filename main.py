"""Titik masuk aplikasi. Jalankan: python main.py"""
import multiprocessing

import flet as ft

from cover_studio.ui import main

if __name__ == "__main__":
    multiprocessing.freeze_support()  # wajib untuk PyInstaller di Windows
    ft.run(main)
