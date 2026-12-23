"""480 r2: selamatkan dokumen keputusan kabur - pembuka <=150 kata
Masalah->Kriteria->Rekomendasi->Trade-off, tabel opsi, 3 komentar mentoring."""
import pathlib
HERE = pathlib.Path(__file__).parent
pembuka = (
    "Masalah: API berjalan di tiga instance dan sesi yang disimpan lokal membuat "
    "pengguna terlempar keluar secara acak saat request berpindah instance; keluhan "
    "login ulang mencapai 40 per minggu. Kriteria keputusan: konsistensi sesi antar "
    "instance, latensi baca sesi di bawah 10 milidetik, dan beban operasional yang "
    "sanggup ditanggung tim kecil. Rekomendasi: simpan sesi di Redis dengan masa "
    "kedaluwarsa 24 jam, berdasarkan pengukuran latensi baca 2 milidetik pada uji "
    "beban 500 request per detik. Trade-off terbesar: Redis menjadi dependensi "
    "bersama yang ketersediaannya wajib dipantau, dan kegagalannya berdampak ke "
    "semua instance sekaligus.")
kata = len(pembuka.split())
assert kata <= 150, kata
for bagian in ("Masalah:", "Kriteria keputusan:", "Rekomendasi:", "Trade-off terbesar:"):
    assert bagian in pembuka
assert "40 per minggu" in pembuka and "2 milidetik" in pembuka  # klaim ber bukti angka
opsi = [
    ("Sesi lokal per instance", "tidak konsisten", "0 ms", "rendah", "DITOLAK: akar masalah keluhan login ulang"),
    ("Redis bersama", "konsisten", "2 ms terukur", "sedang (pantau 1 layanan)", "DIPILIH"),
    ("Sticky session load balancer", "konsisten selama instance hidup", "0 ms", "rendah", "DITOLAK: sesi hilang saat instance restart/deploy"),
]
komentar = [
    ("Observasi: kalimat 'Redis lebih cepat' tanpa angka pembanding.",
     "Dampak: pembaca tidak bisa menilai apakah kecepatan itu cukup.",
     "Saran: tulis 'latensi baca sesi Redis terukur 2 ms vs 35 ms query database pada uji 500 rps'."),
    ("Observasi: alternatif yang dipertimbangkan tidak disebut.",
     "Dampak: pembaca mengira tidak ada pilihan lain dan mengulang perdebatan nanti.",
     "Saran: tambah tabel opsi termasuk sticky session beserta alasan penolakannya."),
    ("Observasi: konsekuensi operasional tidak ditulis.",
     "Dampak: tim on-call tidak tahu Redis kini dependensi kritis bersama.",
     "Saran: tulis 'kegagalan Redis berdampak ke semua instance; alert ketersediaan wajib aktif'."),
]
dok = "# ADR-001 (revisi): Sesi di Redis\n\n" + pembuka + f"\n\n({kata} kata)\n\n"
dok += "| Opsi | Konsistensi | Latensi | Operasional | Keputusan |\n|---|---|---|---|---|\n"
dok += "\n".join("| " + " | ".join(o) + " |" for o in opsi)
dok += "\n\nKomentar mentoring:\n" + "\n".join(
    f"{i}. {o} {d} {s}" for i, (o, d, s) in enumerate(komentar, 1)) + "\n"
(HERE / "adr-revisi.md").write_text(dok)
print(f"pembuka {kata} kata (<=150), 3 opsi dibandingkan, 3 komentar mentoring spesifik")
print("480 r2 OK")
