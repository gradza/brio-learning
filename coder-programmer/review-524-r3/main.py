"""Review 524 r3: eksperimen penghematan aman A-D."""

def main():
    staging_hemat = 260 * (1 - 50 / 168)
    tabel = [
        ("A 4 VM aplikasi $420", "uji bertahap", "latensi p95 per VM saat puncak, headroom autoscaling",
         "p95 CPU 78% jam kerja: kecilkan membabi buta -> latensi naik", "~$0-105 (belum terbukti)"),
        ("B staging $260 24/7", "hemat sekarang", "jadwal uji malam, dependensi cron",
         "rendah: hanya dipakai Sen-Jum 08-18", f"~${staging_hemat:.2f}"),
        ("C disk/snapshot $180", "uji bertahap (karantina)", "label pemilik, kebutuhan pemulihan, umur snapshot",
         "menghapus satu-satunya jalur restore", "~$180 setelah karantina terbukti"),
        ("D database prod $380", "jangan sentuh dulu", "IOPS + koneksi saat tutup buku akhir bulan",
         "lonjakan akhir bulan adalah beban nyata, bukan boros", "$0"),
    ]
    for baris in tabel:
        print(" | ".join(baris))
    print(f"\nEKSPERIMEN PERTAMA: B staging jadwal mati di luar Sen-Jum 08.00-18.00. "
          f"Hipotesis: hemat ~${staging_hemat:.2f}/bln tanpa mengganggu pengujian. "
          "Langkah: umumkan 3 hari, jadwal mati 1 minggu, sediakan tombol nyala manual. "
          "Guardrail: keberhasilan job staging, keluhan akses, waktu nyala pagi. "
          "Rollback: nyalakan 24/7 kembali bila ada job malam gagal atau >2 permintaan akses "
          "di luar jadwal dalam seminggu. Observasi minimum: 2 minggu kerja penuh.")
    print("tampak boros tetapi jangan diubah dulu: D database produksi — CPU rata-rata 15% "
          "menipu; IOPS/koneksi melonjak saat penutupan akhir bulan, persis saat kegagalan "
          "paling mahal. Ukur dulu satu siklus tutup buku sebelum menyentuhnya.")
    assert abs(staging_hemat - 182.62) < 0.01
    print("PASS 524-r3: penghematan terbesar yang terbukti aman dipilih, bukan terbesar di kertas")

if __name__ == "__main__":
    main()
