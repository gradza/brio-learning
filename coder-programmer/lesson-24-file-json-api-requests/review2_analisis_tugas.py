"""L24 Putaran 2 (reviewId 44) — analisis_tugas.py

Ambil 30 todos dari JSONPlaceholder, saring yang belum selesai,
urutkan berdasarkan userId lalu id, simpan ke tugas_belum_selesai.json,
lalu baca kembali dan cetak ringkasan rapi.

Tahan banting: API gagal (RequestException / status bukan 200) -> pesan
error jelas dan berhenti TANPA membuat file kosong; file tidak
ditemukan saat dibaca kembali -> ditangani FileNotFoundError.
"""

import json
from collections import Counter

import requests

URL = "https://jsonplaceholder.typicode.com/todos?_limit=30"
OUTPUT = "tugas_belum_selesai.json"


def ambil_tugas():
    try:
        response = requests.get(URL, timeout=10)
    except requests.exceptions.RequestException as e:
        print(f"ERROR: gagal terhubung ke API: {e}")
        return None
    if response.status_code != 200:
        print(f"ERROR: API mengembalikan status {response.status_code} "
              f"(diharapkan 200). Program dihentikan, file tidak dibuat.")
        return None
    return response.json()


def main():
    data = ambil_tugas()
    if data is None:
        return  # berhenti tanpa membuat file kosong

    belum_selesai = [t for t in data if t.get("completed") is False]
    belum_selesai.sort(key=lambda t: (t["userId"], t["id"]))

    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(belum_selesai, f, indent=2, ensure_ascii=False)
    print(f"Disimpan {len(belum_selesai)} tugas belum selesai ke {OUTPUT}")

    # Baca kembali file hasil
    try:
        with open(OUTPUT, encoding="utf-8") as f:
            tugas = json.load(f)
    except FileNotFoundError:
        print(f"ERROR: file {OUTPUT} tidak ditemukan.")
        return

    # Ringkasan rapi
    print("--- Ringkasan Tugas Belum Selesai ---")
    print(f"Jumlah total tugas belum selesai: {len(tugas)}")
    per_user = Counter(t["userId"] for t in tugas)
    print("Jumlah tugas per userId:")
    for user_id in sorted(per_user):
        print(f"  User {user_id}: {per_user[user_id]} tugas")
    print("5 tugas pertama:")
    for t in tugas[:5]:
        print(f"[ ] (User {t['userId']}) - {t['title']}")


if __name__ == "__main__":
    main()
