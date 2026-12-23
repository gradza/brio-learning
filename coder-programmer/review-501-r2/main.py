"""Review 501 ronde 2 - Keamanan API (OWASP): handler simulasi + sqlite.

Endpoint:
  GET   /api/laporan?cari=<teks>&urut=<terbaru|terlama|judul>
  PATCH /api/laporan/:id   body {"status": <enum>}

Versi RENTAN disertakan hanya untuk membuktikan 3 celah; versi AMAN yang
dipakai handler utama:
  1. urut di luar allowlist        -> 400 (ORDER BY tidak bisa di-parameter,
                                      jadi wajib allowlist pemetaan tetap)
  2. user biasa ubah laporan tim lain -> 403 (cek pemilik + peran)
  3. mass assignment ownerId/role  -> 400 (hanya field status yang diterima)
Plus: LIKE escape % dan _, semua nilai query berparameter (?), status hanya
enum valid, pesan error generik (tidak membocorkan detail internal).
Stdlib-only.
"""
import sqlite3

URUT_ALLOWLIST = {  # kunci publik -> fragmen ORDER BY tetap (bukan input user)
    "terbaru": "id DESC",
    "terlama": "id ASC",
    "judul": "judul ASC",
}
STATUS_VALID = {"baru", "diproses", "selesai", "ditolak"}
ERROR_GENERIK = {"error": "permintaan tidak valid"}


def buat_db():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute(
        "CREATE TABLE laporan (id INTEGER PRIMARY KEY, judul TEXT, "
        "owner_id TEXT, tim TEXT, status TEXT)"
    )
    db.executemany(
        "INSERT INTO laporan VALUES (?,?,?,?,?)",
        [
            (1, "Diskon 50% hilang", "u1", "alpha", "baru"),
            (2, "Tombol_bayar macet", "u1", "alpha", "diproses"),
            (3, "Laporan keuangan Q4", "u2", "beta", "baru"),
            (4, "Aplikasi lambat", "u2", "beta", "baru"),
        ],
    )
    db.commit()
    return db


def escape_like(teks):
    return teks.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


# ---------- versi AMAN ----------
def get_laporan(db, params):
    urut = params.get("urut", "terbaru")
    if urut not in URUT_ALLOWLIST:
        return 400, dict(ERROR_GENERIK)
    cari = params.get("cari", "")
    pola = f"%{escape_like(cari)}%"
    rows = db.execute(
        "SELECT id, judul, owner_id, tim, status FROM laporan "
        "WHERE judul LIKE ? ESCAPE '\\' ORDER BY " + URUT_ALLOWLIST[urut],
        (pola,),
    ).fetchall()
    return 200, {"data": [dict(r) for r in rows]}


def patch_laporan(db, laporan_id, body, user):
    """user = {"id": ..., "tim": ..., "role": "user"|"admin"}"""
    row = db.execute("SELECT * FROM laporan WHERE id = ?", (laporan_id,)).fetchone()
    if row is None:
        return 404, {"error": "tidak ditemukan"}
    # Mass assignment: field apa pun selain status ditolak mentah-mentah.
    if set(body) - {"status"}:
        return 400, dict(ERROR_GENERIK)
    if body.get("status") not in STATUS_VALID:
        return 400, dict(ERROR_GENERIK)
    # Otorisasi: pemilik, atau admin. User biasa tim lain -> 403.
    if user["role"] != "admin" and row["owner_id"] != user["id"]:
        return 403, {"error": "tidak diizinkan"}
    db.execute(
        "UPDATE laporan SET status = ? WHERE id = ?",
        (body["status"], laporan_id),
    )
    db.commit()
    row = db.execute("SELECT * FROM laporan WHERE id = ?", (laporan_id,)).fetchone()
    return 200, {"data": dict(row)}


# ---------- versi RENTAN (pembuktian celah saja) ----------
def get_laporan_rentan(db, params):
    urut = params.get("urut", "id DESC")  # input user masuk ORDER BY mentah
    rows = db.execute(f"SELECT id, judul FROM laporan ORDER BY {urut}").fetchall()
    return 200, [dict(r) for r in rows]


def patch_laporan_rentan(db, laporan_id, body, user):
    # Tanpa cek pemilik/peran, semua field body diterapkan (mass assignment).
    kolom = {"status": "status", "ownerId": "owner_id", "role": "tim"}
    for k, v in body.items():
        if k in kolom:
            db.execute(
                f"UPDATE laporan SET {kolom[k]} = ? WHERE id = ?", (v, laporan_id)
            )
    db.commit()
    return 200, {"ok": True}


def snapshot(db):
    return [tuple(r) for r in db.execute("SELECT * FROM laporan ORDER BY id")]


def main():
    hasil = []

    def catat(nama, status, ok):
        hasil.append((nama, status, ok))
        print(f"{'PASS' if ok else 'FAIL'}  HTTP {status}  {nama}")
        assert ok, nama

    # --- Bukti celah versi rentan (db terpisah) ---
    db_rentan = buat_db()
    # Celah 1: ORDER BY injection mengubah urutan lewat ekspresi SQL bebas.
    _, rows = get_laporan_rentan(db_rentan, {"urut": "(CASE WHEN id=3 THEN 0 ELSE 1 END)"})
    assert rows[0]["id"] == 3, "injeksi ORDER BY rentan harus berhasil"
    print("RENTAN celah 1 terbukti: urut bebas mengubah ORDER BY (id 3 naik ke atas)")
    # Celah 2+3: user tim lain mengubah status + mengambil alih ownerId.
    patch_laporan_rentan(db_rentan, 3, {"status": "selesai", "ownerId": "u1"},
                         {"id": "u1", "tim": "alpha", "role": "user"})
    row = db_rentan.execute("SELECT owner_id, status FROM laporan WHERE id=3").fetchone()
    assert (row["owner_id"], row["status"]) == ("u1", "selesai")
    print("RENTAN celah 2+3 terbukti: tim lain ubah status + ownerId (mass assignment)")

    # --- Versi aman: tabel uji ---
    db = buat_db()
    u1 = {"id": "u1", "tim": "alpha", "role": "user"}
    admin = {"id": "root", "tim": "alpha", "role": "admin"}

    s, p = get_laporan(db, {"urut": "judul"})
    catat("GET urut=judul (allowlist)", s,
          s == 200 and [d["judul"] for d in p["data"]] == sorted(d["judul"] for d in p["data"]))

    s, p = get_laporan(db, {"cari": "50%"})  # % harus literal, bukan wildcard
    catat("GET cari '50%' LIKE ter-escape", s,
          s == 200 and len(p["data"]) == 1 and p["data"][0]["id"] == 1)

    s, p = get_laporan(db, {"cari": "Tombol_bayar"})  # _ literal
    catat("GET cari 'Tombol_bayar' _ ter-escape", s,
          s == 200 and len(p["data"]) == 1 and p["data"][0]["id"] == 2)

    sebelum = snapshot(db)
    s, p = get_laporan(db, {"urut": "(CASE WHEN id=3 THEN 0 ELSE 1 END)"})
    catat("GET urut di luar allowlist ditolak", s, s == 400 and snapshot(db) == sebelum)

    s, p = patch_laporan(db, 1, {"status": "selesai"}, u1)
    catat("PATCH pemilik ubah status sendiri", s,
          s == 200 and p["data"]["status"] == "selesai")

    sebelum = snapshot(db)
    s, p = patch_laporan(db, 3, {"status": "selesai"}, u1)  # laporan tim beta
    catat("PATCH user biasa ke laporan tim lain ditolak", s,
          s == 403 and snapshot(db) == sebelum)

    sebelum = snapshot(db)
    s, p = patch_laporan(db, 1, {"status": "baru", "ownerId": "u2", "role": "admin"}, u1)
    catat("PATCH mass assignment ownerId/role ditolak", s,
          s == 400 and snapshot(db) == sebelum)

    sebelum = snapshot(db)
    s, p = patch_laporan(db, 1, {"status": "ngawur"}, u1)
    catat("PATCH status di luar enum ditolak", s, s == 400 and snapshot(db) == sebelum)

    s, p = patch_laporan(db, 999, {"status": "baru"}, admin)
    catat("PATCH id tidak ada", s, s == 404)

    s, p = patch_laporan(db, 3, {"status": "diproses"}, admin)
    catat("PATCH admin boleh lintas tim", s, s == 200 and p["data"]["status"] == "diproses")

    assert all(ok for _, _, ok in hasil) and len(hasil) >= 6
    print(f"\n501 OK: {len(hasil)} kasus uji versi aman lulus, 3 celah rentan terbukti & tertutup.")


if __name__ == "__main__":
    main()
