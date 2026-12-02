"""L39 — Virtualenv, pip, dan Manajemen Paket (Python & Data).
Latihan Space: buat folder proyek baru, buat virtualenv, aktifkan, pasang requests,
script kecil mengambil data dari API publik, buat requirements.txt dengan pip freeze,
hapus folder venv dan bangun ulang dari requirements.txt.
Script ini (dijalankan DARI DALAM venv) mengambil 1 pengguna dari API publik.
"""
import requests

def main():
    res = requests.get("https://jsonplaceholder.typicode.com/users/1", timeout=15)
    res.raise_for_status()
    data = res.json()
    print(f"Nama: {data['name']}")
    print(f"Email: {data['email']}")
    print(f"Kota: {data['address']['city']}")
    assert data["name"] == "Leanne Graham"
    assert data["email"] == "[EMAIL-REDACTED]"
    print("L39 OK: data API publik berhasil diambil dari dalam venv")

if __name__ == "__main__":
    main()
