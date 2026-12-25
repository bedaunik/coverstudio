![Chika Idol Studio](img/banner.png)

# Panduan Chika Idol Studio

Panduan lengkap memakai Chika Idol Studio: dari instal sampai mendapatkan file instrumen, lirik Jepang, dan romaji yang siap dipakai untuk perform cover.

**Daftar isi**
1. [Instal](#1-instal)
2. [Kenali tampilannya](#2-kenali-tampilannya)
3. [Memproses lagu](#3-memproses-lagu)
4. [Memilih model](#4-memilih-model)
5. [Mode lirik](#5-mode-lirik)
6. [Hasil dan cara mengeditnya](#6-hasil-dan-cara-mengeditnya)
7. [Tips supaya hasilnya bagus](#7-tips-supaya-hasilnya-bagus)
8. [Kalau ada masalah](#8-kalau-ada-masalah)
9. [Menghapus aplikasi](#9-menghapus-aplikasi)

![Cara kerja](img/alur.png)

---

## 1. Instal

**Kebutuhan:** Windows 10/11 64-bit, RAM minimal 8 GB, ruang kosong sekitar 5 GB. GPU NVIDIA membuat proses jauh lebih cepat, tapi tidak wajib.

1. Buka halaman [Releases](https://github.com/bedaunik/coverstudio/releases) dan unduh **ChikaIdolStudio-Windows.zip** dari versi terbaru.
2. Klik kanan file zip → **Extract All…** Simpan di tempat yang mudah ditemukan, misalnya `D:\Aplikasi\`.
3. Buka folder `ChikaIdolStudio`, lalu klik dua kali **ChikaIdolStudio.exe**.
4. Kalau muncul layar biru **"Windows protected your PC"**, klik **More info → Run anyway**. Peringatan ini muncul karena aplikasinya belum ditandatangani secara digital, bukan karena berbahaya. Kode lengkapnya bisa dicek di repo ini.

> **Penting:** jangan pindahkan `ChikaIdolStudio.exe` sendirian keluar dari foldernya. Aplikasi butuh semua file di folder itu. Kalau mau shortcut di Desktop, klik kanan file .exe → **Send to → Desktop (create shortcut)**.

---

## 2. Kenali tampilannya

![Halaman awal](img/01_halaman_awal.png)

| Bagian | Fungsinya |
|---|---|
| **1. Lagu** | Tempel link YouTube atau klik **Pilih file** untuk memakai file dari komputer (MP3, WAV, FLAC, M4A, MP4, dan lain-lain). |
| **Update yt-dlp** | Memperbarui komponen pengunduh YouTube. Tekan ini kalau link YouTube tiba-tiba gagal. |
| **2. Pemisah vokal** | Pilih model AI untuk memisahkan vokal dari musik. Centang **Buat juga MP3** kalau butuh file MP3 selain WAV. |
| **3. Lirik** | Pilih model Whisper untuk menulis lirik, lalu pilih mode lirik (lihat [bagian 5](#5-mode-lirik)). |
| **4. Simpan ke** | Folder tempat hasil disimpan. Setiap lagu dibuatkan subfolder sendiri. |
| **Pojok kanan atas** | Menunjukkan apakah GPU NVIDIA terdeteksi atau aplikasi berjalan dengan CPU. |

Pilihan model, mode lirik, dan folder hasil diingat otomatis untuk pemakaian berikutnya.

---

## 3. Memproses lagu

1. Tempel link YouTube di kolom **Lagu**, atau klik **Pilih file**.
2. Cek pilihan model dan mode lirik. Untuk percobaan pertama, pengaturan bawaan sudah cukup.
3. Klik **Proses**.

![Sedang proses](img/03_sedang_proses.png)

Selama proses berjalan, progress bar dan status menunjukkan langkah yang sedang dikerjakan. Klik **Batalkan** untuk berhenti. Pembatalan terjadi setelah langkah yang sedang berjalan selesai, jadi mungkin perlu menunggu sebentar.

**Pemakaian pertama lebih lama** karena model AI diunduh dulu. Ukurannya sekitar 50–650 MB untuk pemisah vokal dan 0,5–3 GB untuk Whisper, tergantung model yang dipilih. Progres unduhan tampil dalam MB dan persen. Setelah terunduh, model disimpan dan aplikasi bisa dipakai tanpa internet (kecuali untuk link YouTube).

**Perkiraan waktu untuk satu lagu sekitar 4 menit**, setelah model terunduh:

| | Dengan GPU NVIDIA | Hanya CPU |
|---|---|---|
| Model ringan (MDX-Net + Large-v3 Turbo) | ±1 menit | ±3–8 menit |
| Model kualitas tinggi (BS-Roformer + Large-v3) | ±2 menit | bisa 15–30 menit |

Angka ini hanya gambaran kasar dan sangat tergantung spesifikasi komputer.

---

## 4. Memilih model

### Pemisah vokal

| Pilihan | Kapan dipakai |
|---|---|
| **Ringan: MDX-Net Inst HQ 3** (bawaan) | Pilihan aman untuk kebanyakan lagu. Cepat walau tanpa GPU. |
| **Ringan: MDX-Net Karaoke 2** | Khusus karaoke. Backing vocal kadang ikut tersisa di instrumen, yang justru bisa membantu saat perform. |
| **Kualitas tinggi: BS-Roformer** | Instrumen paling bersih. Pakai kalau hasil MDX-Net masih menyisakan suara vokal samar. Lambat tanpa GPU. |

### Whisper (penulis lirik)

| Pilihan | Ukuran | Catatan |
|---|---|---|
| Small | ~480 MB | Paling ringan, tapi untuk lagu Jepang sering banyak salah |
| Medium | ~1,5 GB | Ringan dan cukup layak |
| **Large-v3 Turbo** (bawaan) | ~1,6 GB | Paling seimbang antara akurasi dan kecepatan |
| Kotoba-Whisper v2 | ~1,5 GB | Dilatih khusus untuk bahasa Jepang. Layak dicoba kalau Turbo kurang akurat |
| Large-v3 | ~3 GB | Paling akurat, paling lambat. Sebaiknya pakai GPU |

Di bawah menu model ada keterangan apakah model itu **sudah diunduh** atau belum.

---

## 5. Mode lirik

| Mode | Hasil |
|---|---|
| **AI menulis lirik sendiri** | Whisper mendengarkan vokal lalu menuliskan liriknya. Praktis, tapi **selalu cek ulang**, karena nyanyian jauh lebih sulit dikenali daripada ucapan biasa. |
| **Saya tempel lirik resmi** | Paling akurat. Teks lirik diambil dari yang kamu tempel, dan AI hanya menghitung kapan setiap baris dinyanyikan. |
| **Instrumen saja, tanpa lirik** | Hanya memisahkan vokal. Paling cepat. |

### Menempel lirik resmi

![Mode tempel lirik](img/02_mode_tempel_lirik.png)

Pilih **Saya tempel lirik resmi**, lalu tempel liriknya di kotak yang muncul. Supaya timing-nya pas:

- **Satu baris = satu baris lirik** yang dinyanyikan.
- Hapus label seperti `[Chorus]`, `(×2)`, atau nama member.
- Tempel **lirik bahasa Jepang saja**, jangan campur dengan romaji atau terjemahan. Romaji dibuat otomatis.
- Kalau bagian reff diulang di lagu, tulis ulang barisnya sebanyak lagu menyanyikannya.

Sumber lirik resmi bisa dari booklet CD, situs resmi grup, atau layanan lirik berlisensi.

---

## 6. Hasil dan cara mengeditnya

![Hasil](img/04_hasil_lirik.png)

Setelah selesai, lirik Jepang dan romaji tampil berdampingan dan **bisa diedit langsung**.

- **Buat ulang romaji dari lirik Jepang**: dipakai setelah kamu membetulkan lirik Jepangnya.
- **Simpan perubahan lirik**: menyimpan ulang semua file lirik (TXT, LRC, SRT) dengan isi yang sudah diedit.
- **Buka folder**: langsung membuka folder hasil lagu itu.

Kalau jumlah baris lirik Jepang diubah (ditambah atau dihapus), timing tiap baris dihitung ulang otomatis.

### File yang dihasilkan

Setiap lagu punya folder sendiri di dalam folder hasil:

| File | Isi dan kegunaan |
|---|---|
| `instrumental.wav` | Instrumen kualitas penuh. Pakai ini untuk perform. |
| `instrumental.mp3` | Instrumen versi MP3 320 kbps, lebih kecil untuk dikirim lewat chat. |
| `vocals.wav` | Vokal saja. Berguna untuk latihan mengikuti nada dan napas penyanyi asli. |
| `lirik.txt` | Lirik Jepang, romaji, dan versi berdampingan. Enak untuk dicetak. |
| `lirik_jepang.lrc` / `lirik_romaji.lrc` | Lirik berwaktu untuk pemutar musik yang mendukung LRC. Taruh di folder yang sama dengan file audio dan beri nama yang sama. |
| `lirik.srt` | Subtitle Jepang + romaji. Bisa dimasukkan ke VLC, CapCut, Premiere, atau editor video lain untuk membuat video karaoke. |

---

## 7. Tips supaya hasilnya bagus

- **Mulai dari audio berkualitas tinggi.** File WAV/FLAC atau video resmi beresolusi tinggi menghasilkan instrumen yang jauh lebih bersih daripada MP3 kualitas rendah.
- **Masih ada sisa vokal samar?** Ulangi dengan **BS-Roformer**.
- **Lirik banyak yang salah?** Coba **Kotoba-Whisper v2** atau **Large-v3**, atau pakai mode **tempel lirik resmi**.
- **Cek bacaan kanji.** Lagu sering memakai bacaan khusus yang tidak bisa ditebak otomatis, misalnya 本気 dibaca *maji* atau 運命 dibaca *sadame*. Betulkan langsung di kolom romaji.
- **Pakai hanya lagu yang boleh kamu gunakan.** Untuk perform di event, izin membawakan lagu biasanya diurus penyelenggara atau venue.

---

## 8. Kalau ada masalah

![Jika gagal](img/05_jika_gagal.png)

Kalau proses gagal, pesan error muncul di bawah tombol **Proses**, disertai tombol **Buka folder log**.

| Masalah | Coba ini |
|---|---|
| Link YouTube gagal ("Video unavailable", "Sign in to confirm", dll.) | Klik **Update yt-dlp**, lalu coba lagi. Kalau videonya privat, dibatasi usia, atau dibatasi wilayah, unduh audionya dengan cara lain lalu pakai **Pilih file**. |
| Muncul "Windows protected your PC" | Klik **More info → Run anyway** (lihat [bagian 1](#1-instal)). |
| Antivirus memblokir aplikasi | Beberapa antivirus curiga pada aplikasi yang belum ditandatangani. Tambahkan folder `ChikaIdolStudio` ke pengecualian antivirus. |
| Unduhan model berhenti atau gagal | Cek koneksi internet, lalu klik **Proses** lagi. |
| Prosesnya sangat lama | Normal kalau tanpa GPU, apalagi dengan model kualitas tinggi. Pakai MDX-Net + Large-v3 Turbo untuk hasil yang lebih cepat. |
| Komputer jadi lambat atau aplikasi tertutup sendiri | RAM kemungkinan tidak cukup. Tutup aplikasi lain, lalu pakai model yang lebih ringan (Medium atau Small). |
| Lirik kosong atau hanya sebagian | Lagu dengan vokal yang sangat pelan atau banyak efek memang sulit dikenali. Pakai mode **tempel lirik resmi**. |

**Melaporkan bug:** klik **Buka folder log**, lalu buat laporan di tab [Issues](https://github.com/bedaunik/coverstudio/issues) dengan melampirkan file `app.log`. Ceritakan juga langkah yang kamu lakukan sebelum error muncul.

---

## 9. Menghapus aplikasi

1. Hapus folder `ChikaIdolStudio` (tempat file .exe).
2. Untuk menghapus model AI dan pengaturan (bisa beberapa GB), hapus juga folder `%LOCALAPPDATA%\ChikaIdolStudio`. Caranya: tekan **Win + R**, ketik `%LOCALAPPDATA%`, lalu tekan Enter.

File hasil (instrumen dan lirik) di folder hasil **tidak ikut terhapus**.
