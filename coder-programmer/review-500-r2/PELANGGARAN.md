# Pelanggaran arsitektur (before) → refactor (after)

## Daftar pelanggaran di `before/`
1. `before/src/features/dashboard/internal/widget.js` mengimpor
   `../../auth/internal/session.js` — menembus internal feature lain,
   melewati public API `features/auth/index.js`.
2. `before/src/main.js` mengimpor `features/dashboard/internal/widget.js`
   dan `features/dashboard/internal/HeavyChart.js` — melewati public API
   dashboard, dan komponen berat ikut chunk awal (impor statis).

## Refactor di `after/`
- Kebutuhan bersama (`getSession`) naik ke `after/src/shared/session.js`;
  tidak ada feature yang menembus internal feature lain.
- Semua impor lintas feature lewat public API `features/<nama>/index.js`.
- `HeavyChart` dimuat dengan dynamic `import()` + fallback loading/error
  di `after/src/main.js`, sehingga keluar dari chunk awal.

## Bukti chunk (model ukuran eksplisit, jujur)
Tanpa bundler di latihan ini, ukuran chunk dimodelkan sebagai jumlah byte
berkas yang terjangkau dari entry lewat impor statis (chunk awal) vs
dynamic import (chunk lazy). Ini model, bukan output bundler asli;
`main.py` menghitungnya dari berkas nyata dan mencetak tabelnya.
