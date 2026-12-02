"""L42 — simulasi SharedPreferences dengan file JSON (penyimpanan kunci-nilai).
Meniru alur main.dart: buka aplikasi -> baca tema+favorit -> ganti tema ->
tambah 3 favorit -> TUTUP aplikasi (proses berakhir) -> BUKA LAGI (proses baru)
-> pilihan harus tetap tersimpan.
"""
import json
import os
import subprocess
import sys

BERKAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prefs.json")

def baca():
    if not os.path.exists(BERKAS):
        return {"temaGelap": False, "favorit": []}
    with open(BERKAS, encoding="utf-8") as f:
        return json.load(f)

def simpan(prefs):
    with open(BERKAS, "w", encoding="utf-8") as f:
        json.dump(prefs, f)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "sesi1":
        # Sesi pertama: buka aplikasi, ganti tema, tambah 3 favorit, tutup.
        prefs = baca()
        assert prefs == {"temaGelap": False, "favorit": []}, prefs
        prefs["temaGelap"] = True
        prefs["favorit"] = ["Kopi susu", "Buku Flutter", "Sepeda"]
        simpan(prefs)
        print("Sesi 1: tema gelap ON, 3 favorit disimpan, aplikasi ditutup")
    elif mode == "sesi2":
        # Sesi kedua (proses baru): buka lagi, pilihan harus tetap ada.
        prefs = baca()
        print("Sesi 2 (buka ulang):", prefs)
        assert prefs["temaGelap"] is True
        assert prefs["favorit"] == ["Kopi susu", "Buku Flutter", "Sepeda"]
        print("L42 OK: tema + favorit tetap tersimpan setelah buka ulang")
