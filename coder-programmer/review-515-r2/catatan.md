# Review 515 r2 — PWA offline (reviewId 387)

## Berkas nyata di folder ini

- `index.html` — halaman Daftar Belanja, `<link rel="manifest">`, mendaftarkan service worker.
- `manifest.webmanifest` — `name`/`short_name` "Daftar Belanja"/"Belanja", `display: standalone`, ikon 192×192 dan 512×512.
- `sw.js` — cache aktif `belanja-v2` (menggantikan `belanja-v1`): `install` precache app shell, `activate` menghapus semua cache selain `belanja-v2` lalu `clients.claim()`, `fetch` network-first dengan fallback cache lalu `offline.html` untuk navigasi. `skipWaiting()` sengaja **tidak** otomatis; hanya lewat pesan `SKIP_WAITING` eksplisit dari halaman (tombol "Perbarui") agar pengguna tidak berganti versi di tengah sesi.
- `offline.html` — halaman fallback offline.
- `main.py` — validator + simulasi, semua di-assert, hasil PASS.

## Yang diverifikasi main.py

1. Manifest JSON valid: `display=standalone`, ikon memuat 192×192 dan 512×512.
2. `sw.js` memuat `belanja-v2`, `caches.delete`, fallback `offline.html`, handler `activate`/`fetch`; cache aktif bukan v1.
3. `index.html` me-link manifest dan mendaftarkan SW; `offline.html` ada.
4. Simulasi Cache Storage: mulai `{belanja-v1}` → install v2 → dua cache hidup berdampingan → activate → **hanya `belanja-v2` tersisa**.
5. Simulasi fetch: online network-first, offline mengambil cache, navigasi tak dikenal saat offline → fallback `offline.html`.

**Catatan jujur:** poin 4–5 adalah simulasi logika di Python (dict meniru Cache Storage), **bukan** uji DevTools/browser sungguhan — perilaku nyata (waiting/activate, kontrol tab) tidak dibuktikan oleh latihan ini.

## Kuis

Soal: service worker baru berstatus *waiting* dan pengguna masih melihat versi lama — mengapa, dan apa yang harus dilakukan?

**Jawaban benar: opsi indeks 1** — SW lama masih mengontrol tab yang terbuka, jadi SW baru menunggu sampai semua tab yang dikontrol versi lama ditutup sebelum `activate`; solusinya tutup/buka ulang tab, atau panggil `skipWaiting()` secara hati-hati (mis. atas persetujuan pengguna lewat tombol perbarui) karena memaksa aktivasi di tengah sesi bisa mencampur aset lama dan baru.
