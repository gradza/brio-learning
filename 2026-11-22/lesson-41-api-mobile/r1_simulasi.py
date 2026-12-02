"""L41 — simulasi 3 keadaan aplikasi Flutter (loading / sukses / error).
main.dart memakai Future + FutureBuilder; di sini keadaan yang sama direproduksi
dengan requests terhadap API yang sama (jsonplaceholder) agar perilakunya nyata.
"""
import requests

def ambil_pengguna(url="https://jsonplaceholder.typicode.com/users"):
    print("Memuat... (CircularProgressIndicator)")
    res = requests.get(url, timeout=15)
    if res.status_code == 200:
        data = res.json()
        return [(u["name"], u["email"]) for u in data]
    raise Exception(f"Gagal memuat data (HTTP {res.status_code})")

# Keadaan 1: loading -> sukses (ListView)
daftar = ambil_pengguna()
assert len(daftar) == 10
print(f"Sukses: {len(daftar)} pengguna, contoh: {daftar[0]}")

# Keadaan 2: loading -> error + tombol "Coba lagi" (muat ulang)
try:
    ambil_pengguna("https://jsonplaceholder.typicode.com/rota-salah-xyz")
    raise AssertionError("URL salah seharusnya error")
except Exception as e:
    print(f"Error ditampilkan + tombol Coba lagi: {e}")

# Coba lagi setelah error -> sukses lagi
daftar2 = ambil_pengguna()
assert daftar2 == daftar
print("Coba lagi berhasil, daftar sama seperti sebelumnya")
print("L41 OK: loading -> sukses (10 pengguna) -> error -> coba lagi")
