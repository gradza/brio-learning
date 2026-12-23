# Catatan issue terpisah (tidak diubah saat refactoring)
- t negatif mengembalikan 0 diam-diam: mungkin seharusnya error validasi.
- Tepat di atas 500000 total bayar TURUN (499500 -> 471750,94) karena tarif
  diskon melompat 10%->15% untuk seluruh total; mungkin diskon seharusnya
  hanya untuk selisih di atas ambang. Perlu keputusan produk sebelum diubah.
