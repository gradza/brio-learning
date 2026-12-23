"""496 r3: audit klaim portofolio + clone bersih proyek unggulan lokal
dan jalankan hanya mengikuti petunjuk tertulis; ukur waktu.
Jujur: clone = salin folder lokal ke folder bersih (bukan git clone
GitHub), dinyatakan apa adanya.
"""
import pathlib, shutil, subprocess, sys, tempfile, time

KLAIM = [
    ("Aman: secret tidak bocor", "491 r2/r3 run: git log membuktikan "
     "riwayat, hook menolak, log termasking", "pertahankan, tautkan run"),
    ("Siap produksi", "belum ada deploy/pengguna nyata",
     "LUNAKKAN: 'siap didemokan lokal' (diperbaiki di bawah)"),
    ("Mudah digunakan", "clone bersih + 1 perintah, diukur di bawah",
     "tambah README 1 baris perintah"),
    ("Cepat", "run hitungan detik, tanpa benchmark pembanding",
     "hapus klaim cepat sampai ada angka"),
    ("Teruji", "assert di main.py, 300 kasus acak di 495 r3",
     "tautkan perintah uji"),
]
for klaim, bukti, tindak in KLAIM:
    print(f"Klaim: {klaim} | Bukti: {bukti} | Tindak lanjut: {tindak}")

sumber = pathlib.Path(__file__).resolve().parents[1] / "review-491-r2"
assert (sumber / "main.py").exists()
with tempfile.TemporaryDirectory() as td:
    bersih = pathlib.Path(td) / "proyek"
    shutil.copytree(sumber, bersih)
    (bersih / "README.md").write_text(
        "# Jalankan\n\npython3 main.py\n")
    mulai = time.time()
    r = subprocess.run([sys.executable, "main.py"], cwd=bersih,
                       capture_output=True, text=True)
    durasi = time.time() - mulai
    assert r.returncode == 0 and "491 r2 OK" in r.stdout, r.stderr
    print(f"clone bersih -> python3 main.py lulus dalam {durasi:.2f} dtk, "
          "tanpa langkah tersembunyi")
print("Perbaikan 1 (klaim dilunakkan): 'siap produksi' -> "
      "'siap didemokan lokal, belum di-deploy'.")
print("Perbaikan 2: catatan keputusan di KEPUTUSAN.md folder ini.")
print("496 r3 OK (salin lokal, bukan git clone GitHub)")
