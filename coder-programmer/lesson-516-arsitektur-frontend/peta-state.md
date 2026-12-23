# Catatan 516 — Arsitektur frontend per fitur

Struktur nyata di disk: `src/features/{catalog,cart,auth}/` masing-masing
dengan `index.js` sebagai satu-satunya public API, `src/shared/ui/` untuk
komponen bersama, `src/app/main.js` sebagai komposisi. Validator `main.py`
menolak deep import antar-fitur (mis. `../features/cart/state/cartStore.js`)
dan membuktikan penolakan itu pada sumber sintetis.

## Peta state

| Data | Jenis state | Alasan |
|---|---|---|
| Daftar produk, harga, stok | **Server** | Milik backend, bisa berubah oleh orang lain; frontend hanya menyalin via `fetchProducts()` dan harus siap basi/refetch. |
| Sesi login | **Server** | Cookie `httpOnly` dipegang server; token tidak disimpan di JS agar tidak bisa dicuri XSS. |
| Kata kunci filter `?q=`, halaman `?page=` | **URL** | Bisa di-bookmark/dibagikan, tombol Back bekerja, refresh tidak menghilangkan konteks. |
| Isi keranjang sebelum checkout | **Lokal** (localStorage) | Belum jadi pesanan; harus tahan refresh tapi tidak perlu sinkron antar-perangkat. Begitu checkout, ia berubah jadi state server. |
| Draft form login, tema tampilan | **Lokal** (komponen/browser) | Hanya urusan tampilan perangkat ini; mengirimnya ke server tidak memberi nilai apa pun. |

Aturan memilih: bila orang lain/perangkat lain harus melihat nilai yang sama →
server; bila tautannya harus bisa dibagikan → URL; selain itu lokal.
