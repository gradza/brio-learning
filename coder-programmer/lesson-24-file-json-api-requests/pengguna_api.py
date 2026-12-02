"""L24 — File, JSON, dan API dengan requests.
Latihan: ambil 5 pengguna dari JSONPlaceholder, simpan ke pengguna.json,
baca kembali, lalu cetak nama + email dengan rapi.
Penanganan error: timeout, HTTP error (status code), dan error jaringan.
"""

import json

import requests

URL = "https://jsonplaceholder.typicode.com/users"
FILE = "pengguna.json"
JUMLAH = 5


def ambil_pengguna(url, jumlah=JUMLAH, timeout=10):
    """GET ke API; kembalikan list pengguna atau None bila gagal."""
    try:
        respons = requests.get(url, timeout=timeout)
    except requests.exceptions.Timeout:
        print("ERROR: Permintaan ke API kehabisan waktu (timeout).")
        return None
    except requests.exceptions.ConnectionError:
        print("ERROR: Tidak bisa terhubung ke API (periksa jaringan).")
        return None
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Permintaan gagal: {e}")
        return None

    print(f"Status code: {respons.status_code}")
    if respons.status_code != 200:
        print(f"ERROR: API mengembalikan status {respons.status_code}, "
              "bukan 200 — data tidak diambil.")
        return None

    data = respons.json()
    return data[:jumlah]


def simpan_json(data, nama_file):
    with open(nama_file, "w", encoding="utf-8") as berkas:
        json.dump(data, berkas, indent=2, ensure_ascii=False)
    print(f"Disimpan {len(data)} pengguna ke {nama_file}")


def baca_dan_cetak(nama_file):
    with open(nama_file, encoding="utf-8") as berkas:
        data = json.load(berkas)

    print("--- Daftar pengguna (dari pengguna.json) ---")
    for i, p in enumerate(data, start=1):
        print(f"{i}. {p['name']} — {p['email']}")
    return data


def main():
    pengguna = ambil_pengguna(URL)
    if pengguna is None:
        print("Gagal mengambil data; program berhenti tanpa crash.")
        return

    simpan_json(pengguna, FILE)
    baca_dan_cetak(FILE)


if __name__ == "__main__":
    main()
