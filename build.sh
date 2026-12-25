#!/usr/bin/env bash
# Build aplikasi untuk macOS / Linux. Jalankan di OS tujuan (PyInstaller tidak bisa cross-compile).
set -euo pipefail
cd "$(dirname "$0")"

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip

if [[ "$(uname)" == "Linux" ]]; then
  # torch versi CPU saja (jauh lebih kecil dari versi CUDA)
  pip install torch --index-url https://download.pytorch.org/whl/cpu
fi
pip install -r requirements.txt pyinstaller

flet pack main.py -D -y \
  --name ChikaIdolStudio \
  --product-name "Chika Idol Studio" \
  --bundle-id id.kohisekai.chikaidolstudio \
  -- \
    --add-data=assets:assets \
    --collect-all=audio_separator \
    --collect-all=faster_whisper \
    --collect-all=ctranslate2 \
    --collect-all=unidic_lite \
    --collect-all=cutlet \
    --collect-all=pykakasi \
    --collect-all=imageio_ffmpeg \
    --collect-all=librosa \
    --collect-all=onnxruntime \
    --collect-submodules=yt_dlp \
    --noconfirm

echo "Selesai. Hasil ada di folder dist/"
