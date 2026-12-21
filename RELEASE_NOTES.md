**Versi beta pertama.** Aplikasinya sudah lolos uji otomatis di Windows, tapi belum banyak dicoba dengan lagu sungguhan. Kalau menemukan masalah, laporkan di tab [Issues](https://github.com/bedaunik/coverstudio/issues).

## Fitur
- Input dari link YouTube atau file audio/video
- Pisah vokal dan instrumen (MDX-Net ringan atau BS-Roformer kualitas tinggi), hasil WAV + MP3
- Lirik Jepang otomatis dengan Whisper, model bisa dipilih (Small / Medium / Large-v3 Turbo / Kotoba-Whisper v2 / Large-v3)
- Mode "tempel lirik resmi": AI hanya mengatur timing
- Romaji otomatis yang bisa diedit
- Ekspor TXT, LRC (Jepang & romaji), dan SRT

## Cara pakai (Windows 10/11 64-bit)
1. Unduh **CoverStudio-Windows.zip** di bawah, lalu ekstrak.
2. Buka folder `CoverStudio` dan jalankan **CoverStudio.exe**. Kalau muncul SmartScreen, klik **More info → Run anyway**.
3. Pemakaian pertama mengunduh model AI (sekitar 0,5–3 GB). Setelah itu bisa dipakai offline.

Minimal RAM 8 GB. GPU NVIDIA tidak wajib (tanpa GPU prosesnya lebih lama).

> Gunakan hanya lagu yang boleh kamu pakai. Mengunduh dari YouTube menjadi tanggung jawab pengguna.
