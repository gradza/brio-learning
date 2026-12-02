"""L42 Review 2 — Bukti persistensi lintas sesi.
SESI 1 (proses A): tambah 5 tugas, toggle 1 selesai, ubah 1 judul, hapus 1.
"Mode pesawat + force-close": proses A keluar; TIDAK ada jaringan yang dipakai
(sqlite lokal). SESI 2 (proses B, baru): baca semua tugas -> harus tetap ada
dengan perubahan sesi 1. Pencarian 'rapat' harus menemukan tugas yang dicari.
"""
import json
import os
import subprocess
import sys

DIR = os.path.dirname(__file__)
DB = os.path.join(DIR, "r2_tugas.db")
if os.path.exists(DB):
    os.remove(DB)

def jalankan(*args):
    out = subprocess.run([sys.executable, os.path.join(DIR, "review2_tugas.py"), *args],
                         capture_output=True, text=True, check=True)
    return out.stdout.strip()

# --- SESI 1 ---
tugas = [
    ("Belajar Flutter", "2026-11-22"),
    ("Rapat tim pagi", "2026-11-23"),
    ("Belanja mingguan", "2026-11-23"),
    ("Olahraga sore", "2026-11-24"),
    ("Rapat evaluasi", "2026-11-25"),
]
for judul, tanggal in tugas:
    jalankan("tambah", judul, tanggal)
jalankan("toggle", "2")                       # 'Rapat tim pagi' selesai
jalankan("ubah", "4", "Olahraga pagi")         # ubah judul id 4
jalankan("hapus", "3")                         # hapus 'Belanja mingguan'
print("SESI 1 selesai (5 tambah, 1 toggle, 1 ubah, 1 hapus). Proses keluar = force-close.")

# --- SESI 2 (proses baru, tanpa jaringan = mode pesawat) ---
daftar = json.loads(jalankan("daftar"))
print("SESI 2 (buka lagi):", daftar)
assert len(daftar) == 4, daftar
by_id = {r[0]: r for r in daftar}
assert by_id[1][1] == "Belajar Flutter" and by_id[1][3] == 0
assert by_id[2][1] == "Rapat tim pagi" and by_id[2][3] == 1, "toggle harus bertahan"
assert by_id[4][1] == "Olahraga pagi", "judul baru harus bertahan"
assert by_id[5][1] == "Rapat evaluasi"
assert 3 not in by_id, "tugas yang dihapus harus tetap hilang"
print("Persistensi OK: semua perubahan sesi 1 ada di sesi 2.")

cari = json.loads(jalankan("cari", "rapat"))
print("Cari 'rapat':", cari)
assert len(cari) == 2 and {r[1] for r in cari} == {"Rapat tim pagi", "Rapat evaluasi"}
print("Pencarian OK.")
print("L42 Review 2 OK")
