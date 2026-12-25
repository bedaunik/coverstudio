@echo off
REM Build aplikasi untuk Windows. Jalankan dari folder proyek.
cd /d %~dp0

python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip

REM torch versi CPU saja (jauh lebih kecil). Untuk GPU NVIDIA lihat README.
pip install torch --index-url https://download.pytorch.org/whl/cpu || exit /b 1
pip install -r requirements.txt pyinstaller || exit /b 1

flet pack main.py -D -y ^
  --name ChikaIdolStudio ^
  --product-name "Chika Idol Studio" ^
  -- ^
    --add-data=assets:assets ^
    --collect-all=audio_separator ^
    --collect-all=faster_whisper ^
    --collect-all=ctranslate2 ^
    --collect-all=unidic_lite ^
    --collect-all=cutlet ^
    --collect-all=pykakasi ^
    --collect-all=imageio_ffmpeg ^
    --collect-all=librosa ^
    --collect-all=onnxruntime ^
    --collect-submodules=yt_dlp ^
    --noconfirm
if errorlevel 1 exit /b 1

echo Selesai. Hasil ada di folder dist\
pause
