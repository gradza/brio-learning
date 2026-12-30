# 581 — Caching dengan Redis: Pola Cache-Aside yang Aman
Track: Backend & API | 26 Des 2026

## Konsep (kata sendiri)
Cache adalah salinan data di memori cepat agar permintaan berulang tidak menghantam database. Cache-aside: periksa Redis dulu; hit -> kembalikan; miss -> ambil database, simpan ke cache, kembalikan. Setiap kunci butuh TTL agar data basi tidak hidup selamanya, dan saat data berubah kunci terkait dihapus (invalidasi). Nama kunci jelas seperti produk:42.

## Latihan & uji
main.py: FakeRedis dengan TTL+jam manual dan Database berhitung query. Terbukti: permintaan pertama miss (query=1), kedua hit (query tetap 1), setelah ubah+invalidasi data baru terbaca, setelah TTL lewat miss lagi, produk tak ada tidak di-cache. Assert lulus.

## Kuis
Q: Dalam cache-aside, apa yang terjadi saat cache miss?
A: Data diambil dari database lalu disimpan ke cache. Alasan: itulah yang membuat permintaan berikutnya menjadi hit.

## Refleksi
Penghitung query adalah bukti paling jujur bahwa cache bekerja — bukan sekadar merasa lebih cepat.

## Catatan jujur
SIMULASI: Redis/Express sungguhan tidak dijalankan; FakeRedis Python stdlib memodelkan get/setex/delete/TTL. Lokal, tanpa commit GitHub.
