"""Review 517 ronde 2 — OWASP API: serang-dan-perbaiki endpoint pencarian/login.

Endpoint tiruan Python + SQLite in-memory (stdlib saja).
Versi RENTAN hanya untuk demo lokal: query digabung string, output tidak
di-escape, field ekstra diterima mentah (mass assignment).
Versi AMAN: parameterized query, validasi tipe, allowlist field, escape output.
"""
import html
import sqlite3

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute(
    "CREATE TABLE users (id INTEGER PRIMARY KEY, nama TEXT, email TEXT, is_admin INTEGER)"
)
db.executemany(
    "INSERT INTO users VALUES (?, ?, ?, ?)",
    [
        (1, "andi", "[EMAIL-REDACTED]", 0),
        (2, "budi", "[EMAIL-REDACTED]", 0),
        (3, "citra", "[EMAIL-REDACTED]", 1),
    ],
)
db.commit()


def rows_to_list(rows):
    return [dict(r) for r in rows]


# ---------------------------------------------------------------- versi rentan
def cari_rentan(q):
    """RENTAN (demo lokal saja): input digabung langsung ke teks SQL dan
    dipantulkan ke HTML tanpa escape."""
    sql = f"SELECT id, nama, email, is_admin FROM users WHERE nama = '{q}'"
    try:
        hasil = rows_to_list(db.execute(sql).fetchall())
    except sqlite3.Error as e:
        return 500, {"error": str(e)}
    return 200, {"hasil": hasil, "html": f"<p>Hasil untuk: {q}</p>"}


def update_profil_rentan(user_id, payload):
    """RENTAN: semua field payload ditulis apa adanya (mass assignment)."""
    for field, nilai in payload.items():
        db.execute(f"UPDATE users SET {field} = ? WHERE id = ?", (nilai, user_id))
    db.commit()
    return 200, {"ok": True}


# ------------------------------------------------------------------ versi aman
def cari_aman(q):
    """AMAN: validasi tipe dulu, lalu parameterized query (?), output di-escape."""
    if not isinstance(q, str):
        return 400, {"error": "parameter 'q' harus string"}
    hasil = rows_to_list(
        db.execute(
            "SELECT id, nama, email, is_admin FROM users WHERE nama = ?", (q,)
        ).fetchall()
    )
    return 200, {
        "hasil": hasil,
        "html": f"<p>Hasil untuk: {html.escape(q)}</p>",
    }


FIELD_BOLEH = {"nama", "email"}  # allowlist: is_admin TIDAK termasuk


def update_profil_aman(user_id, payload):
    """AMAN: hanya field allowlist yang ditulis; field lain diabaikan dan
    dilaporkan, tipe tiap field divalidasi."""
    if not isinstance(payload, dict):
        return 400, {"error": "body harus objek JSON"}
    diabaikan = [f for f in payload if f not in FIELD_BOLEH]
    for field in FIELD_BOLEH & payload.keys():
        if not isinstance(payload[field], str) or not payload[field].strip():
            return 400, {"error": f"field '{field}' harus string tidak kosong"}
        db.execute(
            f"UPDATE users SET {field} = ? WHERE id = ?", (payload[field], user_id)
        )
    db.commit()
    return 200, {"ok": True, "field_diabaikan": diabaikan}


def is_admin(user_id):
    return db.execute(
        "SELECT is_admin FROM users WHERE id = ?", (user_id,)
    ).fetchone()[0]


# ---------------------------------------------------------------------- uji
def main():
    payload_sqli = "' OR '1'='1"
    payload_xss = "<script>alert(1)</script>"

    # (1) SQL injection: rentan bocor semua baris, aman 0 baris.
    status, body = cari_rentan(payload_sqli)
    print(f"[rentan] SQLi {payload_sqli!r} -> {status}, {len(body['hasil'])} baris")
    assert status == 200 and len(body["hasil"]) == 3, "rentan harus bocor 3 baris"

    status, body = cari_aman(payload_sqli)
    print(f"[aman]   SQLi {payload_sqli!r} -> {status}, {len(body['hasil'])} baris")
    assert status == 200 and len(body["hasil"]) == 0, "aman tidak boleh bocor"

    # (2) XSS reflected: rentan memantulkan mentah, aman ter-escape.
    _, body_rentan = cari_rentan(payload_xss)
    assert payload_xss in body_rentan["html"], "rentan memantulkan script mentah"
    status, body = cari_aman(payload_xss)
    print(f"[aman]   XSS -> {status}, html={body['html']}")
    assert status == 200
    assert "<script>" not in body["html"]
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in body["html"]

    # (3) Tipe salah (objek/array, ala NoSQL injection): ditolak 400.
    for payload_tipe in ({"$ne": None}, ["andi"], 123, None):
        status, body = cari_aman(payload_tipe)
        print(f"[aman]   tipe salah {payload_tipe!r} -> {status} {body}")
        assert status == 400

    # (4) Field ekstra isAdmin: rentan menaikkan hak, aman mengabaikan.
    assert is_admin(1) == 0
    update_profil_rentan(1, {"is_admin": 1})  # demo kerentanan mass assignment
    assert is_admin(1) == 1, "rentan: is_admin ikut tertulis"
    db.execute("UPDATE users SET is_admin = 0 WHERE id = 1")
    db.commit()

    status, body = update_profil_aman(
        1, {"nama": "andi", "isAdmin": True, "is_admin": 1}
    )
    print(f"[aman]   mass assignment -> {status} {body}, is_admin(1)={is_admin(1)}")
    assert status == 200
    assert is_admin(1) == 0, "aman: is_admin tidak boleh berubah"
    assert set(body["field_diabaikan"]) == {"isAdmin", "is_admin"}

    # Request normal tetap 200 dan menemukan tepat 1 baris.
    status, body = cari_aman("andi")
    print(f"[aman]   normal 'andi' -> {status}, {body['hasil']}")
    assert status == 200 and len(body["hasil"]) == 1
    assert body["hasil"][0]["email"] == "[EMAIL-REDACTED]"

    print("PASS review-517: SQLi tertahan, XSS ter-escape, tipe salah 400, "
          "isAdmin diabaikan, request normal 200")


if __name__ == "__main__":
    main()
