-- ============================================================
-- SCHEMA DATABASE SNBT (Seleksi Nasional Berdasarkan Tes)
-- Kelompok A-8 | Database untuk Sains Data TA 2025-2026
-- ============================================================

PRAGMA foreign_keys = ON;

-- Tabel universitas
CREATE TABLE IF NOT EXISTS universitas (
    id_univ     VARCHAR(10)  PRIMARY KEY NOT NULL,
    nama_univ   VARCHAR(100) NOT NULL,
    alamat_univ VARCHAR(200) NOT NULL
);

-- Tabel lokasi (tempat ujian)
CREATE TABLE IF NOT EXISTS lokasi (
    id_lokasi  VARCHAR(10)  PRIMARY KEY NOT NULL,
    nama_ruang VARCHAR(100) NOT NULL,
    gedung     VARCHAR(100) NOT NULL,
    id_univ    VARCHAR(10)  NOT NULL,
    FOREIGN KEY (id_univ) REFERENCES universitas(id_univ)
);

-- Tabel pengawas
CREATE TABLE IF NOT EXISTS pengawas (
    id_pengawas   VARCHAR(10) PRIMARY KEY NOT NULL,
    nama_pengawas VARCHAR(60) NOT NULL,
    id_lokasi     VARCHAR(10) NOT NULL,
    FOREIGN KEY (id_lokasi) REFERENCES lokasi(id_lokasi)
);

-- Tabel peserta
CREATE TABLE IF NOT EXISTS peserta (
    nisn           INTEGER      PRIMARY KEY NOT NULL,
    nama_peserta   VARCHAR(60)  NOT NULL,
    tgl_lahir      DATE         NOT NULL,
    asal_sekolah   VARCHAR(100) NOT NULL,
    alamat_peserta VARCHAR(200) NOT NULL,
    angkatan       INTEGER      NOT NULL CHECK (angkatan BETWEEN 2024 AND 2026)
);

-- Tabel sesi ujian
CREATE TABLE IF NOT EXISTS sesi (
    no_sesi INTEGER      PRIMARY KEY NOT NULL,
    waktu   VARCHAR(100) NOT NULL
);

-- Tabel program_studi
CREATE TABLE IF NOT EXISTS program_studi (
    id_prodi   VARCHAR(10)  PRIMARY KEY NOT NULL,
    nama_prodi VARCHAR(100) NOT NULL,
    jenjang    VARCHAR(10)  NOT NULL CHECK (jenjang IN ('S-1','D-4','D-3')),
    kuota      INTEGER      NOT NULL,
    id_univ    VARCHAR(10)  NOT NULL,
    FOREIGN KEY (id_univ) REFERENCES universitas(id_univ)
);

-- Tabel pendaftaran
CREATE TABLE IF NOT EXISTS pendaftaran (
    no_pendaftaran VARCHAR(10) PRIMARY KEY NOT NULL,
    nisn           INTEGER     NOT NULL UNIQUE,
    id_lokasi      VARCHAR(10) NOT NULL,
    no_sesi        INTEGER     NOT NULL,
    tgl_ujian      DATE        NOT NULL,
    tgl_pendaftaran DATE       NOT NULL,
    FOREIGN KEY (nisn)      REFERENCES peserta(nisn),
    FOREIGN KEY (id_lokasi) REFERENCES lokasi(id_lokasi),
    FOREIGN KEY (no_sesi)   REFERENCES sesi(no_sesi)
);

-- Tabel pilihan_prodi (relasi many-to-many antara pendaftaran dan program_studi)
CREATE TABLE IF NOT EXISTS pilihan_prodi (
    no_pendaftaran VARCHAR(10) NOT NULL,
    id_prodi       VARCHAR(10) NOT NULL,
    pilihan_ke     INTEGER     NOT NULL CHECK (pilihan_ke IN (1, 2)),
    PRIMARY KEY (no_pendaftaran, id_prodi),
    FOREIGN KEY (no_pendaftaran) REFERENCES pendaftaran(no_pendaftaran),
    FOREIGN KEY (id_prodi)       REFERENCES program_studi(id_prodi)
);

-- Tabel hasil_ujian
CREATE TABLE IF NOT EXISTS hasil_ujian (
    id_hasil       VARCHAR(10)  PRIMARY KEY NOT NULL,
    no_pendaftaran VARCHAR(10)  NOT NULL UNIQUE,
    skor_rerata    DECIMAL      NOT NULL,
    status         VARCHAR(60)  NOT NULL CHECK (status IN ('Lulus','Tidak Lulus')),
    id_prodi       VARCHAR(10),
    FOREIGN KEY (no_pendaftaran) REFERENCES pendaftaran(no_pendaftaran),
    FOREIGN KEY (id_prodi)       REFERENCES program_studi(id_prodi)
);
