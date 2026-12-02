"""L42 Review 3 — Bukti persistensi + preferensi lintas restart.
SESI 1 (proses A): simpan nama pengguna + urutan 'deadline' (prefs), tambah 5
tugas (judul + deskripsi + deadline), tandai 1 selesai, cari 'rapat'.
FORCE-CLOSE (proses A keluar) -> SESI 2 (proses B): baca semua tugas terurut
deadline + prefs (nama + urutan harus tetap), tambah 1 tugas baru, hapus 1
tugas lama -> SESI 3 (proses C): baca lagi, perubahan sesi 2 harus ada.
"""
import json
import os
import subprocess
import sys

DIR = os.path.dirname(__file__)
DB = os.path.join(DIR, "r3_tugas.db")
PREFS = os.path.join(DIR, "r3_prefs.json")
for f in (DB, PREFS):
    if os.path.exists(f):
        os.remove(f)

def jalankan(*args):
    out = subprocess.run([sys.executable, os.path.join(DIR, "review3_tugas.py"), *args],
                         capture_output=True, text=True, check=True)
    return out.stdout.strip()

# --- SESI 1 ---
jalankan("set-nama", "Brio")
jalankan("set-urut", "deadline")
for judul, deskripsi, deadline in [
    ("Belajar Flutter", "Bab API dan Future", "2026-11-22"),
    ("Rapat tim pagi", "Sprint planning", "2026-11-23"),
    ("Belanja mingguan", "Sayur dan buah", "2026-11-23"),
    ("Olahraga sore", "Lari 5 km", "2026-11-24"),
    ("Rapat evaluasi", "Retrospektif sprint", "2026-11-25"),
]:
    jalankan("tambah", judul, deskripsi, deadline)
jalankan("selesai", "2")
cari = json.loads(jalankan("cari", "rapat"))
assert len(cari) == 2, cari
print("SESI 1: 5 tugas + 1 selesai + cari 'rapat' = 2 hasil. Proses keluar = force-close.")

# --- SESI 2 (proses baru) ---
daftar = json.loads(jalankan("daftar", "deadline"))
prefs = json.loads(jalankan("prefs"))
print("SESI 2 (buka lagi, urut deadline):", [(r[1], r[3], r[4]) for r in daftar])
print("SESI 2 prefs:", prefs)
assert len(daftar) == 5
assert [r[3] for r in daftar] == sorted(r[3] for r in daftar), "harus terurut deadline"
assert daftar[1][4] == 1, "status selesai harus bertahan"
assert prefs == {"nama_pengguna": "Brio", "urutan_terakhir": "deadline"}
print("Persistensi OK: tugas + status + nama pengguna + pilihan urutan bertahan.")
jalankan("tambah", "Baca buku", "Bab testing", "2026-11-26")
jalankan("hapus", "3")  # hapus 'Belanja mingguan'
print("SESI 2: tambah 1 tugas baru + hapus 1 tugas lama.")

# --- SESI 3 (proses baru lagi) ---
daftar3 = json.loads(jalankan("daftar", "deadline"))
judul3 = [r[1] for r in daftar3]
print("SESI 3 (buka lagi):", judul3)
assert len(daftar3) == 5
assert "Baca buku" in judul3 and "Belanja mingguan" not in judul3
print("L42 Review 3 OK")
