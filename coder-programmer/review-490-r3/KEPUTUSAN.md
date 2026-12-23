# Checkout Android vs iOS — 5 keputusan (490 r3)

| Platform | Pola dipilih | Alasan | Dampak aksesibilitas |
|---|---|---|---|
| Android | Panah kembali + system back | Konvensi Material | Fokus pertama judul, lalu kembali |
| iOS | Chevron + label "Keranjang" + swipe-back | Konvensi HIG | Label kembali terbaca VoiceOver |
| Android | Metode bayar: radio list + bottom sheet promo | Pola Material | Target 56dp, status terpilih teks+ikon |
| iOS | Metode bayar: list centang, promo field inline | Pola HIG | Target 52pt, centang + teks "Terpilih" |
| Keduanya | Tombol Bayar sticky bawah, safe-area dihormati | Jangkauan satu tangan | Selalu terlihat saat font 200% + gulir |

Konten identik: ringkasan, metode pembayaran, promo, tombol bayar.
Urutan fokus: judul, ringkasan, metode, promo, bayar, error bila ada.
