# Catatan 513 — Kompilator / Interpreter / Runtime

## Instruksi yang tercatat dari `dis` (perulangan kecil di `main.py`)

- `LOAD_CONST` / `STORE_NAME` — muat konstanta `0`, simpan ke nama `total`
  (di dalam fungsi bentuknya `STORE_FAST`; di level modul `STORE_NAME`).
- `PUSH_NULL` + `LOAD_NAME` + `LOAD_CONST` + `CALL` — panggil `range(5)`.
- `GET_ITER` — ambil iterator dari hasil `range`.
- `FOR_ITER` — ambil item berikutnya; bila habis, lompat keluar loop.
- `LOAD_NAME` + `BINARY_OP` — hitung `i * i`, lalu `BINARY_OP (+=)` ke `total`.
- `JUMP_BACKWARD` — lompat balik ke `FOR_ITER` (inilah wujud "perulangan" di level mesin virtual).
- `END_FOR` + `RETURN_CONST` — selesai. Total 19 instruksi untuk 3 baris source.

(Opcode persis bisa beda antar versi Python; yang dicatat di sini dari Python 3.12.)

## Bytecode vs source (2 kalimat)

Source adalah teks untuk manusia — berisi nama variabel, spasi, dan komentar —
sedangkan bytecode adalah urutan instruksi ringkas untuk mesin virtual, di mana
nama variabel sudah diganti indeks ke tabel nama dan struktur `for` sudah diurai
menjadi `GET_ITER`/`FOR_ITER`/`JUMP_BACKWARD`. Kompilator menerjemahkan source
menjadi bytecode sekali di depan, lalu interpreter/runtime mengeksekusi bytecode
itu instruksi demi instruksi (dan di situlah error runtime seperti bagi-nol muncul,
bukan saat kompilasi).
