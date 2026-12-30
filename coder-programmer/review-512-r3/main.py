"""Mentoring terbalik: junior ingin langsung menambah Redis (stdlib).

Memvalidasi respons mentoring <=350 kata: 3 pertanyaan klarifikasi,
>=2 opsi dengan trade-off, kriteria keputusan, eksperimen 30 menit dengan
metrik sebelum-sesudah dan kondisi pembuktian salah, pertanyaan refleksi.
"""

RESPONSE = """Sebelum memilih Redis, boleh kita gali dulu? Bagian mana persisnya yang
lambat — halaman, endpoint, atau query tertentu? Apa bukti pengukurannya:
berapa milidetik sekarang dan targetnya berapa? Seberapa sering data itu
berubah, dan seberapa basi data yang masih boleh ditampilkan?

Ada dua opsi utama. Pertama, optimasi query dan indeks: sering menyelesaikan
akar masalah tanpa komponen baru, tetapi butuh waktu menganalisis query dan
tidak menolong bila beban memang berulang membaca data yang sama. Kedua,
cache Redis: sangat cepat untuk bacaan berulang, tetapi menambah biaya
operasional, kompleksitas invalidasi, dan risiko data basi.

Kriteria keputusan: pilih optimasi query bila satu-dua query mendominasi
waktu dan datanya sering berubah; pilih cache bila query sudah wajar, data
jarang berubah, dan bacaan yang sama berulang sangat banyak. Cache tidak
tepat bila kita belum tahu bagian mana yang lambat.

Eksperimen 30 menit: ukur p95 endpoint terlambat dan query terlamanya
sekarang, tambahkan indeks atau perbaiki query itu di lingkungan uji, lalu
ukur lagi. Jika p95 turun ke target, dugaan 'perlu Redis' terbukti belum
perlu; jika query sudah cepat tetapi endpoint tetap lambat karena bacaan
berulang, cache mulai masuk akal.

Menurutmu, dari bukti yang akan kamu kumpulkan itu, langkah berikutnya apa?"""

CHECKS = {
    "tiga_pertanyaan_klarifikasi": RESPONSE.count("?") >= 4,  # 3 klarifikasi + refleksi
    "dua_opsi": "optimasi query" in RESPONSE and "cache Redis" in RESPONSE,
    "tradeoff": all(k in RESPONSE for k in ("biaya", "kompleksitas", "data basi")),
    "kriteria": "Kriteria keputusan" in RESPONSE,
    "eksperimen_30_menit": "Eksperimen 30 menit" in RESPONSE and "p95" in RESPONSE,
    "kondisi_salah": "terbukti belum" in RESPONSE,
    "refleksi": RESPONSE.rstrip().endswith("langkah berikutnya apa?"),
}


def main() -> None:
    words = len(RESPONSE.split())
    assert words <= 350, words
    assert all(CHECKS.values()), CHECKS
    # Respons instruksi langsung harus gagal cek yang sama.
    bad = "Install Redis, pasang library cache, lalu deploy."
    assert "Kriteria keputusan" not in bad and bad.count("?") == 0
    print(f"respons mentoring: {words} kata, cek: {CHECKS}")
    print("OK 512-r3: klarifikasi, opsi, kriteria, eksperimen, refleksi — assert lulus")


if __name__ == "__main__":
    main()
