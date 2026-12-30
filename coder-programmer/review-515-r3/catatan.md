# Review 515 r3 — Update PWA app-v1 → app-v2 (reviewId 395)

Basis: `review-515-r2` (cache `belanja-v2`, `skipWaiting` hanya lewat pesan halaman).
Versi r3 di folder ini mengganti nama cache menjadi `app-v1` → `app-v2` dan membuat
update mengambil alih segera.

## Berkas nyata

- `index.html` — teks **Versi 2**, link manifest, mendaftarkan service worker.
- `manifest.webmanifest` — dari r2: `display: standalone`, ikon 192×192 + 512×512.
- `sw.js` — cache `app-v2`; `install`: precache app shell (`/`, `/index.html`,
  `/offline.html`, `/manifest.webmanifest`) via `cache.addAll` lalu
  `self.skipWaiting()`; `activate`: hapus semua cache `!= app-v2` lalu
  `self.clients.claim()`; `fetch` network-first, fallback cache, navigasi offline
  yang tak dikenal → `offline.html`.
- `offline.html` — halaman fallback offline (dari r2).
- `main.py` — validator + simulasi, assert PASS.

## Yang diverifikasi main.py

1. `index.html` memuat Versi 2 (bukan Versi 1), manifest ter-link, SW didaftarkan.
2. Manifest valid; `sw.js` memuat precache, `skipWaiting` di handler `install`,
   cleanup `caches.delete` untuk cache `!= CACHE_NAME` dan `clients.claim` di
   handler `activate` (posisi handler ikut di-assert, bukan sekadar kata ada).
3. Simulasi cache: mulai `{app-v1}` (offline tampil Versi 1) → install `app-v2` →
   dua cache hidup berdampingan → activate → **hanya `app-v2` tersisa**.
4. Sesudah update, offline `/` dan `/index.html` menampilkan **Versi 2**.
5. Route baru yang belum pernah dibuka saat offline → fallback `offline.html`.

**Catatan jujur:** poin 3–5 adalah simulasi logika di Python (dict meniru Cache
Storage), **bukan** uji DevTools/browser sungguhan — perilaku nyata waiting/activate,
kontrol tab, dan `skipWaiting`/`clients.claim` di browser tidak dibuktikan latihan ini.

## Bila cleanup / skipWaiting dihilangkan

Tanpa cleanup di `activate`, cache `app-v1` tetap hidup dan `caches.match` bisa
mengembalikan aset Versi 1 yang basi, jadi pengguna offline bisa terus melihat versi
lama dan storage membengkak tiap rilis. Tanpa `skipWaiting` saat `install`, SW baru
berstatus *waiting* selama tab lama yang dikontrol SW lama masih terbuka, sehingga
update Versi 2 tidak terasa sampai semua tab ditutup. Tanpa `clients.claim`, tab yang
sudah terbuka tidak langsung dikontrol SW baru walau sudah aktif, jadi halaman yang
sedang dibuka tetap dilayani logika lama sampai reload. Ketiganya bersama membuat
update benar-benar sampai ke pengguna: aktif segera, mengontrol tab, dan tidak
meninggalkan cache basi.

## Kuis

Soal: `cache.addAll([...])` saat install memuat `logo.png` yang ternyata 404 — apa
yang terjadi?

**Jawaban benar: opsi indeks 2** — seluruh `addAll` gagal: promise-nya ditolak karena
satu URL gagal diambil, sehingga promise `install` (`event.waitUntil`) ikut ditolak
dan service worker baru tidak jadi aktif (SW lama tetap mengontrol halaman). Bukan
hanya logo yang dilewati sementara sisanya tetap ter-precache — `addAll` bersifat
atomik, satu kegagalan membatalkan semuanya.
