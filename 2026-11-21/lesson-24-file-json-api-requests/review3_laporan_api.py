"""L24 — Putaran 3 (reviewId 51): laporan_api.py.

1) GET 30 todo dari jsonplaceholder dengan timeout=10.
2) Tangani kegagalan: try/except RequestException, cek status_code;
   jika bukan 200 atau terjadi timeout, cetak pesan error yang jelas
   lalu berhenti TANPA membuat file yang rusak.
3) Filter hanya completed == True, transformasi tiap item menjadi
   dict baru berisi id, userId, dan title dalam huruf kapital.
4) Simpan hasil filter ke todo_selesai.json (with open, json.dump
   indent=2, ensure_ascii=False).
5) Baca kembali file itu (with open, json.load), tangani
   FileNotFoundError dan json.JSONDecodeError.
6) Cetak laporan rapi dari data yang dibaca kembali (bukan dari
   data mentah API): total todo selesai, jumlah per userId,
   dan 3 judul pertama.
"""

import json
import sys
from collections import Counter

import requests

URL = "https://jsonplaceholder.typicode.com/todos?_limit=30"
FILE_HASIL = "todo_selesai.json"


def ambil_todos():
    try:
        respons = requests.get(URL, timeout=10)
    except requests.exceptions.Timeout:
        print("ERROR: Permintaan ke API kehabisan waktu (timeout 10 detik).")
        return None
    except requests.exceptions.ConnectionError:
        print("ERROR: Tidak dapat terhubung ke API — periksa koneksi internet.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Gagal mengambil data dari API: {e}")
        return None

    if respons.status_code != 200:
        print(f"ERROR: API mengembalikan status code {respons.status_code} "
              f"(bukan 200) — data tidak diproses, file tidak dibuat.")
        return None

    try:
        return respons.json()
    except ValueError:
        print("ERROR: Respons API bukan JSON yang valid — data tidak diproses.")
        return None


def main():
    data = ambil_todos()
    if data is None:
        sys.exit(1)

    selesai = [
        {"id": item["id"], "userId": item["userId"],
         "title": item["title"].upper()}
        for item in data
        if item.get("completed") is True
    ]

    with open(FILE_HASIL, "w", encoding="utf-8") as f:
        json.dump(selesai, f, indent=2, ensure_ascii=False)
    print(f"Disimpan {len(selesai)} todo selesai ke {FILE_HASIL}")

    try:
        with open(FILE_HASIL, "r", encoding="utf-8") as f:
            dari_file = json.load(f)
    except FileNotFoundError:
        print(f"ERROR: File {FILE_HASIL} tidak ditemukan.")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"ERROR: File {FILE_HASIL} rusak (JSON tidak valid): {e}")
        sys.exit(1)

    # Laporan dihitung dari data yang dibaca kembali dari file.
    per_user = Counter(item["userId"] for item in dari_file)

    print("--- Laporan Todo Selesai ---")
    print(f"Total todo selesai: {len(dari_file)}")
    print("Jumlah todo selesai per userId:")
    for user_id in sorted(per_user):
        print(f"  User {user_id}: {per_user[user_id]} todo selesai")
    print("3 judul pertama:")
    for item in dari_file[:3]:
        print(f"  - {item['title']}")


if __name__ == "__main__":
    main()
