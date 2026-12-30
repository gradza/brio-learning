# Review 516 r3 — Putus circular auth/keranjang/checkout (reviewId 398)

## Struktur stub nyata (`src/`)

```
src/
  app.py                        # orkestrasi antar-fitur, satu-satunya
  entities/
    session/__init__.py         # kontrak publik Session
    cart/__init__.py            # kontrak publik Cart (items, subtotal, total+diskon)
  features/
    auth/__init__.py            # impor entities.session saja
    keranjang/__init__.py       # impor entities.cart saja
    checkout/__init__.py        # impor entities.cart + entities.session saja
```

Fitur hanya mengimpor **kontrak publik** entity (`entities.cart`, `entities.session`
lewat `__init__.py`-nya); tidak ada fitur yang mengimpor fitur lain, apalagi internalnya.

## Peta dependensi: awal vs akhir

Awal (circular):

```
checkout  -> keranjang   (butuh isi + total keranjang)
keranjang -> checkout   (butuh status/promo checkout untuk menampilkan harga akhir)
checkout  -> auth       (butuh status login)
auth      -> keranjang  (sesudah login, gabung keranjang tamu)
        => siklus checkout <-> keranjang, dan auth ikut terseret
```

Akhir (asiklik, diverifikasi `main.py` dari AST impor nyata):

```
app                -> features.auth, features.checkout, features.keranjang, entities.cart
features.auth      -> entities.session
features.keranjang -> entities.cart
features.checkout  -> entities.cart, entities.session
entities.*         -> (tidak bergantung ke siapa pun)
```

Konsep bersama (isi keranjang, hitung total/diskon, status login) diekstrak ke
entity; fitur tidak lagi saling membutuhkan, dan yang merangkai alur (login → isi
keranjang → checkout) adalah lapisan `app`.

## Pemilik state

- **Isi keranjang: server (API)** — sumber kebenaran di backend agar konsisten antar
  perangkat/tab dan tidak bisa dimanipulasi harga dari klien; klien hanya cache tampilan.
- **Langkah checkout aktif: URL** (`?step=alamat|pengiriman|bayar`) — bisa di-refresh,
  di-bookmark, dan tombol back bekerja wajar.
- **Modal (mis. konfirmasi hapus item / login): state lokal komponen** — sesaat, tidak
  perlu dibagikan, tidak pantas masuk URL atau store global.

## Simulasi perubahan: ubah aturan diskon + tambah menu

Skenario: diskon berubah (mis. persen → nominal bertingkat) dan menu navigasi baru
ditambah. File yang berubah pada struktur akhir:

- Diskon: `src/entities/cart/__init__.py` (rumus `Cart.total`) saja; `checkout` dan
  `keranjang` tidak berubah karena keduanya membaca kontrak yang sama — pada struktur
  awal rumus yang sama tersebar/dipanggil silang di `keranjang` dan `checkout`,
  sehingga dua fitur harus diubah bersamaan dan rawan tidak konsisten.
- Menu baru: `src/app.py` (komposisi navigasi/orkestrasi) saja; tidak ada fitur yang
  perlu tahu menu fitur lain — pada struktur awal menu yang menautkan
  auth/keranjang/checkout ikut mengimpor ketiganya dan memperdalam siklus.

Jadi perubahan terlokalisasi: satu file per perubahan, bukan menyeret tiga fitur.

## Aturan import untuk linter

- `features/*` dilarang mengimpor `features/*` lain (publik maupun internal) —
  hanya boleh `entities/*` (kontrak publik) dan `shared/*` bila ada.
- `entities/*` dilarang mengimpor `features/*` dan `app` (arah dependensi satu arah:
  app → features → entities).
- Hanya `app` yang boleh mengimpor banyak fitur sekaligus (orkestrasi).
- Impor internal modul lain (path di bawah `__init__.py` kontrak publiknya) dilarang;
  yang boleh hanya permukaan publik paketnya.
- Pelanggaran = error CI (mis. aturan `import/no-restricted-paths` /
  `boundaries/element-types` di ESLint, atau cek graf seperti di `main.py` ini).

`main.py` membuktikan versi Python-nya: parse AST semua file `src/`, assert nol impor
antar-fitur, entity tidak bergantung ke atas, graf dependensi asiklik (DFS), dan alur
`app.alur_belanja()` menghasilkan ringkasan + total diskon yang benar.

## Kuis

Soal: checkout, keranjang, dan auth saling mengimpor (circular) — cara memutusnya?

**Jawaban benar: opsi indeks 1** — ekstrak konsep bersama (isi keranjang, total,
status login) ke lapisan shared/entity dengan kontrak publik yang stabil, buat tiap
fitur hanya bergantung ke kontrak itu (bukan ke fitur lain), dan pindahkan orkestrasi
antar-fitur ke lapisan app. Bukan menggabungkan ketiganya jadi satu modul raksasa,
dan bukan memutar arah impor salah satu sisi saja — siklusnya hanya berpindah.
