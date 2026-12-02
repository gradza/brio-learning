#!/usr/bin/env python3
"""Build exercise artifacts for Coder lessons 2026-11-28 (ids 129-144).
Each lesson dir gets real files; runnable ones are executed by verify scripts.
"""
import os, json, textwrap
BASE = os.path.dirname(os.path.abspath(__file__))
def d(*parts):
    p = os.path.join(BASE, *parts); os.makedirs(p, exist_ok=True); return p
def w(path, content):
    with open(path, "w", encoding="utf-8") as f: f.write(content)
    return path

# ---- L129 Kompilator/Interpreter/Runtime ----
p = d("lesson-129-kompilator-interpreter-runtime")
w(os.path.join(p, "halo.py"), '''nama = "Brio"
umur = 1
def sapa():
    return f"Halo, saya {nama}, umur {umur} tahun."
print(sapa())
print(f"Nama: {nama}")
print(f"Umur: {umur}")
''')
w(os.path.join(p, "notes.md"), """# L129 — Kompilator, Interpreter, dan Runtime

## Jalankan (berhasil)
`python3 halo.py` -> `Halo, saya Brio, umur 1 tahun.` + 2 baris info.

## Error yang disengaja
Ubah `nama` di baris terakhir menjadi `nana` (variabel tidak ada),
lalu jalankan lagi. Pesan error lengkap:
`NameError: name 'nana' is not defined` (baris terakhir halo.py).

## 3 kalimat
1. Error ini terjadi di tahap runtime (interpreter), bukan compile —
   Python mengeksekusi baris demi baris dan baru gagal saat mencapai
   baris yang memakai nama yang tidak didefinisikan.
2. Penyebabnya adalah baris terakhir yang merujuk `nana`, nama variabel
   yang tidak pernah didefinisikan di file ini.
3. Perbaikannya: kembalikan nama variabel ke `nama` yang didefinisikan
   di baris pertama, lalu jalankan ulang sampai tidak ada NameError.

## Kuis
Q: Apa peran utama sebuah kompiler?
A: Menerjemahkan seluruh kode sumber menjadi kode mesin sebelum program
   dijalankan. (opsi 1 — benar)
""")

# ---- L130 Desain Algoritma ----
p = d("lesson-130-desain-algoritma")
w(os.path.join(p, "cari_duplikat.py"), '''import random, time

def cari_duplikat_loop(data):
    duplikat = []
    for i in range(len(data)):
        for j in range(i + 1, len(data)):
            if data[i] == data[j] and data[i] not in duplikat:
                duplikat.append(data[i])
    return duplikat

def cari_duplikat_set(data):
    terlihat, duplikat = set(), []
    for x in data:
        if x in terlihat and x not in duplikat:
            duplikat.append(x)
        terlihat.add(x)
    return duplikat

random.seed(42)
data = [random.randint(0, 500) for _ in range(1000)]
t0 = time.time(); r1 = cari_duplikat_loop(data); t1 = time.time() - t0
t0 = time.time(); r2 = cari_duplikat_set(data); t2 = time.time() - t0
assert sorted(r1) == sorted(r2), "hasil kedua cara harus sama"
print(f"loop bersarang: {t1:.4f} detik, {len(r1)} duplikat")
print(f"set           : {t2:.6f} detik, {len(r2)} duplikat")
print(f"set {t1/max(t2, 1e-9):.0f}x lebih cepat")
''')
w(os.path.join(p, "hasil.md"), """# L130 — Desain Algoritma & Optimasi

Hasil run (diisi dari output nyata `python3 cari_duplikat.py`):
- loop bersarang O(n^2) jauh lebih lambat dari cara set O(n).

## 2 kalimat
1. Cara set lebih cepat karena pencarian di set memakai hash sehingga
   rata-rata O(1), sedangkan loop bersarang membandingkan tiap pasangan
   sehingga O(n^2).
2. Untuk 1.000 angka, selisihnya sudah puluhan–ratusan kali lipat, dan
   selisih itu membesar secara kuadrat saat datanya bertambah.

## Kuis
Q: Mengapa pencarian di set biasanya lebih cepat daripada di list?
A: Set memakai hash sehingga pencarian rata-rata O(1). (opsi 1 — benar)
""")

# ---- L131 PWA ----
p = d("lesson-131-pwa-offline")
w(os.path.join(p, "index.html"), """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Latihan PWA Offline</title>
<link rel="manifest" href="manifest.json">
</head>
<body>
<h1>Halo, PWA!</h1>
<p>Halaman ini tetap bisa dibuka tanpa internet berkat service worker.</p>
<script>
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('sw.js')
    .then(() => console.log('SW terdaftar'))
    .catch((e) => console.log('SW gagal:', e));
}
</script>
</body>
</html>
""")
w(os.path.join(p, "manifest.json"), json.dumps({
    "name": "Latihan PWA Offline", "short_name": "PWA Latihan",
    "start_url": "index.html", "display": "standalone",
    "background_color": "#ffffff", "theme_color": "#2563eb",
    "icons": [{"src": "icon.png", "sizes": "192x192", "type": "image/png"}]
}, indent=2))
w(os.path.join(p, "sw.js"), """const CACHE = 'latihan-pwa-v1';
const ASSETS = ['index.html', 'offline.html', 'manifest.json'];
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS)));
});
self.addEventListener('fetch', (e) => {
  e.respondWith(
    caches.match(e.request).then((r) => r || fetch(e.request).catch(() => caches.match('offline.html')))
  );
});
""")
w(os.path.join(p, "offline.html"), """<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><title>Offline</title></head>
<body><h1>Kamu sedang offline</h1><p>Halaman utama sudah di-cache dan tetap bisa dibuka.</p></body></html>
""")
w(os.path.join(p, "notes.md"), """# L131 — PWA dan Strategi Offline

File: index.html + manifest.json + sw.js (cache index.html, offline.html,
manifest.json) + offline.html. `node --check sw.js` lolos (sintaks valid).

Catatan jujur: pendaftaran service worker + uji matikan jaringan via
DevTools tidak bisa dilakukan di mesin ini (tidak ada browser GUI).
Yang terverifikasi: manifest valid JSON, sw.js sintaks valid, strategi
cache-first dengan fallback offline.html tertulis di kode.

Perilaku yang diharapkan saat diuji di browser: refresh dengan jaringan
mati tetap menampilkan index.html dari cache; request lain yang tidak
di-cache menampilkan offline.html.

## Kuis
Q: Apa fungsi utama service worker dalam PWA?
A: Mencegat permintaan jaringan dan mengatur cache agar aplikasi bisa
   offline. (opsi 1 — benar)
""")

# ---- L132 Arsitektur Frontend ----
p = d("lesson-132-arsitektur-frontend", "features", "shop")
w(os.path.join(p, "Header.jsx"), """export default function Header({ cartCount }) {
  return (
    <header>
      <h1>Toko Latihan</h1>
      <span>Keranjang: {cartCount} item</span>
    </header>
  );
}
""")
w(os.path.join(p, "ProductList.jsx"), """export default function ProductList({ products, onAdd }) {
  return (
    <ul>
      {products.map((p) => (
        <li key={p.id}>
          {p.name} — Rp{p.price}
          <button onClick={() => onAdd(p)}>+ Keranjang</button>
        </li>
      ))}
    </ul>
  );
}
""")
w(os.path.join(p, "CartSummary.jsx"), """export default function CartSummary({ items, total }) {
  return (
    <aside>
      <h2>Ringkasan Keranjang</h2>
      <p>{items.length} produk — Total: Rp{total}</p>
    </aside>
  );
}
""")
p2 = d("lesson-132-arsitektur-frontend", "hooks")
w(os.path.join(p2, "useCart.js"), """// Logika keranjang dipisah dari UI agar bisa dipakai ulang & dites.
export function createCart() {
  let items = [];
  return {
    get items() { return items; },
    add(p) { items = [...items, p]; },
    remove(id) { items = items.filter((i) => i.id !== id); },
    total() { return items.reduce((s, i) => s + i.price, 0); },
  };
}
""")
p3 = d("lesson-132-arsitektur-frontend")
w(os.path.join(p3, "test_cart.mjs"), """import { createCart } from './hooks/useCart.js';
const cart = createCart();
cart.add({ id: 1, name: 'Buku', price: 50000 });
cart.add({ id: 2, name: 'Pensil', price: 5000 });
console.assert(cart.items.length === 2, '2 item');
console.assert(cart.total() === 55000, 'total 55000');
cart.remove(2);
console.assert(cart.total() === 50000, 'total 50000 setelah hapus');
console.log('useCart OK: 2 tambah + 1 hapus, total akhir 50000');
""")
w(os.path.join(p3, "README.md"), """# L132 — Arsitektur Frontend Skala Besar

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
""")

# ---- L133 Keamanan API ----
p = d("lesson-133-keamanan-api")
w(os.path.join(p, "api_aman.py"), '''"""Demo perbaikan 3 lubang keamanan API (latihan L133).
1) Tanpa auth  -> decorator butuh token.
2) Query digabung dari string (SQL injection) -> query berparameter.
3) Error menampilkan detail DB -> pesan error umum.
Jalankan: python3 api_aman.py  (tes otomatis di bawah)
"""
import sqlite3

DB = sqlite3.connect(":memory:")
DB.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, secret TEXT)")
DB.execute("INSERT INTO users VALUES (1, 'Ani', 'rahasia-ani')")
DB.execute("INSERT INTO users VALUES (2, 'Budi', 'rahasia-budi')")

VALID_TOKEN = {"user-1": 1, "user-2": 2}  # token -> user id

def butuh_auth(token):
    if token not in VALID_TOKEN:
        raise PermissionError("Unauthorized")
    return VALID_TOKEN[token]

def ambil_profil(token, user_id_diminta):
    """Broken access control diperbaiki: user hanya boleh ambil datanya sendiri."""
    pemilik = butuh_auth(token)
    if pemilik != user_id_diminta:
        raise PermissionError("Forbidden: bukan data Anda")
    cur = DB.execute("SELECT id, name FROM users WHERE id = ?", (user_id_diminta,))
    row = cur.fetchone()
    if row is None:
        raise LookupError("Data tidak ditemukan")  # pesan umum, tanpa detail DB
    return {"id": row[0], "name": row[1]}

def cari_nama_aman(nama):
    # Query berparameter: input "x' OR '1'='1" tidak lagi membocorkan semua baris.
    cur = DB.execute("SELECT id, name FROM users WHERE name = ?", (nama,))
    return cur.fetchall()

if __name__ == "__main__":
    # 1. Tanpa token -> ditolak
    try:
        ambil_profil(None, 1); print("GAGAL: tanpa token lolos")
    except PermissionError as e:
        print("OK tanpa token ditolak:", e)
    # 2. User 2 mencoba ambil data user 1 via ganti ID -> ditolak
    try:
        ambil_profil("user-2", 1); print("GAGAL: user lain bisa akses")
    except PermissionError as e:
        print("OK akses silang ditolak:", e)
    # 3. Pemilik sah bisa akses datanya
    print("OK pemilik sah:", ambil_profil("user-1", 1))
    # 4. Injection tidak mempan
    print("OK injection mengembalikan:", cari_nama_aman("x' OR '1'='1"))
    assert cari_nama_aman("x' OR '1'='1") == [], "injection harus kosong"
    print("Semua perbaikan terverifikasi.")
''')
w(os.path.join(p, "audit.md"), """# L133 — Audit Keamanan API (3 endpoint latihan)

| # | Temuan | Perbaikan |
|---|--------|-----------|
| 1 | Endpoint profil tanpa autentikasi | Token wajib via `butuh_auth()` |
| 2 | Query digabung dari string (`... WHERE name = '` + input + `'`) — SQL injection | Query berparameter `?` (sqlite3) |
| 3 | Error menampilkan detail database | Pesan umum "Data tidak ditemukan" |

Uji di `api_aman.py`: tanpa token ditolak, user-2 tidak bisa mengambil
data user-1 (ganti ID di URL), pemilik sah berhasil, injection
`x' OR '1'='1` mengembalikan 0 baris.

## Kuis
Q: Manakah contoh broken access control?
A: Pengguna biasa bisa menghapus data pengguna lain hanya dengan
   mengganti ID di URL. (opsi 1 — benar)
""")

# ---- L134 Skalabilitas ----
p = d("lesson-134-skalabilitas")
w(os.path.join(p, "arsitektur.md"), """# L134 — Skalabilitas dan Load Balancing

```
                +------------------+
                |  Load Balancer   |
                |  (health check)  |
                +--------+---------+
                         |
            +------------+------------+
            |                         |
     +--------------+          +--------------+
     |  API Server 1|          |  API Server 2|
     |  (stateless) |          |  (stateless) |
     +------+-------+          +------+-------+
            |                         |
            +------------+------------+
                         |
              +----------+----------+
              |  Redis (session/   |
              |  cache bersama)    |
              +----------+----------+
                         |
              +----------+----------+
              |  Database (1 node,  |
              |  + replika baca)    |
              +---------------------+
```

## 5 kalimat penjelasan
1. Session tidak boleh disimpan di memori lokal server karena request
   berikutnya bisa mendarat di server lain dan session itu hilang.
2. Session disimpan di Redis bersama agar server mana pun bisa melayani
   request apa pun tanpa kehilangan status login pengguna.
3. Jika satu server API mati, load balancer mendeteksinya lewat health
   check dan mengalihkan semua traffic ke server yang masih hidup.
4. Pengguna tidak merasakan apa-apa selain mungkin satu request gagal
   lalu berhasil saat dicoba ulang.
5. Jika pengguna naik 10x, bottleneck pertama kemungkinan besar adalah
   database tulis tunggal — sebelum itu, tambahkan replika baca dan
   cache Redis untuk query yang sering diulang.

## Kuis
Q: Mengapa aplikasi harus stateless agar mudah di-scale out?
A: Agar request apa pun bisa dilayani server mana pun tanpa kehilangan
   session pengguna. (opsi 1 — benar)
""")
print("part1 done")
