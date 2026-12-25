![Chika Idol Studio](https://github.com/bedaunik/coverstudio/raw/main/docs/img/banner.png)

📖 **[Panduan lengkap dengan gambar](https://github.com/bedaunik/coverstudio/blob/main/docs/PANDUAN.md)**

**Versi beta.** Kalau menemukan masalah, laporkan di tab [Issues](https://github.com/bedaunik/coverstudio/issues) dan lampirkan file log (tombol **Buka folder log** di aplikasi).

## Yang baru di v0.2.0
- Nama baru: **Chika Idol Studio** (sebelumnya CoverStudio). Model yang sudah diunduh di versi lama dipindahkan otomatis, jadi tidak perlu unduh ulang.
- **Perbaikan penting:** di versi .exe, pemisahan vokal dan unduhan model bisa crash tanpa pesan karena tidak ada jendela konsol. Sekarang semua output diarahkan ke file log.
- Progress unduhan model sekarang tampil dalam MB dan persen, tidak lagi hanya animasi.
- Panduan pemakaian lengkap dengan screenshot (docs/PANDUAN.md).
- Kotak "Lirik resmi" kini selebar halaman, dan notifikasi error lebih mudah dibaca.
- File log untuk laporan bug, plus tombol **Buka folder log** saat terjadi error.
- WAV hasil pemisahan ditulis langsung tanpa memanggil ffmpeg, jadi tidak ada jendela hitam yang berkedip.

## Fitur
- Input dari link YouTube atau file audio/video
- Pisah vokal dan instrumen (MDX-Net ringan atau BS-Roformer kualitas tinggi), hasil WAV + MP3
- Lirik Jepang otomatis dengan Whisper, model bisa dipilih (Small / Medium / Large-v3 Turbo / Kotoba-Whisper v2 / Large-v3)
- Mode "tempel lirik resmi": AI hanya mengatur timing
- Romaji otomatis yang bisa diedit
- Ekspor TXT, LRC (Jepang & romaji), dan SRT

## Cara pakai (Windows 10/11 64-bit)
1. Unduh **ChikaIdolStudio-Windows.zip** di bawah, lalu ekstrak.
2. Buka folder `ChikaIdolStudio` dan jalankan **ChikaIdolStudio.exe**. Kalau muncul SmartScreen, klik **More info → Run anyway**.
3. Pemakaian pertama mengunduh model AI (sekitar 0,5–3 GB). Setelah itu bisa dipakai offline.

Minimal RAM 8 GB. GPU NVIDIA tidak wajib (tanpa GPU prosesnya lebih lama).

> Gunakan hanya lagu yang boleh kamu pakai. Mengunduh dari YouTube menjadi tanggung jawab pengguna.
