"""L47 Review 3 — Orkestrasi refactoring dalam langkah-langkah SANGAT kecil:
0) Characterization test pada r3_sebelum/ (baseline hijau).
1) Langkah 1: ekstrak validasi -> test.
2) Langkah 2: konstanta bernama -> test.
3) Langkah 3: ekstrak tarif_berat + tarif_jarak -> test.
4) Langkah 4: pisahkan penyesuaian layanan -> test.
5) Test pada r3_setelah/ (hasil akhir) + bandingkan semua hasil: IDENTIK.
Setiap langkah disimpan sebagai checkpoint (salinan) di r3_checkpoint/.
Jika satu langkah merah, langkah itu dibatalkan dan diulang lebih kecil —
test TIDAK PERNAH diubah agar sesuai kode baru.
"""
import os
import shutil
import sys

DIR = os.path.dirname(__file__)
sys.path.insert(0, DIR)
from r3_test_karakterisasi import jalankan_test  # noqa: E402

LANGKAH = [
    ("baseline (sebelum)", os.path.join(DIR, "r3_sebelum", "biaya.py")),
    ("langkah 1 (ekstrak validasi)", os.path.join(DIR, "r3_langkah1.py")),
    ("langkah 2 (konstanta bernama)", os.path.join(DIR, "r3_langkah2.py")),
    ("langkah 3 (ekstrak tarif)", os.path.join(DIR, "r3_langkah3.py")),
    ("langkah 4 (pisah layanan)", os.path.join(DIR, "r3_langkah4.py")),
    ("akhir (r3_setelah)", os.path.join(DIR, "r3_setelah", "biaya.py")),
]

shutil.rmtree(os.path.join(DIR, "r3_checkpoint"), ignore_errors=True)
baseline = None
for i, (nama, path_modul) in enumerate(LANGKAH):
    hasil = jalankan_test(path_modul)
    # Checkpoint: salinan file pada langkah ini
    tujuan = os.path.join(DIR, "r3_checkpoint", f"langkah{i}_{os.path.basename(path_modul)}")
    os.makedirs(os.path.dirname(tujuan), exist_ok=True)
    shutil.copyfile(path_modul, tujuan)
    if baseline is None:
        baseline = hasil
        print(f"[{nama}] baseline hijau, checkpoint tersimpan")
    else:
        assert hasil == baseline, f"PERILAKU BERUBAH pada {nama} — batalkan langkah ini!"
        print(f"[{nama}] test hijau, hasil IDENTIK dengan baseline, checkpoint tersimpan")

print("\nL47 Review 3 OK")
print("REFLEKSI (3 kalimat). Perilaku yang sengaja dipertahankan: seluruh tarif "
      "bertingkat beserta batas-batasnya (5/10 kg, 20/50 km) dan urutan penyesuaian "
      "(ekspres dulu, lalu diskon member) — semuanya dijepit test karakterisasi. "
      "Bagian yang kini paling mudah dibaca: hitung_biaya_kirim() tinggal 3 baris "
      "— validasi, jumlah tarif, terapkan layanan — tiap tarif bertingkat punya "
      "fungsinya sendiri dengan nama yang jelas. Code smell yang masih tersisa: "
      "tarif_berat() dan tarif_jarak() masih menduplikasi pola bertingkat yang "
      "sama (bisa digeneralisasi jadi satu fungsi tarif_bertingkat), dan diskon "
      "member yang menempel di biaya kirim sebaiknya pindah ke modul harga.")
