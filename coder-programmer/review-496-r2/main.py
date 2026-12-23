"""496 r2: audit portofolio lokal (pengganti jujur: tanpa mode incognito
GitHub di lingkungan ini; audit atas berkas proyek lokal nyata di
brio-belajar). Skor 1-5: masalah, bukti, kemudahan jalan, cerita teknis.
"""
import pathlib
AKAR = pathlib.Path(__file__).resolve().parents[2]  # brio-belajar/

PROYEK = [
    ("review-491 secrets (git dummy + rotasi)",
     "2026-12-21/review-491-r2/main.py", (5, 5, 5, 4)),
    ("review-492 serverless antrean idempoten",
     "2026-12-21/review-492-r2/main.py", (4, 5, 4, 5)),
    ("lesson-496 portofolio (set 20 Des)",
     "2026-12-20/lesson-496-portofolio-github/main.py", (3, 3, 4, 3)),
]
for nama, rel, skor in PROYEK:
    berkas = AKAR / rel
    assert berkas.exists(), berkas  # bukti bisa dijalankan, bukan klaim
    assert all(1 <= s <= 5 for s in skor)
    print(f"{nama}: skor {skor} total {sum(skor)}/20 bukti={rel}")

unggulan = max(PROYEK, key=lambda p: sum(p[2]))
print("Pin paling atas:", unggulan[0])
print("Justifikasi: masalahnya nyata (secret bocor di riwayat git), "
      "buktinya bisa dijalankan ulang siapa pun dalam hitungan detik, "
      "dan ceritanya menunjukkan keputusan rotasi vs sekadar menghapus "
      "commit — itu yang dicari rekruter dalam 3 menit.")
print("3 perbaikan dampak terbesar: (1) README unggulan dengan perintah "
      "jalan 1 baris + keluaran contoh; (2) demo/GIF atau log hasil "
      "terverifikasi; (3) bagian Keputusan & Trade-off di README "
      "(lihat KEPUTUSAN.md), bukan mempercantik tampilan.")
print("496 r2 OK (audit lokal, bukan incognito GitHub)")
