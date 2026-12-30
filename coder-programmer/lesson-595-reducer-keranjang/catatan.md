# Lesson 595 — State Management React: Context dan Reducer

Track: Web Frontend. Latihan: reducer keranjang aksi tambah, kurangi,
kosongkan, plus tiga pemeriksaan console.assert.

## Substitusi jujur

Latihan aslinya React (`useReducer` + Context). Di sini reducer yang sama
— fungsi murni `(state, action) -> state baru` — ditulis dalam Python
(`main.py`, stdlib-only) agar terverifikasi tanpa toolchain JS; di React
fungsi ini persis yang diserahkan ke `useReducer`, dan state hasilnya
disebar ke banyak komponen lewat Context. `console.assert` diganti
`assert` Python yang benar-benar menghentikan program bila gagal.

## Yang dikerjakan

State `{"items": {id: {nama, harga, qty}}}`. Aksi `tambah` menaikkan qty
(atau membuat item), `kurangi` menurunkan qty dan menghapus item saat
mencapai 0 (id tak dikenal = no-op), `kosongkan` mengosongkan keranjang.
Reducer menyalin state (`deepcopy`) sehingga state lama tidak termutasi —
syarat penting agar React mendeteksi perubahan.

Assert nyata (3+ per aksi): qty setelah tambah 1 lalu 2; total
2×15000+10000; kurangi 2→1 lalu item hilang di 0; kurangi id asing tidak
mengubah state; kosongkan menghasilkan keranjang kosong total 0; dan
state-state lama tetap utuh setelah tiap aksi. `python3 main.py` → PASS.

## Kuis

"Kapan Context plus useReducer paling tepat digunakan?" Pilihan:
0 setiap variabel lokal satu komponen, 1 state bersama berdomain jelas
yang dipakai banyak komponen, 2 menggantikan semua pemanggilan API,
3 menyimpan kata sandi.

**Jawaban: indeks 1 — state bersama berdomain jelas yang dipakai banyak
komponen** (mis. keranjang belanja, sesi pengguna, tema). Variabel lokal
cukup `useState`; Context+reducer membayar kompleksitasnya hanya saat
banyak komponen membaca/mengubah state yang sama dengan aturan transisi
yang jelas.
