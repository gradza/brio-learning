"""Lab lokal NoSQL injection (BS51) — tiruan query MongoDB di Python.
TIDAK menyentuh sistem nyata; semua data fiktif di memori.
Jalankan: python3 lab_nosql.py"""
import copy

USERS = [
    {"username": "admin", "password": "s3cret-admin", "role": "admin"},
    {"username": "budi", "password": "budi123", "role": "user"},
]

def match(doc, query):
    """Operator MongoDB minimal: $ne, $regex, equality."""
    for k, v in query.items():
        if isinstance(v, dict):
            if "$ne" in v and doc.get(k) == v["$ne"]:
                return False
            if "$regex" in v:
                import re
                if not re.search(v["$regex"], str(doc.get(k, ""))):
                    return False
        elif doc.get(k) != v:
            return False
    return True

def login_rentan(query):
    """Login rentan: query dari user langsung dipakai sebagai filter."""
    for u in USERS:
        if match(u, query):
            return u
    return None

def login_aman(username, password):
    """Perbaikan: input dipaksa string + query berparameter (equality only)."""
    if not isinstance(username, str) or not isinstance(password, str):
        return None
    for u in USERS:
        if u["username"] == username and u["password"] == password:
            return u
    return None

if __name__ == "__main__":
    print("1. Login valid :", login_rentan({"username": "budi", "password": "budi123"})["username"])
    print("2. Login salah :", login_rentan({"username": "budi", "password": "salah"}))
    # Payload $ne: password apa pun bukan "" -> bypass
    pwn = login_rentan({"username": "admin", "password": {"$ne": ""}})
    print("3. Bypass $ne :", pwn["username"], "| role:", pwn["role"], "-> INJEKSI BERHASIL")
    # Payload $regex: cari user yang password-nya diawali 's3c'
    pwn2 = login_rentan({"username": {"$regex": "^adm"}, "password": {"$regex": "^s3c"}})
    print("4. Bypass $regex:", pwn2["username"], "-> INJEKSI BERHASIL")
    # Perbaikan: payload yang sama ditolak karena bukan string
    print("5. Aman vs $ne :", login_aman("admin", {"$ne": ""}))
    print("6. Aman login valid:", login_aman("admin", "s3cret-admin")["username"])
    print("7. Aman login salah:", login_aman("admin", "salah"))
    assert pwn and pwn["role"] == "admin"
    assert login_aman("admin", {"$ne": ""}) is None
    print("KESIMPULAN: $ne/$regex membedakan respons (login berhasil vs gagal);")
    print("perbaikan = paksa tipe string + equality query, jangan teruskan objek query mentah.")
