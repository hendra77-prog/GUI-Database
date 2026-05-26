"""
seed_data.py — Populate the SNBT database with sample (generated) data.
Run once after initializing the schema:
    python seed_data.py
"""

import sqlite3
import random
from datetime import date, timedelta

DB = "snbt.db"

# ── helpers ───────────────────────────────────────────────────────────────────
def conn():
    c = sqlite3.connect(DB)
    c.execute("PRAGMA foreign_keys = ON")
    return c


def rand_date(start: date, end: date) -> str:
    delta = (end - start).days
    return (start + timedelta(days=random.randint(0, delta))).isoformat()


# ── master data ───────────────────────────────────────────────────────────────
UNIVERSITAS = [
    ("UI001",  "Universitas Indonesia",                   "Depok, Jawa Barat 16424"),
    ("UGM001", "Universitas Gadjah Mada",                 "Bulaksumur, Yogyakarta 55281"),
    ("ITB001", "Institut Teknologi Bandung",               "Jl. Ganesha No. 10, Bandung 40132"),
    ("ITS001", "Institut Teknologi Sepuluh Nopember",     "Sukolilo, Surabaya 60111"),
    ("UNAIR",  "Universitas Airlangga",                   "Kampus C, Mulyorejo, Surabaya 60115"),
]

LOKASI = [
    ("LOK001", "Ruang A-101", "Gedung Rektorat",      "UI001"),
    ("LOK002", "Ruang B-202", "Gedung Teknik",         "UI001"),
    ("LOK003", "Ruang C-301", "Gedung FMIPA",          "UGM001"),
    ("LOK004", "Ruang D-102", "Gedung Pusat",          "UGM001"),
    ("LOK005", "Ruang E-201", "Gedung Labtek",         "ITB001"),
    ("LOK006", "Ruang F-103", "Gedung GKU",            "ITB001"),
    ("LOK007", "Ruang G-204", "Gedung ITS Tower",      "ITS001"),
    ("LOK008", "Ruang H-105", "Gedung BPPU",           "ITS001"),
    ("LOK009", "Ruang I-301", "Gedung Dharmawangsa",   "UNAIR"),
    ("LOK010", "Ruang J-202", "Gedung Airlangga Hall", "UNAIR"),
]

PENGAWAS = [
    ("PGW001", "Budi Santoso",       "LOK001"),
    ("PGW002", "Siti Rahayu",        "LOK002"),
    ("PGW003", "Ahmad Fauzi",        "LOK003"),
    ("PGW004", "Dewi Lestari",       "LOK004"),
    ("PGW005", "Rizki Pratama",      "LOK005"),
    ("PGW006", "Nur Hidayah",        "LOK006"),
    ("PGW007", "Hendra Wijaya",      "LOK007"),
    ("PGW008", "Fitriani Putri",     "LOK008"),
    ("PGW009", "Agus Kurniawan",     "LOK009"),
    ("PGW010", "Melinda Susanti",    "LOK010"),
]

SESI = [
    (1, "Sesi 1: 06.45 – 10.30 WIB"),
    (2, "Sesi 2: 12.30 – 16.15 WIB"),
]

PROGRAM_STUDI = [
    # UI
    ("PRD001", "Ilmu Komputer",              "S-1", 80,  "UI001"),
    ("PRD002", "Statistika",                 "S-1", 60,  "UI001"),
    ("PRD003", "Matematika",                 "S-1", 50,  "UI001"),
    ("PRD004", "Sistem Informasi",           "D-4", 70,  "UI001"),
    # UGM
    ("PRD005", "Teknik Informatika",         "S-1", 90,  "UGM001"),
    ("PRD006", "Ilmu Komputer",              "S-1", 75,  "UGM001"),
    ("PRD007", "Statistika",                 "S-1", 55,  "UGM001"),
    ("PRD008", "Teknologi Informasi",        "D-4", 65,  "UGM001"),
    # ITB
    ("PRD009", "Teknik Informatika",         "S-1", 100, "ITB001"),
    ("PRD010", "Matematika",                 "S-1", 60,  "ITB001"),
    ("PRD011", "Fisika",                     "S-1", 50,  "ITB001"),
    ("PRD012", "Teknik Elektro",             "S-1", 80,  "ITB001"),
    # ITS
    ("PRD013", "Teknik Informatika",         "S-1", 85,  "ITS001"),
    ("PRD014", "Sistem Informasi",           "S-1", 70,  "ITS001"),
    ("PRD015", "Teknik Komputer",            "D-4", 60,  "ITS001"),
    # UNAIR
    ("PRD016", "Ilmu Komputer",              "S-1", 55,  "UNAIR"),
    ("PRD017", "Sistem Informasi",           "S-1", 65,  "UNAIR"),
    ("PRD018", "Manajemen Informatika",      "D-3", 50,  "UNAIR"),
]

NAMA_DEPAN = [
    "Andi", "Budi", "Citra", "Dina", "Eko", "Fajar", "Gita", "Hani",
    "Ivan", "Julia", "Kevin", "Lina", "Mira", "Nanda", "Omar", "Putri",
    "Reza", "Sari", "Tomi", "Umar", "Vina", "Wahyu", "Xena", "Yogi", "Zara",
    "Arya", "Bagas", "Cantika", "Diki", "Elsa", "Fauzan", "Galih", "Hendra",
    "Indra", "Joko", "Kamila", "Lutfi", "Maya", "Niko", "Okta",
]
NAMA_BELAKANG = [
    "Santoso", "Rahayu", "Pratama", "Lestari", "Wijaya", "Susanti", "Kurniawan",
    "Putri", "Saputra", "Dewi", "Nugroho", "Wati", "Hidayat", "Sari", "Utomo",
    "Purnama", "Setiawan", "Maharani", "Fadillah", "Prabowo",
]
SEKOLAH = [
    "SMAN 1 Jakarta", "SMAN 3 Bandung", "SMAN 5 Surabaya", "SMAN 2 Yogyakarta",
    "SMAN 1 Depok", "MAN 1 Jakarta", "SMAN 7 Surabaya", "SMAN 4 Bogor",
    "SMA Labschool Jakarta", "SMAN 8 Bandung", "SMA Taruna Nusantara",
    "SMAN 1 Malang", "SMAN 3 Surabaya", "SMA Pradita Dirgantara",
    "SMAN 2 Semarang", "SMAN 1 Medan", "SMAN 5 Bekasi", "SMAN 2 Tangerang",
]
KOTA = [
    "Jakarta Selatan", "Bandung", "Surabaya", "Yogyakarta", "Depok",
    "Bogor", "Bekasi", "Tangerang", "Semarang", "Medan", "Malang",
]


def generate_peserta(n: int = 60):
    result = []
    nisn_set = set()
    for i in range(n):
        nisn = random.randint(1000000000, 9999999999)
        while nisn in nisn_set:
            nisn = random.randint(1000000000, 9999999999)
        nisn_set.add(nisn)
        nama  = f"{random.choice(NAMA_DEPAN)} {random.choice(NAMA_BELAKANG)}"
        lahir = rand_date(date(2005, 1, 1), date(2008, 12, 31))
        sekolah = random.choice(SEKOLAH)
        alamat  = f"Jl. Merdeka No. {random.randint(1,200)}, {random.choice(KOTA)}"
        angkatan = random.choices([2024, 2025, 2026], weights=[20, 50, 30])[0]
        result.append((nisn, nama, lahir, sekolah, alamat, angkatan))
    return result


def generate_pendaftaran(peserta_rows):
    result = []
    lokasi_ids  = [l[0] for l in LOKASI]
    tgl_ujian_range  = (date(2026, 4, 21), date(2026, 4, 30))
    tgl_daftar_range = (date(2026, 3, 25), date(2026, 4, 7))
    for i, p in enumerate(peserta_rows):
        no_pend = f"REG{str(i+1).zfill(5)}"
        nisn    = p[0]
        id_lok  = random.choice(lokasi_ids)
        no_sesi = random.choice([1, 2])
        tgl_u   = rand_date(*tgl_ujian_range)
        tgl_d   = rand_date(*tgl_daftar_range)
        result.append((no_pend, nisn, id_lok, no_sesi, tgl_u, tgl_d))
    return result


def generate_pilihan_prodi(pendaftaran_rows):
    result = []
    prodi_ids = [p[0] for p in PROGRAM_STUDI]
    for pend in pendaftaran_rows:
        no_pend  = pend[0]
        n_pilihan = random.choice([1, 2])
        chosen   = random.sample(prodi_ids, n_pilihan)
        for idx, prodi_id in enumerate(chosen, start=1):
            result.append((no_pend, prodi_id, idx))
    return result


def generate_hasil_ujian(pendaftaran_rows, pilihan_prodi_rows):
    # Build mapping: no_pendaftaran -> list of (prodi_id, pilihan_ke)
    pil_map: dict[str, list] = {}
    for row in pilihan_prodi_rows:
        pil_map.setdefault(row[0], []).append((row[1], row[2]))

    result = []
    for i, pend in enumerate(pendaftaran_rows):
        no_pend = pend[0]
        id_hasil = f"HSL{str(i+1).zfill(5)}"
        skor    = round(random.uniform(400, 900), 2)

        # Lulus jika skor >= 600 dan ada pilihan prodi
        pilihan = pil_map.get(no_pend, [])
        if skor >= 600 and pilihan:
            status  = "Lulus"
            # Prodi yang diterima = pilihan pertama yg kuotanya mencukupi
            id_prodi = sorted(pilihan, key=lambda x: x[1])[0][0]
        else:
            status   = "Tidak Lulus"
            id_prodi = None

        result.append((id_hasil, no_pend, skor, status, id_prodi))
    return result


# ── main ─────────────────────────────────────────────────────────────────────
def seed():
    c = conn()
    cur = c.cursor()

    # Clear old data (ordered by FK dependency)
    for tbl in [
        "hasil_ujian", "pilihan_prodi", "pendaftaran",
        "peserta", "pengawas", "lokasi",
        "program_studi", "universitas", "sesi",
    ]:
        cur.execute(f"DELETE FROM {tbl}")

    cur.executemany("INSERT INTO universitas VALUES (?,?,?)", UNIVERSITAS)
    cur.executemany("INSERT INTO lokasi     VALUES (?,?,?,?)", LOKASI)
    cur.executemany("INSERT INTO pengawas   VALUES (?,?,?)", PENGAWAS)
    cur.executemany("INSERT INTO sesi       VALUES (?,?)", SESI)
    cur.executemany("INSERT INTO program_studi VALUES (?,?,?,?,?)", PROGRAM_STUDI)

    peserta_rows     = generate_peserta(60)
    pendaftaran_rows = generate_pendaftaran(peserta_rows)
    pilihan_rows     = generate_pilihan_prodi(pendaftaran_rows)
    hasil_rows       = generate_hasil_ujian(pendaftaran_rows, pilihan_rows)

    cur.executemany("INSERT INTO peserta          VALUES (?,?,?,?,?,?)", peserta_rows)
    cur.executemany("INSERT INTO pendaftaran      VALUES (?,?,?,?,?,?)", pendaftaran_rows)
    cur.executemany("INSERT INTO pilihan_prodi    VALUES (?,?,?)", pilihan_rows)
    cur.executemany("INSERT INTO hasil_ujian      VALUES (?,?,?,?,?)", hasil_rows)

    c.commit()
    c.close()

    print(f"✅  Seed selesai:")
    print(f"    universitas   : {len(UNIVERSITAS)}")
    print(f"    lokasi        : {len(LOKASI)}")
    print(f"    pengawas      : {len(PENGAWAS)}")
    print(f"    program_studi : {len(PROGRAM_STUDI)}")
    print(f"    peserta       : {len(peserta_rows)}")
    print(f"    pendaftaran   : {len(pendaftaran_rows)}")
    print(f"    pilihan_prodi : {len(pilihan_rows)}")
    print(f"    hasil_ujian   : {len(hasil_rows)}")


if __name__ == "__main__":
    seed()
