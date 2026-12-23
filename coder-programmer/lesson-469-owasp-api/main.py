"""469 OWASP API: ownership check server-side (BOLA), validasi input, least privilege."""

DB = {101: {"pemilik": "andi", "judul": "Catatan Andi"},
      102: {"pemilik": "budi", "judul": "Catatan Budi"}}

# Tabel endpoint least-privilege: (method, path) -> peran minimum
ENDPOINT = {("GET", "/catatan/{id}"): "pemilik",
            ("DELETE", "/catatan/{id}"): "pemilik",
            ("GET", "/admin/statistik"): "admin"}

def ambil_catatan(pengguna, peran, catatan_id):
    if not isinstance(catatan_id, int) or catatan_id <= 0:
        return 400, "id tidak valid"
    item = DB.get(catatan_id)
    if item is None:
        return 404, "tidak ditemukan"
    # Ownership check DI SERVER, bukan percaya ID dari klien (anti-BOLA/IDOR)
    if item["pemilik"] != pengguna and peran != "admin":
        return 403, "bukan pemilik"
    return 200, item["judul"]

assert ambil_catatan("andi", "user", 101) == (200, "Catatan Andi")
kode, _ = ambil_catatan("andi", "user", 102)   # ganti ID milik orang lain
assert kode == 403, "akses catatan orang lain harus 403"
assert ambil_catatan("andi", "user", "101; DROP")[0] == 400
assert ambil_catatan("andi", "user", 999)[0] == 404
assert ambil_catatan("sari", "admin", 102)[0] == 200
# Least privilege: user biasa tidak masuk endpoint admin
def boleh(peran, method, path):
    perlu = ENDPOINT.get((method, path))
    return perlu is not None and (peran == perlu or peran == "admin")
assert not boleh("user", "GET", "/admin/statistik")
assert boleh("admin", "GET", "/admin/statistik")
print("OK 469: BOLA ditolak 403, input divalidasi, tabel least-privilege ditegakkan")
