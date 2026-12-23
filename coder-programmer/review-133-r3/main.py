"""PATCH /profil + POST /login: allowlist, validasi, rate-limit, log aman."""
import time
profil = {"id": 1, "nama": "Budi", "foto": "budi.png", "role": "user",
          "saldo": 50000, "password_hash": "$2b$hash"}
log_keamanan = []
IZIN = {"nama", "foto"}

def patch_profil(body):
    for k, v in body.items():
        if k not in IZIN:
            continue  # role/saldo/isAdmin diabaikan, bukan disimpan
        if k == "nama" and (not isinstance(v, str) or not (1 <= len(v) <= 50)):
            return 400, {"error": "nama harus teks 1-50 karakter"}
        if k == "foto" and not isinstance(v, str):
            return 400, {"error": "foto harus teks"}
        profil[k] = v
    return 200, {k: profil[k] for k in ("id", "nama", "foto", "role")}

gagal = {}
def login(ip, akun, password):
    kunci = (ip, akun)
    if gagal.get(kunci, 0) >= 5:
        log_keamanan.append((time.time(), "/login", "429"))
        return 429
    if password != "benar-uji":
        gagal[kunci] = gagal.get(kunci, 0) + 1
        log_keamanan.append((time.time(), "/login", "401"))
        return 401
    gagal[kunci] = 0
    return 200

kasus = []
s, r = patch_profil({"nama": "Budi", "role": "admin", "saldo": 999999})
kasus.append(("role/saldo lewat body", s, f"role={profil['role']} saldo={profil['saldo']}"))
assert profil["role"] == "user" and profil["saldo"] == 50000
s, r = patch_profil({"nama": 123}); kasus.append(("nama angka", s, r)); assert s == 400
s, r = patch_profil({"nama": "x" * 500}); kasus.append(("nama terlalu panjang", s, r)); assert s == 400
hasil = [login("1.2.3.4", "budi", "salah") for _ in range(6)]
kasus.append(("6x login gagal", hasil, "berikutnya 429")); assert hasil == [401]*5 + [429]
s, r = patch_profil({"nama": "Budi Baru"})
kasus.append(("respons profil", s, r)); assert "password_hash" not in str(r)
assert "salah" not in str(log_keamanan) and "benar-uji" not in str(log_keamanan)
for k in kasus: print(k)
print("133-r3 OK allowlist+validasi+rate-limit; log tanpa password; autentikasi saja tak cukup")
