![Chika Idol Studio](docs/img/banner.png)

# Chika Idol Studio

*(Sebelumnya bernama CoverStudio.)*

🌐 **[chikaidolstudio.bedaunik.com](https://chikaidolstudio.bedaunik.com)** · 📖 **[Baca panduan lengkap](docs/PANDUAN.md)** · ⬇️ **[Download untuk Windows](https://github.com/bedaunik/coverstudio/releases)**

Aplikasi desktop (Windows, macOS, Linux) untuk persiapan perform cover lagu:

1. **Input**: link YouTube atau upload file audio/video.
2. **Instrumen**: vokal dipisahkan dengan model UVR, hasilnya `instrumental.wav` (+ MP3) dan `vocals.wav`.
3. **Lirik Jepang**: ditulis oleh Whisper. **Model bisa dipilih** di aplikasi.
4. **Romaji**: dibuat otomatis (cutlet + MeCab) dan **bisa diedit**.
5. **File lirik**: `lirik.txt`, `lirik_jepang.lrc`, `lirik_romaji.lrc`, `lirik.srt` (Jepang + romaji, sinkron dengan lagu).

Semua diproses **offline di komputer sendiri**. Internet hanya dipakai untuk link YouTube dan untuk mengunduh model satu kali.

![Cara kerja](docs/img/alur.png)

![Tampilan hasil](docs/img/04_hasil_lirik.png)

## Cara download & pakai (Windows)

1. Buka halaman **[Releases](../../releases)** dan unduh `ChikaIdolStudio-Windows.zip`.
2. Ekstrak zip-nya, lalu buka folder `ChikaIdolStudio` dan jalankan **`ChikaIdolStudio.exe`**.
   Kalau muncul peringatan Windows SmartScreen, klik **More info → Run anyway** (aplikasinya belum ditandatangani secara digital).
3. Tempel link YouTube atau klik **Pilih file**, pilih model, lalu klik **Proses**.
4. Pemakaian pertama lebih lama karena model AI diunduh dulu (sekitar 0,5–3 GB, tergantung model yang dipilih). Setelah itu bisa dipakai offline.

Panduan langkah demi langkah dengan gambar ada di **[docs/PANDUAN.md](docs/PANDUAN.md)**.

Kebutuhan minimum: Windows 10/11 64-bit, RAM 8 GB, ruang kosong ±5 GB. GPU NVIDIA membuat proses jauh lebih cepat, tapi tidak wajib.

> Gunakan hanya lagu yang boleh kamu pakai. Mengunduh dari YouTube menjadi tanggung jawab pengguna dan bisa melanggar Ketentuan Layanan YouTube.

## Mode lirik

| Mode | Kapan dipakai |
|---|---|
| **AI menulis lirik sendiri** | Tidak punya lirik. Hasilnya perlu dicek, karena nyanyian lebih sulit dari ucapan biasa. |
| **Tempel lirik resmi** | Paling akurat. Teks dari pengguna, AI hanya menghitung timing tiap baris. |
| **Instrumen saja** | Cuma butuh file instrumen. |

## Pilihan model

**Whisper (lirik)**, diunduh otomatis saat pertama dipakai:

| Pilihan | Ukuran | Catatan |
|---|---|---|
| Small | ~480 MB | Paling ringan, banyak salah untuk lagu Jepang |
| Medium | ~1,5 GB | Ringan dan cukup layak |
| **Large-v3 Turbo** (default) | ~1,6 GB | Titik tengah terbaik |
| Kotoba-Whisper v2 | ~1,5 GB | Khusus bahasa Jepang, layak dibandingkan |
| Large-v3 | ~3 GB | Paling akurat, paling lambat |

**Pemisah vokal**: MDX-Net Inst HQ 3 (default, ringan), MDX-Net Karaoke 2, atau BS-Roformer (kualitas tertinggi, lambat tanpa GPU).

GPU NVIDIA dipakai otomatis kalau ada. Tanpa GPU tetap jalan di CPU, hanya lebih lama.

Model disimpan di folder data aplikasi:
- Windows: `%LOCALAPPDATA%\ChikaIdolStudio\models`
- macOS: `~/Library/Application Support/ChikaIdolStudio/models`
- Linux: `~/.local/share/ChikaIdolStudio/models`

## Menjalankan dari kode (untuk development)

Butuh Python 3.10–3.12.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

ffmpeg **tidak perlu diinstal manual**. Kalau tidak ada di sistem, dipakai versi bawaan paket `imageio-ffmpeg`.

## Membuat aplikasi siap pakai (.exe / .app)

PyInstaller tidak bisa cross-compile, jadi build harus dilakukan di masing-masing OS:

- **Windows**: jalankan `build.bat`
- **macOS / Linux**: jalankan `bash build.sh`

Hasilnya ada di folder `dist/ChikaIdolStudio`. Folder itulah yang dibagikan (bisa di-zip, atau dibuatkan installer dengan Inno Setup di Windows / `create-dmg` di macOS).

**Build ketiga OS sekaligus tanpa punya ketiga komputernya:** upload proyek ini ke GitHub, buka tab **Actions → Build Chika Idol Studio → Run workflow**. Hasil untuk Windows, macOS, dan Linux bisa diunduh dari halaman run tersebut (workflow ada di `.github/workflows/build.yml`).

### Versi GPU (NVIDIA)

Skrip build memakai torch versi CPU supaya ukurannya kecil (~400–600 MB). Untuk versi GPU:
ganti baris `pip install torch --index-url .../cpu` dengan `.../cu121`, dan di `requirements.txt` ganti
`audio-separator[cpu]` menjadi `audio-separator[gpu]`. Ukurannya akan jauh lebih besar (2+ GB).

## yt-dlp

YouTube sering berubah, sehingga yt-dlp perlu rutin diperbarui. Kalau link YouTube tiba-tiba gagal, tekan **Update yt-dlp** di aplikasi. Binary resmi terbaru akan diunduh ke folder data dan dipakai seterusnya.

## Struktur kode

```
main.py                     titik masuk
chika_idol_studio/
  ui.py                     tampilan (Flet)
  pipeline.py               urutan proses + simpan ulang setelah edit
  downloader.py             yt-dlp (+ update binary)
  separator.py              pemisah vokal (python-audio-separator)
  transcriber.py            faster-whisper, deteksi GPU/CPU
  aligner.py                mode tempel lirik: cocokkan lirik dengan timing Whisper
  romaji.py                 Jepang -> romaji
  exporters.py              TXT / LRC / SRT
  ffmpeg_setup.py           ffmpeg otomatis di semua OS
  download_watch.py         progress unduhan model (MB)
  config.py                 daftar model & folder
  settings.py               mengingat pilihan terakhir
```

Menambah model Whisper lain cukup dengan satu baris di `WHISPER_MODELS` (`config.py`). Model apa pun yang berformat CTranslate2 di Hugging Face bisa dipakai.

## Catatan

- Lirik dari AI tidak 100% akurat (tempo cepat, harmoni, ad-lib). Selalu cek sebelum dipakai perform.
- Kanji dengan bacaan khusus di lagu (mis. 本気 = "maji", 運命 = "sadame") harus dibetulkan manual di kolom romaji.
- Mengunduh dari YouTube bisa melanggar ToS YouTube. Untuk aplikasi yang dibagikan publik, jadikan upload file sebagai jalur utama.

## Melaporkan masalah

Kalau proses gagal, klik **Buka folder log** di aplikasi, lalu lampirkan file `app.log` saat membuat laporan di tab [Issues](https://github.com/bedaunik/coverstudio/issues). Lokasi log:
- Windows: `%LOCALAPPDATA%\ChikaIdolStudio\logs\app.log`
- macOS: `~/Library/Application Support/ChikaIdolStudio/logs/app.log`
- Linux: `~/.local/share/ChikaIdolStudio/logs/app.log`

## Lisensi

GPL-3.0, lihat [LICENSE](LICENSE). Aplikasi ini menyertakan komponen berlisensi GPL (ffmpeg dari imageio-ffmpeg, pykakasi). Model AI punya lisensinya masing-masing: Whisper (MIT), Kotoba-Whisper (Apache-2.0), dan model UVR (lihat proyek [UVR](https://github.com/Anjok07/ultimatevocalremovergui)).
