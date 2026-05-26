"""
app.py — Aplikasi GUI berbasis web untuk database SNBT/UTBK
Kelompok A-8 | Database untuk Sains Data TA 2025-2026

Cara menjalankan:
    pip install flask
    python app.py
Buka browser: http://127.0.0.1:5000
"""

import os
import sqlite3
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, jsonify
)

# ─────────────────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = "snbt_a8_2026_secret"
DATABASE = os.path.join(os.path.dirname(__file__), "snbt.db")


# ══════════════════════════════════════════════════════════════════════════════
# Database helpers
# ══════════════════════════════════════════════════════════════════════════════
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def qdb(sql, args=(), one=False):
    """SELECT helper – returns list or single row."""
    conn = get_db()
    rows = conn.execute(sql, args).fetchall()
    conn.close()
    return (rows[0] if rows else None) if one else rows


def xdb(sql, args=()):
    """INSERT / UPDATE / DELETE helper."""
    conn = get_db()
    try:
        cur = conn.execute(sql, args)
        conn.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def init_db():
    """Create tables from schema.sql if they don't exist."""
    schema = os.path.join(os.path.dirname(__file__), "schema.sql")
    conn = get_db()
    with open(schema) as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()


# ══════════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
@app.route("/")
def index():
    stats = {
        "total_peserta":     qdb("SELECT COUNT(*) AS c FROM peserta",          one=True)["c"],
        "total_pendaftaran": qdb("SELECT COUNT(*) AS c FROM pendaftaran",       one=True)["c"],
        "total_lulus":       qdb("SELECT COUNT(*) AS c FROM hasil_ujian WHERE status='Lulus'",       one=True)["c"],
        "total_tidak_lulus": qdb("SELECT COUNT(*) AS c FROM hasil_ujian WHERE status='Tidak Lulus'", one=True)["c"],
        "avg_skor":          qdb("SELECT ROUND(AVG(skor_rerata),2) AS a FROM hasil_ujian", one=True)["a"] or 0,
        "max_skor":          qdb("SELECT MAX(skor_rerata) AS m FROM hasil_ujian",          one=True)["m"] or 0,
        "min_skor":          qdb("SELECT MIN(skor_rerata) AS m FROM hasil_ujian",          one=True)["m"] or 0,
        "total_universitas": qdb("SELECT COUNT(*) AS c FROM universitas",        one=True)["c"],
        "total_prodi":       qdb("SELECT COUNT(*) AS c FROM program_studi",      one=True)["c"],
    }
    # Kelulusan per universitas (untuk bar-chart)
    univ_chart = qdb("""
        SELECT u.nama_univ,
               COUNT(hu.id_hasil) AS total,
               SUM(CASE WHEN hu.status='Lulus' THEN 1 ELSE 0 END) AS lulus
        FROM universitas u
        JOIN program_studi ps ON u.id_univ = ps.id_univ
        JOIN hasil_ujian   hu ON ps.id_prodi = hu.id_prodi
        GROUP BY u.id_univ, u.nama_univ
        ORDER BY lulus DESC
    """)
    # Distribusi skor per angkatan
    skor_angkatan = qdb("""
        SELECT p.angkatan, ROUND(AVG(hu.skor_rerata),2) AS avg_skor
        FROM peserta p
        JOIN pendaftaran pd ON p.nisn = pd.nisn
        JOIN hasil_ujian  hu ON pd.no_pendaftaran = hu.no_pendaftaran
        GROUP BY p.angkatan
        ORDER BY p.angkatan
    """)
    return render_template("index.html",
                           stats=stats,
                           univ_chart=univ_chart,
                           skor_angkatan=skor_angkatan)


# ══════════════════════════════════════════════════════════════════════════════
# PESERTA
# ══════════════════════════════════════════════════════════════════════════════
@app.route("/peserta")
def peserta_list():
    search   = request.args.get("q", "").strip()
    angkatan = request.args.get("angkatan", "").strip()
    sql  = "SELECT * FROM peserta WHERE 1=1"
    args = []
    if search:
        sql  += " AND (nama_peserta LIKE ? OR asal_sekolah LIKE ? OR CAST(nisn AS TEXT) LIKE ?)"
        args += [f"%{search}%", f"%{search}%", f"%{search}%"]
    if angkatan:
        sql  += " AND angkatan = ?"
        args.append(int(angkatan))
    sql += " ORDER BY nama_peserta"
    rows = qdb(sql, args)
    return render_template("peserta.html", rows=rows, search=search, angkatan=angkatan)


@app.route("/peserta/tambah", methods=["GET", "POST"])
def peserta_tambah():
    if request.method == "POST":
        f = request.form
        try:
            xdb("""INSERT INTO peserta
                   (nisn, nama_peserta, tgl_lahir, asal_sekolah, alamat_peserta, angkatan)
                   VALUES (?,?,?,?,?,?)""",
                (int(f["nisn"]), f["nama_peserta"], f["tgl_lahir"],
                 f["asal_sekolah"], f["alamat_peserta"], int(f["angkatan"])))
            flash("Peserta berhasil ditambahkan.", "success")
            return redirect(url_for("peserta_list"))
        except sqlite3.IntegrityError:
            flash("NISN sudah terdaftar atau data tidak valid.", "danger")
    return render_template("form_peserta.html", action="tambah", data={})


@app.route("/peserta/edit/<int:nisn>", methods=["GET", "POST"])
def peserta_edit(nisn):
    row = qdb("SELECT * FROM peserta WHERE nisn=?", (nisn,), one=True)
    if not row:
        flash("Peserta tidak ditemukan.", "warning")
        return redirect(url_for("peserta_list"))
    if request.method == "POST":
        f = request.form
        xdb("""UPDATE peserta SET nama_peserta=?, tgl_lahir=?, asal_sekolah=?,
               alamat_peserta=?, angkatan=? WHERE nisn=?""",
            (f["nama_peserta"], f["tgl_lahir"], f["asal_sekolah"],
             f["alamat_peserta"], int(f["angkatan"]), nisn))
        flash("Data peserta berhasil diperbarui.", "success")
        return redirect(url_for("peserta_list"))
    return render_template("form_peserta.html", action="edit", data=dict(row))


@app.route("/peserta/hapus/<int:nisn>", methods=["POST"])
def peserta_hapus(nisn):
    try:
        xdb("DELETE FROM peserta WHERE nisn=?", (nisn,))
        flash("Peserta berhasil dihapus.", "success")
    except sqlite3.IntegrityError:
        flash("Peserta tidak dapat dihapus karena masih memiliki data terkait.", "danger")
    return redirect(url_for("peserta_list"))


# ══════════════════════════════════════════════════════════════════════════════
# UNIVERSITAS
# ══════════════════════════════════════════════════════════════════════════════
@app.route("/universitas")
def universitas_list():
    search = request.args.get("q", "").strip()
    sql  = "SELECT * FROM universitas WHERE 1=1"
    args = []
    if search:
        sql  += " AND (nama_univ LIKE ? OR alamat_univ LIKE ?)"
        args += [f"%{search}%", f"%{search}%"]
    sql += " ORDER BY nama_univ"
    rows = qdb(sql, args)
    return render_template("universitas.html", rows=rows, search=search)


@app.route("/universitas/tambah", methods=["GET", "POST"])
def universitas_tambah():
    if request.method == "POST":
        f = request.form
        try:
            xdb("INSERT INTO universitas VALUES (?,?,?)",
                (f["id_univ"].upper(), f["nama_univ"], f["alamat_univ"]))
            flash("Universitas berhasil ditambahkan.", "success")
            return redirect(url_for("universitas_list"))
        except sqlite3.IntegrityError:
            flash("ID universitas sudah ada.", "danger")
    return render_template("form_universitas.html", action="tambah", data={})


@app.route("/universitas/edit/<id_univ>", methods=["GET", "POST"])
def universitas_edit(id_univ):
    row = qdb("SELECT * FROM universitas WHERE id_univ=?", (id_univ,), one=True)
    if not row:
        flash("Universitas tidak ditemukan.", "warning")
        return redirect(url_for("universitas_list"))
    if request.method == "POST":
        f = request.form
        xdb("UPDATE universitas SET nama_univ=?, alamat_univ=? WHERE id_univ=?",
            (f["nama_univ"], f["alamat_univ"], id_univ))
        flash("Data universitas berhasil diperbarui.", "success")
        return redirect(url_for("universitas_list"))
    return render_template("form_universitas.html", action="edit", data=dict(row))


@app.route("/universitas/hapus/<id_univ>", methods=["POST"])
def universitas_hapus(id_univ):
    try:
        xdb("DELETE FROM universitas WHERE id_univ=?", (id_univ,))
        flash("Universitas berhasil dihapus.", "success")
    except sqlite3.IntegrityError:
        flash("Universitas tidak dapat dihapus karena masih memiliki data terkait.", "danger")
    return redirect(url_for("universitas_list"))


# ══════════════════════════════════════════════════════════════════════════════
# PROGRAM STUDI
# ══════════════════════════════════════════════════════════════════════════════
@app.route("/program-studi")
def prodi_list():
    search  = request.args.get("q", "").strip()
    jenjang = request.args.get("jenjang", "").strip()
    id_univ = request.args.get("id_univ", "").strip()
    sql  = """SELECT ps.*, u.nama_univ
              FROM program_studi ps
              JOIN universitas u ON ps.id_univ = u.id_univ
              WHERE 1=1"""
    args = []
    if search:
        sql  += " AND ps.nama_prodi LIKE ?"
        args.append(f"%{search}%")
    if jenjang:
        sql  += " AND ps.jenjang = ?"
        args.append(jenjang)
    if id_univ:
        sql  += " AND ps.id_univ = ?"
        args.append(id_univ)
    sql += " ORDER BY u.nama_univ, ps.nama_prodi"
    rows  = qdb(sql, args)
    univs = qdb("SELECT id_univ, nama_univ FROM universitas ORDER BY nama_univ")
    return render_template("program_studi.html", rows=rows, univs=univs,
                           search=search, jenjang=jenjang, id_univ=id_univ)


@app.route("/program-studi/tambah", methods=["GET", "POST"])
def prodi_tambah():
    univs = qdb("SELECT id_univ, nama_univ FROM universitas ORDER BY nama_univ")
    if request.method == "POST":
        f = request.form
        try:
            xdb("INSERT INTO program_studi VALUES (?,?,?,?,?)",
                (f["id_prodi"].upper(), f["nama_prodi"],
                 f["jenjang"], int(f["kuota"]), f["id_univ"]))
            flash("Program studi berhasil ditambahkan.", "success")
            return redirect(url_for("prodi_list"))
        except sqlite3.IntegrityError:
            flash("ID prodi sudah ada.", "danger")
    return render_template("form_prodi.html", action="tambah", data={}, univs=univs)


@app.route("/program-studi/edit/<id_prodi>", methods=["GET", "POST"])
def prodi_edit(id_prodi):
    row   = qdb("SELECT * FROM program_studi WHERE id_prodi=?", (id_prodi,), one=True)
    univs = qdb("SELECT id_univ, nama_univ FROM universitas ORDER BY nama_univ")
    if not row:
        flash("Program studi tidak ditemukan.", "warning")
        return redirect(url_for("prodi_list"))
    if request.method == "POST":
        f = request.form
        xdb("UPDATE program_studi SET nama_prodi=?, jenjang=?, kuota=?, id_univ=? WHERE id_prodi=?",
            (f["nama_prodi"], f["jenjang"], int(f["kuota"]), f["id_univ"], id_prodi))
        flash("Program studi berhasil diperbarui.", "success")
        return redirect(url_for("prodi_list"))
    return render_template("form_prodi.html", action="edit", data=dict(row), univs=univs)


@app.route("/program-studi/hapus/<id_prodi>", methods=["POST"])
def prodi_hapus(id_prodi):
    try:
        xdb("DELETE FROM program_studi WHERE id_prodi=?", (id_prodi,))
        flash("Program studi berhasil dihapus.", "success")
    except sqlite3.IntegrityError:
        flash("Program studi tidak dapat dihapus karena masih memiliki data terkait.", "danger")
    return redirect(url_for("prodi_list"))


# ══════════════════════════════════════════════════════════════════════════════
# LOKASI
# ══════════════════════════════════════════════════════════════════════════════
@app.route("/lokasi")
def lokasi_list():
    search = request.args.get("q", "").strip()
    sql  = """SELECT l.*, u.nama_univ
              FROM lokasi l JOIN universitas u ON l.id_univ=u.id_univ
              WHERE 1=1"""
    args = []
    if search:
        sql  += " AND (l.nama_ruang LIKE ? OR l.gedung LIKE ? OR u.nama_univ LIKE ?)"
        args += [f"%{search}%", f"%{search}%", f"%{search}%"]
    sql += " ORDER BY u.nama_univ, l.gedung"
    rows = qdb(sql, args)
    return render_template("lokasi.html", rows=rows, search=search)


@app.route("/lokasi/tambah", methods=["GET", "POST"])
def lokasi_tambah():
    univs = qdb("SELECT id_univ, nama_univ FROM universitas ORDER BY nama_univ")
    if request.method == "POST":
        f = request.form
        try:
            xdb("INSERT INTO lokasi VALUES (?,?,?,?)",
                (f["id_lokasi"].upper(), f["nama_ruang"], f["gedung"], f["id_univ"]))
            flash("Lokasi berhasil ditambahkan.", "success")
            return redirect(url_for("lokasi_list"))
        except sqlite3.IntegrityError:
            flash("ID lokasi sudah ada.", "danger")
    return render_template("form_lokasi.html", action="tambah", data={}, univs=univs)


@app.route("/lokasi/hapus/<id_lokasi>", methods=["POST"])
def lokasi_hapus(id_lokasi):
    try:
        xdb("DELETE FROM lokasi WHERE id_lokasi=?", (id_lokasi,))
        flash("Lokasi berhasil dihapus.", "success")
    except sqlite3.IntegrityError:
        flash("Lokasi tidak dapat dihapus karena masih memiliki data terkait.", "danger")
    return redirect(url_for("lokasi_list"))


# ══════════════════════════════════════════════════════════════════════════════
# PENGAWAS
# ══════════════════════════════════════════════════════════════════════════════
@app.route("/pengawas")
def pengawas_list():
    search = request.args.get("q", "").strip()
    sql  = """SELECT pg.*, l.nama_ruang, l.gedung, u.nama_univ
              FROM pengawas pg
              JOIN lokasi l ON pg.id_lokasi = l.id_lokasi
              JOIN universitas u ON l.id_univ = u.id_univ
              WHERE 1=1"""
    args = []
    if search:
        sql  += " AND (pg.nama_pengawas LIKE ? OR u.nama_univ LIKE ?)"
        args += [f"%{search}%", f"%{search}%"]
    sql += " ORDER BY pg.nama_pengawas"
    rows = qdb(sql, args)
    return render_template("pengawas.html", rows=rows, search=search)


@app.route("/pengawas/tambah", methods=["GET", "POST"])
def pengawas_tambah():
    lokasis = qdb("""SELECT l.id_lokasi, l.nama_ruang, l.gedung, u.nama_univ
                     FROM lokasi l JOIN universitas u ON l.id_univ=u.id_univ
                     ORDER BY u.nama_univ""")
    if request.method == "POST":
        f = request.form
        try:
            xdb("INSERT INTO pengawas VALUES (?,?,?)",
                (f["id_pengawas"].upper(), f["nama_pengawas"], f["id_lokasi"]))
            flash("Pengawas berhasil ditambahkan.", "success")
            return redirect(url_for("pengawas_list"))
        except sqlite3.IntegrityError:
            flash("ID pengawas sudah ada.", "danger")
    return render_template("form_pengawas.html", action="tambah", data={}, lokasis=lokasis)


@app.route("/pengawas/hapus/<id_pengawas>", methods=["POST"])
def pengawas_hapus(id_pengawas):
    xdb("DELETE FROM pengawas WHERE id_pengawas=?", (id_pengawas,))
    flash("Pengawas berhasil dihapus.", "success")
    return redirect(url_for("pengawas_list"))


# ══════════════════════════════════════════════════════════════════════════════
# PENDAFTARAN
# ══════════════════════════════════════════════════════════════════════════════
@app.route("/pendaftaran")
def pendaftaran_list():
    search  = request.args.get("q", "").strip()
    no_sesi = request.args.get("no_sesi", "").strip()
    sql  = """SELECT pd.*, p.nama_peserta, l.nama_ruang, l.gedung,
                     u.nama_univ, s.waktu
              FROM pendaftaran pd
              JOIN peserta     p  ON pd.nisn       = p.nisn
              JOIN lokasi      l  ON pd.id_lokasi  = l.id_lokasi
              JOIN universitas u  ON l.id_univ     = u.id_univ
              JOIN sesi        s  ON pd.no_sesi    = s.no_sesi
              WHERE 1=1"""
    args = []
    if search:
        sql  += " AND (p.nama_peserta LIKE ? OR pd.no_pendaftaran LIKE ?)"
        args += [f"%{search}%", f"%{search}%"]
    if no_sesi:
        sql  += " AND pd.no_sesi = ?"
        args.append(int(no_sesi))
    sql += " ORDER BY pd.tgl_ujian, pd.no_pendaftaran"
    rows = qdb(sql, args)
    return render_template("pendaftaran.html", rows=rows, search=search, no_sesi=no_sesi)


@app.route("/pendaftaran/tambah", methods=["GET", "POST"])
def pendaftaran_tambah():
    peserta_rows = qdb("SELECT nisn, nama_peserta FROM peserta ORDER BY nama_peserta")
    lokasi_rows  = qdb("""SELECT l.id_lokasi, l.nama_ruang, l.gedung, u.nama_univ
                          FROM lokasi l JOIN universitas u ON l.id_univ=u.id_univ
                          ORDER BY u.nama_univ""")
    sesi_rows    = qdb("SELECT * FROM sesi ORDER BY no_sesi")
    if request.method == "POST":
        f = request.form
        try:
            xdb("""INSERT INTO pendaftaran
                   (no_pendaftaran, nisn, id_lokasi, no_sesi, tgl_ujian, tgl_pendaftaran)
                   VALUES (?,?,?,?,?,?)""",
                (f["no_pendaftaran"].upper(), int(f["nisn"]), f["id_lokasi"],
                 int(f["no_sesi"]), f["tgl_ujian"], f["tgl_pendaftaran"]))
            flash("Pendaftaran berhasil ditambahkan.", "success")
            return redirect(url_for("pendaftaran_list"))
        except sqlite3.IntegrityError:
            flash("No. pendaftaran sudah ada atau NISN sudah terdaftar.", "danger")
    return render_template("form_pendaftaran.html",
                           action="tambah", data={},
                           peserta_rows=peserta_rows,
                           lokasi_rows=lokasi_rows,
                           sesi_rows=sesi_rows)


@app.route("/pendaftaran/hapus/<no_pendaftaran>", methods=["POST"])
def pendaftaran_hapus(no_pendaftaran):
    try:
        xdb("DELETE FROM pendaftaran WHERE no_pendaftaran=?", (no_pendaftaran,))
        flash("Pendaftaran berhasil dihapus.", "success")
    except sqlite3.IntegrityError:
        flash("Pendaftaran tidak dapat dihapus karena masih memiliki data hasil ujian.", "danger")
    return redirect(url_for("pendaftaran_list"))


# ══════════════════════════════════════════════════════════════════════════════
# HASIL UJIAN
# ══════════════════════════════════════════════════════════════════════════════
@app.route("/hasil-ujian")
def hasil_list():
    search  = request.args.get("q", "").strip()
    status  = request.args.get("status", "").strip()
    id_univ = request.args.get("id_univ", "").strip()
    skor_min = request.args.get("skor_min", "").strip()
    skor_max = request.args.get("skor_max", "").strip()

    sql  = """SELECT hu.*, p.nama_peserta, p.nisn, p.angkatan,
                     ps.nama_prodi, ps.jenjang,
                     u.nama_univ
              FROM hasil_ujian hu
              JOIN pendaftaran pd ON hu.no_pendaftaran = pd.no_pendaftaran
              JOIN peserta      p  ON pd.nisn = p.nisn
              LEFT JOIN program_studi ps ON hu.id_prodi = ps.id_prodi
              LEFT JOIN universitas   u  ON ps.id_univ  = u.id_univ
              WHERE 1=1"""
    args = []
    if search:
        sql  += " AND (p.nama_peserta LIKE ? OR CAST(p.nisn AS TEXT) LIKE ?)"
        args += [f"%{search}%", f"%{search}%"]
    if status:
        sql  += " AND hu.status = ?"
        args.append(status)
    if id_univ:
        sql  += " AND u.id_univ = ?"
        args.append(id_univ)
    if skor_min:
        sql  += " AND hu.skor_rerata >= ?"
        args.append(float(skor_min))
    if skor_max:
        sql  += " AND hu.skor_rerata <= ?"
        args.append(float(skor_max))
    sql += " ORDER BY hu.skor_rerata DESC"
    rows  = qdb(sql, args)
    univs = qdb("SELECT id_univ, nama_univ FROM universitas ORDER BY nama_univ")
    return render_template("hasil_ujian.html", rows=rows, univs=univs,
                           search=search, status=status, id_univ=id_univ,
                           skor_min=skor_min, skor_max=skor_max)


@app.route("/hasil-ujian/tambah", methods=["GET", "POST"])
def hasil_tambah():
    # Hanya pendaftaran yang belum punya hasil
    pend_rows = qdb("""
        SELECT pd.no_pendaftaran, p.nama_peserta
        FROM pendaftaran pd
        JOIN peserta p ON pd.nisn = p.nisn
        WHERE pd.no_pendaftaran NOT IN (SELECT no_pendaftaran FROM hasil_ujian)
        ORDER BY p.nama_peserta
    """)
    prodi_rows = qdb("""SELECT ps.id_prodi, ps.nama_prodi, ps.jenjang, u.nama_univ
                        FROM program_studi ps JOIN universitas u ON ps.id_univ=u.id_univ
                        ORDER BY u.nama_univ, ps.nama_prodi""")
    if request.method == "POST":
        f = request.form
        id_prodi = f.get("id_prodi") or None
        try:
            xdb("""INSERT INTO hasil_ujian
                   (id_hasil, no_pendaftaran, skor_rerata, status, id_prodi)
                   VALUES (?,?,?,?,?)""",
                (f["id_hasil"].upper(), f["no_pendaftaran"],
                 float(f["skor_rerata"]), f["status"], id_prodi))
            flash("Hasil ujian berhasil ditambahkan.", "success")
            return redirect(url_for("hasil_list"))
        except sqlite3.IntegrityError:
            flash("ID hasil sudah ada atau data tidak valid.", "danger")
    return render_template("form_hasil.html", action="tambah", data={},
                           pend_rows=pend_rows, prodi_rows=prodi_rows)


# ══════════════════════════════════════════════════════════════════════════════
# ANALISIS (8 Query SQL Wajib)
# ══════════════════════════════════════════════════════════════════════════════
@app.route("/analisis")
def analisis():
    # Q1 – SELECT + WHERE: Peserta berdasarkan angkatan tertentu
    q1_angkatan = request.args.get("q1_angkatan", "2025")
    q1 = qdb("""
        SELECT nisn, nama_peserta, tgl_lahir, asal_sekolah, angkatan
        FROM peserta
        WHERE angkatan = ?
        ORDER BY nama_peserta
    """, (int(q1_angkatan),))

    # Q2 – JOIN: Detail pendaftaran (peserta, lokasi, universitas, sesi)
    q2 = qdb("""
        SELECT pd.no_pendaftaran, p.nama_peserta, p.angkatan,
               l.nama_ruang, l.gedung, u.nama_univ, s.waktu,
               pd.tgl_ujian
        FROM pendaftaran pd
        JOIN peserta     p ON pd.nisn      = p.nisn
        JOIN lokasi      l ON pd.id_lokasi = l.id_lokasi
        JOIN universitas u ON l.id_univ    = u.id_univ
        JOIN sesi        s ON pd.no_sesi   = s.no_sesi
        ORDER BY pd.tgl_ujian, p.nama_peserta
        LIMIT 30
    """)

    # Q3 – GROUP BY + COUNT: Jumlah peserta per universitas
    q3 = qdb("""
        SELECT u.nama_univ,
               COUNT(DISTINCT pd.nisn) AS jml_peserta
        FROM universitas u
        JOIN lokasi      l  ON u.id_univ    = l.id_univ
        JOIN pendaftaran pd ON l.id_lokasi  = pd.id_lokasi
        GROUP BY u.id_univ, u.nama_univ
        ORDER BY jml_peserta DESC
    """)

    # Q4 – GROUP BY + AVG: Rata-rata skor per program studi
    q4 = qdb("""
        SELECT ps.nama_prodi, ps.jenjang, u.nama_univ,
               COUNT(hu.id_hasil)             AS total_peserta,
               ROUND(AVG(hu.skor_rerata), 2)  AS avg_skor
        FROM program_studi ps
        JOIN universitas u  ON ps.id_univ  = u.id_univ
        JOIN hasil_ujian hu ON ps.id_prodi = hu.id_prodi
        GROUP BY ps.id_prodi, ps.nama_prodi, ps.jenjang, u.nama_univ
        ORDER BY avg_skor DESC
    """)

    # Q5 – ORDER BY + MAX/MIN: Ranking peserta berdasarkan skor
    q5 = qdb("""
        SELECT p.nama_peserta, p.angkatan, p.asal_sekolah,
               hu.skor_rerata, hu.status,
               COALESCE(ps.nama_prodi, '-') AS prodi_diterima
        FROM hasil_ujian hu
        JOIN pendaftaran pd ON hu.no_pendaftaran = pd.no_pendaftaran
        JOIN peserta      p ON pd.nisn           = p.nisn
        LEFT JOIN program_studi ps ON hu.id_prodi = ps.id_prodi
        ORDER BY hu.skor_rerata DESC
        LIMIT 20
    """)

    # Q6 – GROUP BY + COUNT + WHERE: Peserta lulus per program studi
    q6 = qdb("""
        SELECT ps.nama_prodi, ps.jenjang, u.nama_univ,
               ps.kuota,
               COUNT(hu.id_hasil) AS jml_lulus
        FROM program_studi ps
        JOIN universitas u  ON ps.id_univ  = u.id_univ
        JOIN hasil_ujian hu ON ps.id_prodi = hu.id_prodi
        WHERE hu.status = 'Lulus'
        GROUP BY ps.id_prodi, ps.nama_prodi, ps.jenjang, u.nama_univ, ps.kuota
        ORDER BY jml_lulus DESC
    """)

    # Q7 – SUM + GROUP BY: Total kuota vs total peminat per universitas
    q7 = qdb("""
        SELECT u.nama_univ,
               SUM(ps.kuota)               AS total_kuota,
               COUNT(pp.no_pendaftaran)    AS total_peminat,
               SUM(CASE WHEN hu.status='Lulus' THEN 1 ELSE 0 END) AS total_lulus
        FROM universitas u
        JOIN program_studi ps ON u.id_univ   = ps.id_univ
        LEFT JOIN pilihan_prodi pp ON ps.id_prodi = pp.id_prodi
        LEFT JOIN hasil_ujian   hu ON hu.id_prodi = ps.id_prodi
        GROUP BY u.id_univ, u.nama_univ
        ORDER BY total_peminat DESC
    """)

    # Q8 – Insight: Distribusi skor per angkatan (AVG, MAX, MIN per angkatan)
    q8 = qdb("""
        SELECT p.angkatan,
               COUNT(hu.id_hasil)             AS total_peserta,
               ROUND(AVG(hu.skor_rerata), 2)  AS avg_skor,
               MAX(hu.skor_rerata)             AS max_skor,
               MIN(hu.skor_rerata)             AS min_skor,
               SUM(CASE WHEN hu.status='Lulus' THEN 1 ELSE 0 END) AS jml_lulus
        FROM peserta p
        JOIN pendaftaran pd ON p.nisn = pd.nisn
        JOIN hasil_ujian  hu ON pd.no_pendaftaran = hu.no_pendaftaran
        GROUP BY p.angkatan
        ORDER BY p.angkatan
    """)

    return render_template("analisis.html",
                           q1=q1, q1_angkatan=q1_angkatan,
                           q2=q2, q3=q3, q4=q4, q5=q5,
                           q6=q6, q7=q7, q8=q8)


# ══════════════════════════════════════════════════════════════════════════════
# API JSON (untuk kebutuhan AJAX / testing)
# ══════════════════════════════════════════════════════════════════════════════
@app.route("/api/stats")
def api_stats():
    return jsonify({
        "peserta":       qdb("SELECT COUNT(*) AS c FROM peserta",    one=True)["c"],
        "pendaftaran":   qdb("SELECT COUNT(*) AS c FROM pendaftaran",one=True)["c"],
        "lulus":         qdb("SELECT COUNT(*) AS c FROM hasil_ujian WHERE status='Lulus'", one=True)["c"],
        "tidak_lulus":   qdb("SELECT COUNT(*) AS c FROM hasil_ujian WHERE status='Tidak Lulus'", one=True)["c"],
        "avg_skor":      qdb("SELECT ROUND(AVG(skor_rerata),2) AS a FROM hasil_ujian", one=True)["a"],
    })


# ══════════════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    init_db()
    # Auto-seed jika tabel peserta masih kosong
    if not qdb("SELECT 1 FROM peserta LIMIT 1"):
        from seed_data import seed
        seed()
        print("✅  Database berhasil diinisialisasi dengan data sampel.")
    app.run(debug=True)
