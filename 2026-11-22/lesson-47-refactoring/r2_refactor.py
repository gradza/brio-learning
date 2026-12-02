"""L47 Review 2 — Orkestrasi refactoring dalam langkah kecil:
1) Jalankan characterization test pada r2_sebelum/ (jepit perilaku lama).
2) Simpan checkpoint (salinan) r2_sebelum/ -> r2_checkpoint/langkah1_sebelum.
3) Jalankan characterization test yang SAMA pada r2_setelah/.
4) Bandingkan: hasil kedua versi harus IDENTIK (tidak ada perilaku berubah).
Checkpoint memakai salinan file (bukan git) agar tiap langkah bisa dikembalikan.
"""
import os
import shutil
import sys

DIR = os.path.dirname(__file__)
sys.path.insert(0, DIR)
from r2_test_karakterisasi import jalankan_test  # noqa: E402

SEBELUM = os.path.join(DIR, "r2_sebelum")
SETELAH = os.path.join(DIR, "r2_setelah")
CHECKPOINT = os.path.join(DIR, "r2_checkpoint", "langkah1_sebelum")

print("Langkah 1 — characterization test pada SEBELUM:")
hasil_sebelum = jalankan_test(SEBELUM)
for k, v in hasil_sebelum.items():
    print(f"  {k}: {v}")

print("\nLangkah 2 — checkpoint (salinan r2_sebelum/):")
shutil.rmtree(os.path.join(DIR, "r2_checkpoint"), ignore_errors=True)
shutil.copytree(SEBELUM, CHECKPOINT)
print(f"  tersimpan di {CHECKPOINT}")

print("\nLangkah 3 — characterization test yang SAMA pada SETELAH:")
hasil_setelah = jalankan_test(SETELAH)
for k, v in hasil_setelah.items():
    print(f"  {k}: {v}")

print("\nLangkah 4 — bandingkan perilaku:")
assert hasil_sebelum == hasil_setelah, "PERILAKU BERUBAH — kembalikan ke checkpoint!"
print("  IDENTIK — tidak ada perilaku yang berubah.")
print("L47 Review 2 OK")
print("CATATAN: perilaku yang HAMPIR ikut berubah adalah pembulatan laporan. "
      "Bila helper disalin mentah dari checkout (round di mana-mana), total "
      "laporan untuk subtotal 100001 akan berubah 99900.999 -> 99901. Test "
      "karakterisasi menangkapnya (laporan_100001 harus tetap 99900.999), maka "
      "perbedaan itu dijadikan parameter eksplisit `bulatkan` di helper.")
