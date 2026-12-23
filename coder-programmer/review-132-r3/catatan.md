# Review 132 ronde 3 — Shared vs feature
| keputusan | penempatan | alasan |
|---|---|---|
| ProductCard | shared/components | presentasional, dipakai 2 fitur, hanya props |
| formatCurrency | shared/lib | helper murni lintas fitur |
| tambah cart / hapus wishlist | feature masing-masing | logika domain tak bocor ke shared |
index pintu publik tiap fitur; tak ada impor internal fitur lain.
Kuis: filter pencarian lokal fitur shop; state keranjang di context/store bersama Header+Checkout.
