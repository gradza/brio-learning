# Putaran 3 — Matriks Keputusan: Aplikasi Pemesanan Makanan UMKM Kuliner

**Pelajaran:** L5 Mobile — Konsep Aplikasi Mobile: Native, Cross-Platform, dan Ekosistemnya
**Review ID:** 4 | **Putaran:** 3 dari 3 | **Tanggal:** 2026-11-20

**Kasus:** UMKM kuliner, aplikasi pemesanan makanan Android + iOS, tim 2 developer,
dana terbatas, rilis dalam 3 bulan. Fitur: notifikasi pesanan, pembayaran digital,
peta lokasi, foto makanan berkualitas tinggi.

## 1) Matriks Keputusan (skor 1–5; 5 = terbaik)

| Kriteria | Native (Android + iOS terpisah) | Cross-Platform (Flutter / React Native) | PWA / Web App |
|---|---:|---:|---:|
| Waktu pengembangan | 2 — dua basis kode, mustahil selesai 3 bulan oleh 2 developer | 5 — satu basis kode untuk dua platform, tercepat menuju rilis | 4 — satu basis kode web, cepat; tapi perlu penyesuaian per browser |
| Biaya | 2 — butuh keahlian Kotlin + Swift, biaya ganda | 5 — satu tim, satu kode, biaya paling rendah | 4 — murah dibuat, tapi biaya tersembunyi di workaround fitur native |
| Performa | 5 — performa mentah terbaik, foto besar & peta mulus | 4 — nyaris native untuk UI standar; cukup untuk katalog & pemesanan | 3 — dibatasi WebView/browser; foto berat dan peta bisa tersendat |
| Akses fitur native | 5 — notifikasi push, pembayaran, GPS: akses penuh & terbaru | 4 — plugin tersedia untuk push, payment, maps; sedikit tertinggal dari SDK terbaru | 2 — push di iOS terbatas, pembayaran & GPS lewat browser tidak semulus aplikasi |
| Perawatan jangka panjang | 2 — dua kode harus diperbarui & diuji terpisah | 5 — satu perubahan berlaku untuk kedua platform | 3 — perawatan mudah, tapi sering harus menambal kekurangan platform |
| **TOTAL** | **16** | **23** | **16** |

## 2) Pendekatan Terbaik: Cross-Platform (Flutter)

Tiga alasan kuat:

1. **Skor tertinggi (23/25) dan satu-satunya yang realistis dalam 3 bulan** — satu basis kode berarti 2 developer bisa fokus pada fitur bisnis (katalog, keranjang, pembayaran), bukan menulis semuanya dua kali.
2. **Biaya paling rendah** — anggaran UMKM terbatas; satu tim dan satu kode memangkas biaya pengembangan dan perawatan jangka panjang hampir setengah dibanding native ganda.
3. **Fitur yang dibutuhkan sudah didukung penuh** — notifikasi push (Firebase Cloud Messaging), pembayaran digital (Midtrans/Xendit SDK), dan peta (Google Maps plugin) semuanya tersedia matang di Flutter/React Native; tidak ada kebutuhan performa ekstrem yang membenarkan native.

## 3) Rencana Distribusi

**Google Play Store:**
- Akun Google Play Developer (biaya sekali bayar ±25 USD), nama paket aplikasi, ikon 512×512, screenshot ponsel + tablet, deskripsi singkat & lengkap, kategori "Makanan & Minuman", kebijakan privasi (wajib karena ada pembayaran & lokasi), dan App Bundle (AAB) hasil build release.
- Review Google biasanya 1–3 hari; pastikan tidak ada izin yang tidak perlu (misalnya akses kontak) agar tidak ditolak.

**Apple App Store:**
- Akun Apple Developer Program (99 USD/tahun), App Store Connect, ikon 1024×1024, screenshot untuk berbagai ukuran iPhone, deskripsi, kata kunci, dan kebijakan privasi.
- Review Apple lebih ketat dan lama (1–7 hari): pembayaran digital wajib lewat In-App Purchase Apple bila menjual barang digital — tetapi untuk pemesanan makanan (barang fisik) pembayaran pihak ketiga diperbolehkan; siapkan akun demo/tester agar reviewer bisa mencoba alur pesan.

**Risiko distribusi di luar toko resmi:**
- Jika disebar lewat file APK langsung / sideloading: pengguna harus mengaktifkan "instal dari sumber tak dikenal", tidak ada pembaruan otomatis, dan risiko besar aplikasi palsu/ber-malware yang mengatasnamakan UMKM — kepercayaan pelanggan runtuh dan tidak ada perlindungan toko. Selain itu, pengguna iOS praktis tidak bisa memasang aplikasi di luar App Store sama sekali.

## 4) Fitur yang Mungkin Dikorbankan / Disesuaikan

- **Fitur yang disesuaikan: pengalaman peta dan foto yang "sekelas native".** Pada cross-platform, peta dan galeri foto besar tidak akan semulus 100% native (misalnya animasi peta 60 fps penuh atau pratinjau foto resolusi tinggi dengan gesture rumit). Mitigasi: gunakan plugin peta resmi (google_maps_flutter), kompres dan cache foto dengan lazy-loading + thumbnail, dan uji pada perangkat Android kelas bawah agar tetap lancar.
- **Bukan yang dikorbankan:** notifikasi, pembayaran, dan peta tetap ada — ketiganya didukung plugin matang, hanya perlu pengujian ekstra di kedua platform sebelum rilis.
