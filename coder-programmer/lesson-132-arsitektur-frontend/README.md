# L132 — Arsitektur Frontend Skala Besar

Halaman toko dipecah dari satu file panjang menjadi:

| File | Tanggung jawab |
|---|---|
| `features/shop/Header.jsx` | Judul toko + jumlah item keranjang |
| `features/shop/ProductList.jsx` | Daftar produk + tombol tambah |
| `features/shop/CartSummary.jsx` | Ringkasan isi keranjang + total |
| `hooks/useCart.js` | State keranjang (add/remove/total), tanpa UI |

Logika `useCart` diverifikasi dengan `node test_cart.mjs` (2 tambah,
1 hapus, total akhir 50000). Komponen JSX belum di-render di browser
di mesin ini — yang terverifikasi adalah pemisahan file + logika hook.

## Kuis
Q: Mengapa pola feature-based membantu tim besar?
A: Setiap fitur punya batas jelas sehingga perubahan di satu fitur tidak
   mudah merusak fitur lain. (opsi 1 — benar)
