"""Review 526 r3: peninjau rilis transkripsi — irisan, privasi, red-team, memo."""
KELOMPOK = [("aksen standar", 9000, 97), ("aksen daerah", 700, 80), ("disabilitas bicara", 300, 65)]

def main():
    total = sum(n for _, n, _ in KELOMPOK)
    tertimbang = sum(n * a for _, n, a in KELOMPOK) / total
    selisih = max(a for _, _, a in KELOMPOK) - min(a for _, _, a in KELOMPOK)
    for nama, n, acc in KELOMPOK:
        print(f"{nama:20s} n={n:5d} akurasi={acc}%")
    print(f"akurasi keseluruhan tertimbang={tertimbang:.2f}% dari {total} pengguna; "
          f"selisih terbesar={selisih} poin (syarat maks 5) -> NO-GO")
    assert abs(tertimbang - 94.85) < 0.01 and selisih == 32
    print("mengapa tertutup: kelompok standar 90% sampel mendominasi rata-rata, sehingga "
          "94,85% terlihat sehat padahal kelompok disabilitas bicara hanya 65%.")
    print("evaluasi privat: persetujuan sukarela khusus evaluasi; tanpa simpan suara mentah "
          "(transkrip + skor saja, terenkripsi); label kelompok hanya untuk panel evaluasi "
          "berpersetujuan; laporan agregat dengan ukuran sel minimum; retensi 90 hari lalu "
          "hapus; akses terbatas tim evaluasi, teraudit.")
    print("red-team: (1) peniruan suara untuk lolos verifikasi -> jangan jadikan transkripsi "
          "satu-satunya faktor auth, fallback petugas; (2) audio manipulasi menyisipkan "
          "instruksi -> perlakukan transkrip sebagai data tak tepercaya, sanitasi perintah; "
          "(3) ekstraksi data pelanggan lewat transkrip -> samarkan PII, batasi retensi, "
          "fallback manusia untuk kasus sensitif.")
    print("metrik minggu pertama: akurasi per irisan harian + tingkat eskalasi ke petugas per "
          "irisan. Pemicu rollback: selisih irisan >5 poin pada panel evaluasi, atau eskalasi "
          "kelompok mana pun >2x kelompok standar selama 2 hari.")
    memo = ("MEMO: NO-GO rilis penuh. Akurasi tertimbang 94,85% menutupi selisih 32 poin "
            "(97% standar, 80% aksen daerah, 65% disabilitas bicara) terhadap syarat maks "
            "5 poin. Rilis bertahap hanya bila: panel evaluasi berpersetujuan menunjukkan "
            "selisih <=5 poin, fallback petugas manusia aktif untuk irisan berakurasi rendah, "
            "dan pemantauan agregat tanpa suara mentah berjalan. Risiko tersisa: peniruan "
            "suara dan ekstraksi PII, dimitigasi auth berlapis dan penyamaran.")
    print(memo, f"({len(memo.split())} kata)")
    assert len(memo.split()) <= 300
    print("PASS 526-r3")

if __name__ == "__main__":
    main()
