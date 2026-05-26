# 📊 SNBT Database Management System
**Mini Project — Database untuk Sains Data | TA 2025–2026 | Kelompok A-8**

> Analisis Kecenderungan Hasil Ujian SNBT Berdasarkan Data Operasional Pelaksanaan Ujian

---

## 👥 Anggota Kelompok

| Nama | NPM |
|------|-----|
| Anello Absar | 2406484196 |
| Adrian Dwi Mahendra | 2406358516 |
| Ruben Gian Agustin | 2406484340 |
| Satriyo Nur Hidayat | 2406484334 |

---

## 🗂️ Struktur Entitas

| Entitas | Keterangan |
|---------|-----------|
| `peserta` | Data peserta SNBT (NISN, nama, angkatan, dll.) |
| `pengawas` | Pengawas ujian yang ditugaskan di lokasi |
| `lokasi` | Ruang & gedung tempat ujian berlangsung |
| `universitas` | Perguruan tinggi negeri yang terdaftar |
| `program_studi` | Program studi per universitas (kuota, jenjang) |
| `sesi` | Sesi ujian (Sesi 1 / Sesi 2) |
| `pendaftaran` | Proses pendaftaran peserta ke ujian |
| `pilihan_prodi` | Pilihan program studi (maks. 2 pilihan) |
| `hasil_ujian` | Skor dan status kelulusan peserta |

---

## ✅ Fitur GUI

| Modul | Fitur |
|-------|-------|
| **Dashboard** | Statistik ringkas, chart kelulusan per univ, rata-rata skor per angkatan |
| **Peserta** | Tambah, edit, hapus, cari, filter angkatan |
| **Universitas** | Tambah, edit, hapus, cari |
| **Program Studi** | Tambah, edit, hapus, filter jenjang & universitas |
| **Lokasi Ujian** | Tambah, hapus, cari |
| **Pengawas** | Tambah, hapus, cari |
| **Pendaftaran** | Tambah, hapus, filter sesi |
| **Hasil Ujian** | Tambah, filter status/universitas/skor |
| **Analisis (8 Query)** | Semua query SQL wajib + chart interaktif |

---

## 📋 8 Query SQL Wajib

| # | Klausa | Deskripsi |
|---|--------|-----------|
| 1 | `SELECT … WHERE` | Peserta berdasarkan angkatan tertentu |
| 2 | `JOIN` (5 tabel) | Detail pendaftaran lengkap |
| 3 | `GROUP BY + COUNT` | Jumlah peserta per universitas |
| 4 | `GROUP BY + AVG` | Rata-rata skor per program studi |
| 5 | `ORDER BY` | Ranking peserta berdasarkan skor |
| 6 | `GROUP BY + COUNT + WHERE` | Peserta lulus per program studi |
| 7 | `SUM + GROUP BY` | Total kuota vs peminat per universitas |
| 8 | `AVG + MAX + MIN` | Distribusi skor per angkatan (insight) |

---

## 🚀 Cara Menjalankan

### Prasyarat
- Python 3.9+
- pip

### Instalasi

```bash
# 1. Clone repository
git clone https://github.com/<username>/snbt-database.git
cd snbt-database

# 2. (Opsional) Buat virtual environment
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows

# 3. Install dependensi
pip install -r requirements.txt

# 4. Jalankan aplikasi
#    Database dan data sampel akan dibuat otomatis saat pertama kali dijalankan
python app.py
```

### Buka di browser
```
http://127.0.0.1:5000
```

### (Opsional) Seed ulang data
```bash
python seed_data.py
```

---

## 🗄️ Skema Database

Database menggunakan **SQLite** (file `snbt.db`), dibuat otomatis dari `schema.sql` saat aplikasi dijalankan pertama kali.

```
universitas ──< lokasi ──< pengawas
     │
     └──< program_studi ──< pilihan_prodi >──< pendaftaran
                                                    │
                                              peserta (1:1)
                                                    │
                                              sesi   (M:1)
                                                    │
                                              hasil_ujian (1:1)
```

---

## 📁 Struktur File

```
snbt_utbk/
├── app.py              ← Aplikasi Flask utama
├── schema.sql          ← DDL: CREATE TABLE
├── seed_data.py        ← Generator data sampel
├── requirements.txt    ← Dependensi Python
├── snbt.db             ← SQLite database (dibuat otomatis)
├── templates/
│   ├── base.html           ← Layout + sidebar + navbar
│   ├── index.html          ← Dashboard
│   ├── peserta.html        ← Daftar peserta
│   ├── form_peserta.html   ← Form tambah/edit peserta
│   ├── universitas.html    ← Daftar universitas
│   ├── form_universitas.html
│   ├── program_studi.html
│   ├── form_prodi.html
│   ├── lokasi.html
│   ├── form_lokasi.html
│   ├── pengawas.html
│   ├── form_pengawas.html
│   ├── pendaftaran.html
│   ├── form_pendaftaran.html
│   ├── hasil_ujian.html
│   ├── form_hasil.html
│   └── analisis.html       ← 8 Query SQL + chart insight
└── README.md
```

---

## 🛠️ Teknologi

| Layer | Teknologi |
|-------|-----------|
| Backend | Python 3 + Flask |
| Database | SQLite 3 |
| Frontend | Bootstrap 5, Bootstrap Icons |
| Tabel interaktif | DataTables |
| Chart | Chart.js 4 |

---

## 📜 Lisensi

Proyek ini dibuat untuk keperluan akademik mata kuliah **Database untuk Sains Data** — Universitas Indonesia, Semester Genap TA 2025–2026.
