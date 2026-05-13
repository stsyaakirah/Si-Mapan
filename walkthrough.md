# 📚 Panduan Lengkap SI-MAPAN
## Untuk Pemula: Cara Menjalankan & Memahami Proyek

---

## 🎯 Intinya: Hanya 1 Perintah untuk Menjalankan!

```powershell
cd d:\Project\MKA\SPKC\SiMapan
python run.py
```

Lalu buka browser → ketik: **http://127.0.0.1:5000**

> **Itu saja!** Tidak perlu npm, tidak perlu compile JavaScript, tidak perlu setup tambahan.

---

## 🗂️ Hierarki Proyek (Penjelasan Sederhana)

Bayangkan seperti sebuah **restoran**:

```
SiMapan/                        ← Folder utama proyek
│
├── run.py                      ← 🚪 PINTU MASUK — file yang dijalankan
├── config.py                   ← ⚙️ PENGATURAN (database, API key, dll)
├── .env                        ← 🔑 FILE RAHASIA (password, API key)
├── requirements.txt            ← 📦 DAFTAR LIBRARY Python yang dibutuhkan
│
├── static/                     ← 🎨 FILE STATIS (langsung ke browser)
│   ├── css/
│   │   └── style.css           ← Tampilan visual (warna, font, layout)
│   └── js/
│       ├── wizard.js           ← Logika form 7-langkah
│       └── dashboard.js        ← Logika grafik & tombol di hasil analisis
│
└── app/                        ← 🏗️ INTI APLIKASI
    ├── __init__.py             ← Merakit semua bagian jadi satu aplikasi
    │
    ├── models/                 ← 🗄️ STRUKTUR DATABASE
    │   ├── user.py             ← Tabel pengguna (username, email, password)
    │   └── analysis.py        ← Tabel hasil analisis bisnis
    │
    ├── routes/                 ← 🛣️ ALAMAT URL (seperti jalan)
    │   ├── auth.py             ← /auth/login, /auth/register, /auth/logout
    │   ├── main.py             ← /, /analyze, /result/<id>, /history
    │   └── api.py              ← /api/analysis/submit, /api/analysis/<id>/export-pdf
    │
    ├── services/               ← 🧠 LOGIKA BISNIS (otak sistem)
    │   ├── ahp.py              ← Perhitungan bobot AHP
    │   ├── topsis.py           ← Ranking strategi TOPSIS
    │   ├── financial.py        ← Hitung BEP & ROI
    │   └── claude_service.py  ← Integrasi AI (mock/real)
    │
    └── templates/              ← 🖼️ TAMPILAN HTML (yang dilihat user)
        ├── base.html           ← Template induk (navbar, footer)
        ├── index.html          ← Halaman beranda
        ├── wizard.html         ← Form analisis 7-langkah
        ├── dashboard.html      ← Hasil analisis lengkap
        ├── history.html        ← Riwayat analisis
        ├── report_print.html   ← Laporan untuk di-print/export PDF
        ├── auth/
        │   ├── login.html
        │   └── register.html
        └── errors/
            ├── 404.html        ← Halaman "tidak ditemukan"
            └── 500.html        ← Halaman "error server"
```

---

## 🔄 Cara Kerja Sistem (Alur Data)

```
Browser User
    │
    │  1. User ketik URL / klik tombol
    ▼
routes/ (auth.py / main.py / api.py)
    │
    │  2. Route menentukan "siapa yang handle?"
    ▼
services/ (ahp.py / topsis.py / financial.py / claude_service.py)
    │
    │  3. Hitung AHP, TOPSIS, BEP, ROI, AI
    ▼
models/ (analysis.py / user.py)
    │
    │  4. Simpan/ambil data dari database SQLite
    ▼
templates/ (*.html)
    │
    │  5. Render halaman HTML dengan data hasil perhitungan
    ▼
Browser User (melihat hasilnya)
```

---

## ❓ Tentang JavaScript (js/)

> "Saya tidak pernah menggunakan JavaScript" — **Tidak perlu khawatir!**

JavaScript di proyek ini hanya bertugas untuk **hal-hal kecil di browser**:

| File | Tugasnya |
|------|---------|
| `wizard.js` | Berpindah antar step (1→2→3...), validasi form, format angka Rupiah |
| `dashboard.js` | Menggambar grafik (radar chart, bar chart), tombol hapus analisis |

**Python (Flask) yang mengerjakan semua logika berat** — perhitungan matematika, database, AI. JavaScript hanya memperindah tampilan.

---

## 🧪 Cara Testing (Langkah demi Langkah)

### Langkah 0: Pastikan library Python sudah terinstall
```powershell
cd d:\Project\MKA\SPKC\SiMapan
pip install -r requirements.txt
```

### Langkah 1: Jalankan aplikasi
```powershell
python run.py
```

Anda akan melihat output seperti:
```
* Running on http://127.0.0.1:5000
* Debug mode: on
```

> ⚠️ **Biarkan terminal ini tetap terbuka!** Jangan ditutup selama testing.

### Langkah 2: Buka browser
Ketik di address bar: **http://127.0.0.1:5000**

### Langkah 3: Daftar akun baru
1. Klik **"Daftar Gratis"**
2. Isi Username, Email, Password
3. Klik daftar → otomatis login

### Langkah 4: Mulai analisis
1. Klik **"Mulai Analisis Sekarang"**
2. Isi 7 langkah form (Step 1-7)
3. Klik **"🚀 Jalankan Analisis Sekarang"**
4. Tunggu sekitar 3-5 detik
5. Otomatis redirect ke halaman hasil

### Langkah 5: Lihat hasil & fitur
- Lihat **Radar Chart** skor per dimensi
- Lihat **Ranking TOPSIS** strategi bisnis
- Baca **Rekomendasi AI**
- Lihat **Business Model Canvas** (bisa di-edit!)
- Klik **"📄 Export Laporan PDF"** → buka halaman laporan → klik "Cetak"
- Cek **"Riwayat"** di navbar untuk melihat analisis tersimpan

### Langkah 6: Stop aplikasi
Tekan `Ctrl + C` di terminal untuk menghentikan server.

---

## 🔧 Jika Ada Error

### Error: "ModuleNotFoundError"
```powershell
pip install -r requirements.txt
```

### Error: "Port already in use"
```powershell
# Ganti port di run.py, atau
# Cari dan kill proses yang pakai port 5000
```

### Database reset (mulai dari awal)
```powershell
# Hapus file database
Remove-Item d:\Project\MKA\SPKC\SiMapan\instance\simapan.db
# Jalankan ulang — database dibuat otomatis
python run.py
```

---

## 📝 Teknologi yang Digunakan

| Teknologi | Digunakan untuk | Perlu dipelajari? |
|-----------|----------------|-------------------|
| **Python** | Backend, logika, database | ✅ Sudah tahu |
| **Flask** | Web framework Python | Dasar sudah cukup |
| **SQLite** | Database (file `simapan.db`) | Otomatis, tidak perlu setup |
| **HTML** | Struktur halaman web | Dasar sudah cukup |
| **CSS** | Tampilan/styling | `style.css` sudah jadi |
| **JavaScript** | Interaksi browser | Tidak perlu edit untuk testing |
| **Chart.js** | Library grafik (CDN) | Otomatis dari internet |

---

## 💡 Tips

1. **Jika form tidak bisa submit** → pastikan semua field berbintang (*) terisi
2. **Jika grafik tidak muncul** → pastikan ada koneksi internet (Chart.js dari CDN)
3. **Untuk mengaktifkan AI asli** → isi `CLAUDE_API_KEY` di file `.env`
4. **Untuk melihat log error** → lihat output di terminal saat menjalankan `python run.py`
