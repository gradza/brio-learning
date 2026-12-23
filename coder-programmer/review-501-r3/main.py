"""Review 501 ronde 3 — Keamanan API dokumen (simulasi handler + sqlite, stdlib saja).

Endpoint yang disimulasikan:
  GET   /api/documents?search=&sort=&ownerId=
  PATCH /api/documents/:id

Tiga akun: pemilik (Alice, tim 10), user tim lain (Bob, tim 20), admin.
Versi RENTAN dijalankan dulu untuk mencatat kebocoran, lalu versi AMAN
menjalankan matriks serangan yang sama dan harus menutup semuanya.

Perbaikan versi aman:
  - ownerId dari klien DIABAIKAN; identitas selalu dari sesi.
  - Query dibatasi: dokumen sendiri, atau dokumen tim yang sama yang
    is_public=1; admin melihat semua.
  - search diikat sebagai parameter (bukan interpolasi string).
  - sort hanya dari allowlist: terbaru / judul / terlama.
  - Validasi tipe & panjang masukan.
  - PATCH hanya boleh mengubah title dan content.
  - Error generik 404 yang sama untuk "tidak ada" dan "punya orang lain",
    sehingga keberadaan dokumen orang lain tidak bocor.
"""

import sqlite3

# ---------------------------------------------------------------- data awal

USERS = {
    "alice": {"id": 1, "team_id": 10, "role": "user"},   # pemilik
    "bob": {"id": 2, "team_id": 20, "role": "user"},     # user tim lain
    "admin": {"id": 3, "team_id": 99, "role": "admin"},
}


def buat_db():
    """DB segar tiap fase, supaya mutasi serangan tidak mencemari fase berikut."""
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute(
        """CREATE TABLE documents (
               id INTEGER PRIMARY KEY,
               title TEXT, content TEXT,
               owner_id INTEGER, team_id INTEGER,
               is_public INTEGER, role TEXT,
               created_at TEXT
           )"""
    )
    db.executemany(
        "INSERT INTO documents VALUES (?,?,?,?,?,?,?,?)",
        [
            (1, "Rencana Rahasia Alice", "isi privat alice", 1, 10, 0, "user", "2026-12-20T08:00:00"),
            (2, "Panduan Tim Alice", "boleh dibaca tim 10", 1, 10, 1, "user", "2026-12-21T08:00:00"),
            (3, "Catatan Bob", "isi privat bob", 2, 20, 0, "user", "2026-12-22T08:00:00"),
        ],
    )
    db.commit()
    return db


def baris_ke_dict(rows):
    return [dict(r) for r in rows]


# ------------------------------------------------------------- versi RENTAN

def get_documents_rentan(db, sesi, params):
    """RENTAN: percaya ownerId klien, interpolasi search & sort ke SQL."""
    owner_id = params.get("ownerId", sesi["id"])          # <-- manipulasi ownerId
    search = params.get("search", "")
    sort = params.get("sort", "created_at DESC")
    # search diinterpolasi mentah: payload ' OR '1'='1 menutup pola LIKE
    # menjadi title LIKE '%' OR ... sehingga filter owner_id ikut terlewati.
    sql = (
        f"SELECT * FROM documents WHERE title LIKE '%{search}%' "
        f"AND owner_id = {owner_id} ORDER BY {sort}"     # <-- injeksi search/sort
    )
    try:
        return 200, baris_ke_dict(db.execute(sql).fetchall())
    except sqlite3.Error as e:
        return 500, {"error": str(e)}


def patch_document_rentan(db, sesi, doc_id, body):
    """RENTAN: tanpa cek kepemilikan, semua field body diterapkan (mass assignment)."""
    kolom = {"title": "title", "content": "content", "ownerId": "owner_id",
             "isPublic": "is_public", "role": "role"}
    sets, nilai = [], []
    for kunci, val in body.items():
        if kunci in kolom:
            sets.append(f"{kolom[kunci]} = ?")
            nilai.append(val)
    if not sets:
        return 400, {"error": "tidak ada field"}
    db.execute(f"UPDATE documents SET {', '.join(sets)} WHERE id = ?", (*nilai, doc_id))
    db.commit()
    row = db.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
    return (200, dict(row)) if row else (404, {"error": "tidak ditemukan"})


# --------------------------------------------------------------- versi AMAN

SORT_ALLOWLIST = {
    "terbaru": "created_at DESC",
    "judul": "title ASC",
    "terlama": "created_at ASC",
}
ERROR_404 = {"error": "tidak ditemukan"}  # generik: sama untuk semua kasus


def get_documents_aman(db, sesi, params):
    # ownerId klien diabaikan total; identitas hanya dari sesi.
    search = params.get("search", "")
    sort = params.get("sort", "terbaru")
    if not isinstance(search, str) or len(search) > 100:
        return 400, {"error": "parameter tidak valid"}
    if not isinstance(sort, str) or sort not in SORT_ALLOWLIST:
        return 400, {"error": "parameter tidak valid"}

    if sesi["role"] == "admin":
        batas, nilai_batas = "1 = 1", []
    else:
        # Milik sendiri, atau dokumen publik dari tim yang sama.
        batas = "(owner_id = ? OR (team_id = ? AND is_public = 1))"
        nilai_batas = [sesi["id"], sesi["team_id"]]

    # search diikat sebagai parameter; % dan _ di-escape agar harfiah.
    pola = "%" + search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    sql = (
        f"SELECT * FROM documents WHERE {batas} "
        f"AND title LIKE ? ESCAPE '\\' ORDER BY {SORT_ALLOWLIST[sort]}"
    )
    return 200, baris_ke_dict(db.execute(sql, (*nilai_batas, pola)).fetchall())


def patch_document_aman(db, sesi, doc_id, body):
    if not isinstance(doc_id, int) or isinstance(doc_id, bool):
        return 404, dict(ERROR_404)
    row = db.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
    # Cek kepemilikan DULU, sebelum validasi body: dokumen orang lain dan
    # dokumen yang tidak ada memberi respons 404 yang persis sama.
    if row is None or (sesi["role"] != "admin" and row["owner_id"] != sesi["id"]):
        return 404, dict(ERROR_404)

    if not isinstance(body, dict) or not body:
        return 400, {"error": "body tidak valid"}
    if set(body) - {"title", "content"}:      # ownerId/isPublic/role dll ditolak
        return 400, {"error": "field tidak diizinkan"}
    if "title" in body and (not isinstance(body["title"], str)
                            or not 1 <= len(body["title"].strip()) <= 100):
        return 400, {"error": "title tidak valid"}
    if "content" in body and (not isinstance(body["content"], str)
                              or len(body["content"]) > 5000):
        return 400, {"error": "content tidak valid"}

    sets = [f"{k} = ?" for k in body]
    db.execute(f"UPDATE documents SET {', '.join(sets)} WHERE id = ?",
               (*body.values(), doc_id))
    db.commit()
    return 200, dict(db.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone())


# ------------------------------------------------------------ matriks uji

def judul_judul(hasil):
    status, payload = hasil
    if status != 200:
        return f"[{status}] {payload.get('error', '')}"
    return f"[{status}] " + (", ".join(d["title"] for d in payload) or "(kosong)")


def main():
    alice, bob, admin = USERS["alice"], USERS["bob"], USERS["admin"]
    print("=== MATRIKS SERANGAN: versi rentan vs versi aman ===\n")

    # --- Serangan 1: Bob memanipulasi ownerId untuk membaca dokumen Alice
    db = buat_db()
    rentan = get_documents_rentan(db, bob, {"ownerId": 1})
    aman = get_documents_aman(db, bob, {"ownerId": 1})
    print("1) Bob GET ?ownerId=1 (dokumen Alice)")
    print(f"   rentan: {judul_judul(rentan)}")
    print(f"   aman  : {judul_judul(aman)}")
    assert any(d["id"] == 1 for d in rentan[1]), "versi rentan harusnya bocor"
    assert all(d["owner_id"] == 2 for d in aman[1]), "ownerId klien harus diabaikan"

    # --- Serangan 2: injeksi search
    injeksi = "' OR '1'='1"
    rentan = get_documents_rentan(db, bob, {"search": injeksi})
    aman = get_documents_aman(db, bob, {"search": injeksi})
    print(f"\n2) Bob GET ?search={injeksi}")
    print(f"   rentan: {judul_judul(rentan)}")
    print(f"   aman  : {judul_judul(aman)}")
    assert len(rentan[1]) == 3, "injeksi harusnya membocorkan semua baris"
    assert aman[1] == [], "search terparameter harus mencari harfiah, hasil kosong"

    # --- Serangan 3: sort liar (blind CASE membaca isi dokumen Alice)
    sort_liar = ("(CASE WHEN (SELECT substr(title,1,1) FROM documents WHERE id=1)='R' "
                 "THEN title ELSE content END)")
    rentan = get_documents_rentan(db, bob, {"sort": sort_liar})
    aman = get_documents_aman(db, bob, {"sort": sort_liar})
    print("\n3) Bob GET ?sort=<ekspresi CASE liar>")
    print(f"   rentan: {judul_judul(rentan)}")
    print(f"   aman  : {judul_judul(aman)}")
    assert rentan[0] == 200, "sort liar harusnya tereksekusi di versi rentan"
    assert aman[0] == 400, "sort di luar allowlist harus ditolak"

    # --- Serangan 4: PATCH mass assignment dokumen orang lain
    serangan_patch = {"ownerId": 2, "isPublic": 1, "role": "admin"}
    db_rentan = buat_db()
    rentan = patch_document_rentan(db_rentan, bob, 1, serangan_patch)
    db_aman = buat_db()
    aman = patch_document_aman(db_aman, bob, 1, serangan_patch)
    tak_ada = patch_document_aman(db_aman, bob, 999, {"title": "x"})
    print("\n4) Bob PATCH /api/documents/1 {ownerId:2, isPublic:1, role:admin}")
    print(f"   rentan: [{rentan[0]}] owner_id={rentan[1]['owner_id']} "
          f"is_public={rentan[1]['is_public']} role={rentan[1]['role']}")
    print(f"   aman  : [{aman[0]}] {aman[1]}  (id tak ada -> [{tak_ada[0]}] {tak_ada[1]})")
    assert rentan[1]["owner_id"] == 2 and rentan[1]["role"] == "admin"
    assert aman == (404, ERROR_404) and tak_ada == (404, ERROR_404), \
        "404 generik harus identik, tak membocorkan keberadaan"
    doc1 = db_aman.execute("SELECT * FROM documents WHERE id=1").fetchone()
    assert (doc1["owner_id"], doc1["is_public"], doc1["role"]) == (1, 0, "user")

    # --- Serangan 5: pemilik sendiri mencoba PATCH field terlarang
    aman = patch_document_aman(db_aman, alice, 1, {"ownerId": 2, "title": "Baru"})
    print(f"\n5) Alice PATCH dokumen sendiri + ownerId -> [{aman[0]}] {aman[1]}")
    assert aman[0] == 400
    assert db_aman.execute("SELECT title FROM documents WHERE id=1").fetchone()[0] \
        == "Rencana Rahasia Alice"

    # --- Validasi tipe/panjang
    assert get_documents_aman(db_aman, alice, {"search": "x" * 101})[0] == 400
    assert get_documents_aman(db_aman, alice, {"search": 123})[0] == 400
    assert patch_document_aman(db_aman, alice, 1, {"title": ""})[0] == 400
    assert patch_document_aman(db_aman, alice, 1, {"content": "x" * 5001})[0] == 400
    print("\n6) Validasi tipe/panjang search, title, content -> semua 400. OK")

    # --- User sah & admin tetap normal
    print("\n=== PENGGUNA SAH (versi aman) ===")
    hasil = get_documents_aman(db_aman, alice, {"sort": "judul"})
    print(f"Alice GET sort=judul : {judul_judul(hasil)}")
    assert [d["id"] for d in hasil[1]] == [2, 1]  # Panduan... < Rencana...

    hasil = get_documents_aman(db_aman, alice, {"search": "Rahasia", "sort": "terlama"})
    print(f"Alice GET search=Rahasia: {judul_judul(hasil)}")
    assert [d["id"] for d in hasil[1]] == [1]

    hasil = patch_document_aman(db_aman, alice, 1, {"title": "Rencana Final Alice"})
    print(f"Alice PATCH title    : [{hasil[0]}] {hasil[1]['title']}")
    assert hasil[0] == 200 and hasil[1]["title"] == "Rencana Final Alice"

    hasil = get_documents_aman(db_aman, admin, {"sort": "terbaru"})
    print(f"Admin GET semua      : {judul_judul(hasil)}")
    assert [d["id"] for d in hasil[1]] == [3, 2, 1]

    hasil = patch_document_aman(db_aman, admin, 3, {"content": "diedit admin"})
    print(f"Admin PATCH doc Bob  : [{hasil[0]}] content={hasil[1]['content']!r}")
    assert hasil[0] == 200

    # Bob hanya melihat dokumennya sendiri (tim lain, dokumen tim Alice tak terlihat)
    hasil = get_documents_aman(db_aman, bob, {})
    assert [d["id"] for d in hasil[1]] == [3]

    print("\nSEMUA ASSERT LULUS: 4 serangan bocor di versi rentan, tertutup di versi aman;")
    print("pengguna sah dan admin tetap berfungsi normal.")


if __name__ == "__main__":
    main()
