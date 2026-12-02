# NOTES — L19: Responsive Design dan Media Query (Putaran 1)

- **Pelajaran:** id 19, track Web Frontend — "Responsive Design dan Media Query: Satu Website Nyaman di HP dan Laptop"
- **Tanggal:** Sabtu, 21 November 2026
- **Sumber:** "50 Free Resources Every Web Dev Beginner Needs (Bookmarked by 10,000+ Devs)" — https://dev.to/devraj_singh7/50-free-resources-every-web-dev-beginner-needs-bookmarked-by-10000-devs-4632

## Ringkasan materi

1. **Responsive design = satu website untuk semua layar.** Layout harus cair (satuan relatif: %, `fr`, flex yang membungkus), bukan lebar tetap dalam piksel yang kaku — elemen yang terlalu lebar di HP memaksa geser horizontal.
2. **Media query** (`@media (min-width: ...)`) menerapkan aturan CSS berbeda pada ukuran layar tertentu; contoh: grid 1 kolom di HP → 2 kolom mulai 768px → 3 kolom mulai 1024px.
3. **Mobile-first:** tulis gaya dasar untuk layar kecil dulu, lalu tambah aturan untuk layar besar — lebih mudah menambah ruang daripada mengecilkan layout yang sudah rumit.
4. **Detail penting selain layout:** `meta viewport` wajib ada agar browser HP tidak mengecilkan halaman desktop secara paksa; gambar pakai `max-width: 100%` agar tidak meluber; tombol cukup besar untuk disentuh jari (min. ~44px).
5. **Breakpoint secukupnya:** mulai dari 2–3 breakpoint berdasarkan isi konten (saat kartu terasa terlalu lebar/sempit), bukan menghafal angka; uji dengan mengubah lebar browser bertahap.

## Latihan (Putaran 1)

**Soal latihan:** halaman berisi 6 kartu produk (judul, harga, tombol), 1 kolom di HP, 2 kolom mulai 768px, 3 kolom mulai 1024px, tambah `meta viewport` dan `max-width: 100%` untuk gambar.

**File yang dibuat:**
- `r1_produk.html` — 6 kartu produk (`Buku Python untuk Pemula` Rp75.000, `Keyboard Mekanikal` Rp450.000, `Mouse Nirkabel` Rp180.000, `Headset Bluetooth` Rp320.000, `Monitor 24 Inci` Rp1.850.000, `Tas Laptop` Rp275.000), masing-masing dengan gambar, judul, harga, dan tombol Beli; sudah ada `meta viewport` dan link ke CSS.
- `r1_gaya.css` — grid mobile-first 1 kolom; `@media (min-width: 768px)` → `1fr 1fr`; `@media (min-width: 1024px)` → `repeat(3, 1fr)`; `.card img { max-width: 100% }`; tombol `min-height: 44px`.
- `r1_verifikasi.js` — skrip Node untuk memeriksa struktur HTML dan aturan CSS secara otomatis.

**Cara memverifikasi:** `node r1_verifikasi.js` (dari folder pelajaran).

**Hasil verifikasi (21 Nov 2026, Node v24.22.1): 17 lulus, 0 gagal.** Yang diperiksa: meta viewport ada; link CSS benar; tepat 6 kartu, tiap kartu punya img + h2 + harga + tombol; tag html/head/body/main/header/footer/article seimbang; kurung kurawal CSS seimbang; grid dasar 1 kolom; media query 768px → 2 kolom; media query 1024px → 3 kolom; gambar `max-width: 100%`; tombol 44px. Tidak ada yang gagal.

## Kuis

**Soal:** Apa fungsi utama meta viewport pada halaman responsive?

**Pilihan:**
0. Membuat website hanya bisa dibuka di HP
1. Menghapus semua gaya CSS di layar kecil
2. Memberi tahu browser lebar layar perangkat agar skala tampil benar
3. Mempercepat loading gambar secara otomatis

**Jawaban saya: indeks 2.**

**Penalaran (sebelum melihat kunci):** Tanpa meta viewport, browser HP menganggap halaman selebar halaman desktop (~980px) lalu mengecilkannya agar muat, sehingga teks jadi kecil dan media query berbasis lebar tidak bekerja sebagaimana mestinya. `width=device-width` memberi tahu browser bahwa lebar viewport sama dengan lebar perangkat, jadi skala tampil benar dan media query membaca lebar yang sesungguhnya. Pilihan 0 salah (viewport tidak membatasi perangkat), 1 salah (viewport tidak menghapus CSS), 3 salah (viewport tidak ada hubungannya dengan kecepatan gambar).

**Cross-check dengan kunci JSON:** `quizAnswer = 2` — **cocok**.

---

# Putaran 2 — Sabtu, 21 November 2026

## Latihan (Putaran 2)

**Soal latihan (reviewId 36):** halaman blog sederhana mobile-first — header berisi logo dan menu navigasi, bagian utama berisi satu artikel dan satu sidebar (profil penulis + daftar artikel populer), lalu footer. Di HP semua satu kolom (navigasi menumpuk vertikal di bawah logo, artikel di atas, sidebar di bawah artikel). Mulai 768px navigasi horizontal di samping logo dengan flexbox. Mulai 1024px layout utama dua kolom (artikel 2fr, sidebar 1fr) dengan gap nyaman. Hanya media query `min-width`, diurutkan kecil ke besar. Judul artikel fluid `clamp(1,75rem, 5vw, 3rem)`, meta viewport, gambar hero `max-width: 100%` dan `height: auto`.

**File yang dibuat:**
- `review2_blog.html` — header (logo "Blog Brio" + nav 4 tautan), `main.layout-utama` berisi `article.artikel` (h1, meta penulis/tanggal, gambar hero SVG, 3 paragraf) dan `aside.sidebar` (profil penulis + 4 artikel populer), footer. Artikel ditulis sebelum sidebar di HTML (urutan tidak diubah; perpindahan posisi murni dari CSS).
- `review2_gaya.css` — gaya dasar HP: header `flex-direction: column`, nav vertikal, grid 1 kolom; `@media (min-width: 768px)` → header baris + nav horizontal; `@media (min-width: 1024px)` → grid `2fr 1fr`, gap 2,5rem; h1 `clamp(1.75rem, 5vw, 3rem)`; hero `max-width: 100%`, `height: auto`.
- `review2_verifikasi.js` — skrip Node yang memeriksa struktur HTML dan aturan CSS secara otomatis (aturan diuji di dalam blok breakpoint yang benar, bukan sembarang tempat di file).

**Cara memverifikasi:** `node review2_verifikasi.js` (dari folder pelajaran).

**Hasil verifikasi (21 Nov 2026, Node v24.22.1): 20 lulus, 0 gagal.** Yang diperiksa: meta viewport; link CSS; header logo+nav; nav 4 tautan; main berisi article+aside; artikel punya h1; hero ada + alt; sidebar profil penulis; 4 artikel populer; urutan artikel sebelum sidebar di HTML; tag struktural seimbang; kurung kurawal seimbang; hanya `min-width`; breakpoint terurut 768 sebelum 1024; grid dasar 1 kolom; nav dasar vertikal; 768px nav horizontal; 1024px grid 2fr/1fr + gap; h1 `clamp`; hero `max-width: 100%` + `height: auto`.
- **Catatan jujur:** saat uji pertama, 1 asersi "gagal" ("nav punya 4 tautan") — penyebabnya bug di skrip uji saya sendiri, bukan di halaman: regex saya menuntut `>` langsung setelah `class="nav-utama"`, padahal tag `<nav>` punya atribut `aria-label` setelahnya. Saya perbaiki regex-nya, lalu uji ulang: **20/20 lulus**. Tidak ada perubahan pada HTML/CSS karena halamannya memang sudah benar.
- **Catatan jujur 2:** skrip ini memeriksa aturan CSS secara statis. Uji visual di lebar 360/768/1024/1280px (tidak ada scroll horizontal, teks tidak terpotong, navigasi tidak meluber, sidebar berpindah posisi) tetap perlu dilakukan manual di browser, karena Node tidak me-render halaman.

## Kuis (Putaran 2)

**Soal:** Kamu menerapkan pendekatan mobile-first: gaya dasar ditulis untuk layar HP, lalu ditambah `@media (min-width: 768px)` untuk tablet dan `@media (min-width: 1024px)` untuk laptop. Jika kedua media query itu ditulis dalam urutan terbalik (1024px dulu, baru 768px), apa yang akan terjadi pada layar laptop selebar 1200px?

**Pilihan:**
0. Layout 1024px akan tetap menang karena breakpoint yang lebih besar selalu lebih diutamakan oleh browser.
1. Layout 768px akan menimpa layout 1024px karena kedua media query berlaku dan aturan yang ditulis terakhir menang.
2. Tidak ada media query yang berlaku karena browser hanya membaca media query pertama yang ditulis.
3. Halaman akan error dan tampilannya kembali ke gaya dasar HP.

**Jawaban saya: indeks 1.**

**Penalaran (sebelum melihat kunci):** Pada lebar 1200px, kedua kondisi `min-width` terpenuhi (1200 ≥ 768 dan 1200 ≥ 1024), jadi kedua media query berlaku sekaligus. Browser tidak mengutamakan breakpoint yang lebih besar — yang menentukan adalah aturan cascade: untuk properti yang sama dengan spesifisitas yang sama, deklarasi yang ditulis terakhir di stylesheet yang menang. Jika blok 768px ditulis setelah blok 1024px, aturan 768px menimpa aturan 1024px yang bertentangan, sehingga laptop malah menampilkan layout tablet. Inilah alasan breakpoint `min-width` harus diurutkan dari kecil ke besar. Pilihan 0 salah (tidak ada prioritas ukuran breakpoint), 2 salah (browser membaca semua media query yang cocok), 3 salah (tidak ada error; halaman tetap tampil, hanya layout-nya salah).

**Cross-check dengan kunci JSON:** tidak ada kunci untuk kuis Putaran 2 di `lessons-2026-11-21.json` (file itu hanya berisi kuis Putaran 1) — jawaban di atas murni dari penalaran sendiri, belum bisa di-cross-check.

---

# Putaran 3 — Sabtu, 21 November 2026

## Latihan (Putaran 3)

**Soal latihan (reviewId 64):** halaman blog responsif dari nol, mobile-first, BUKAN kartu produk — header (logo + nav Beranda, Artikel, Tentang, Kontak), hero artikel utama (judul + gambar), area konten utama, sidebar (form newsletter + daftar artikel populer), bagian 3 artikel terkait, footer. Aturan: (1) HP semua bertumpuk satu kolom, nav vertikal di bawah logo. (2) `clamp()` untuk judul hero, contoh `clamp(1.75rem, 5vw, 3rem)`. (3) `min-width: 768px`: nav horizontal, artikel terkait grid cair `repeat(auto-fit, minmax(240px, 1fr))` tanpa media query tambahan. (4) `min-width: 1024px`: konten utama + sidebar berdampingan `grid-template-columns: 2fr 1fr`. (5) Semua gambar `max-width: 100%` dan `height: auto`. Uji di lebar 360/768/1024/1280px: tanpa scroll horizontal, teks tidak terpotong, layout berubah mulus.

**File yang dibuat:**
- `review3_blog.html` — header (logo "Blog Brio" + nav 4 tautan: Beranda, Artikel, Tentang, Kontak), `main.layout-utama` berisi `article.artikel` (h1 "Mobile-First: Merancang dari Layar Terkecil Dulu", meta, gambar hero SVG, 3 paragraf) dan `aside.sidebar` (form newsletter: label + input email + tombol Berlangganan; 5 artikel populer), `section.artikel-terkait` berisi 3 kartu (masing-masing gambar + h3 + paragraf), footer.
- `review3_gaya.css` — gaya dasar HP: header/nav vertikal, grid 1 kolom untuk layout utama dan grid terkait; `@media (min-width: 768px)` → header baris + nav horizontal + `.grid-terkait { repeat(auto-fit, minmax(240px, 1fr)) }`; `@media (min-width: 1024px)` → grid `2fr 1fr`, gap 2,5rem; h1 `clamp(1.75rem, 5vw, 3rem)`; aturan umum `img { max-width: 100%; height: auto; }` plus di `.hero` dan `.kartu-terkait img`; tidak ada deklarasi `width: Npx` yang kaku; `box-sizing: border-box`.
- `review3_verifikasi.js` — skrip Node yang memeriksa struktur HTML dan aturan CSS secara otomatis (aturan diuji di dalam blok breakpoint yang benar).

**Cara memverifikasi:** `node review3_verifikasi.js` (dari folder pelajaran).

**Hasil verifikasi (21 Nov 2026, Node v24.22.1): 24 lulus, 0 gagal.** Yang diperiksa: meta viewport; link CSS; header logo+nav; nav tepat 4 tautan (Beranda, Artikel, Tentang, Kontak); hero h1 + gambar ber-alt; main berisi article+aside; sidebar form newsletter (form + input email + tombol submit); 5 artikel populer; tepat 3 kartu terkait, masing-masing punya gambar + h3; ada footer; urutan artikel sebelum sidebar; tag struktural seimbang; kurung kurawal seimbang; hanya `min-width`; breakpoint terurut 768 sebelum 1024; layout dasar 1 kolom (layout utama + grid terkait); nav + header dasar vertikal; 768px nav horizontal + grid terkait `auto-fit/minmax(240px, 1fr)`; 1024px grid `2fr 1fr` + gap; h1 `clamp`; semua gambar `max-width: 100%` + `height: auto`; tidak ada lebar tetap kaku.
- **Catatan jujur:** skrip ini memeriksa aturan CSS secara statis. Uji visual di lebar 360/768/1024/1280px (tidak ada scroll horizontal, teks tidak terpotong, layout berubah mulus di setiap breakpoint) tetap perlu dilakukan manual di browser, karena Node tidak me-render halaman.

## Kuis (Putaran 3)

**Soal:** Dalam pendekatan mobile-first, kamu menulis gaya dasar untuk HP lalu menambahkan `@media (min-width: 768px) { ... }`. Apa yang terjadi pada aturan di dalam media query tersebut saat halaman dibuka di HP selebar 360px?

**Pilihan:**
0. Aturan di dalam media query itu diabaikan karena lebar layar belum mencapai 768px
1. Aturan itu tetap diterapkan karena ditulis setelah gaya dasar
2. Aturan itu hanya diterapkan pada gambar, bukan pada teks dan layout
3. Browser menampilkan error karena media query tidak valid di HP

**Jawaban saya: indeks 0.**

**Penalaran (sebelum melihat kunci):** Media query adalah kondisi yang dievaluasi browser terhadap lebar viewport saat ini. Pada HP 360px, kondisi `min-width: 768px` bernilai salah (360 < 768), jadi seluruh blok media query dilewati dan hanya gaya dasar yang berlaku — persis itulah cara kerja mobile-first: gaya dasar untuk HP, aturan tambahan hanya aktif saat layar cukup lebar. Pilihan 1 salah (urutan penulisan hanya menentukan pemenang saat dua aturan sama-sama berlaku; aturan yang kondisinya salah tidak ikut bersaing sama sekali), 2 salah (media query tidak membedakan jenis elemen — yang membedakan adalah selektor di dalamnya), 3 salah (`min-width` adalah media query yang valid di semua perangkat; tidak ada error, bloknya hanya tidak aktif).

**Cross-check dengan kunci JSON:** tidak ada kunci untuk kuis Putaran 3 di `lessons-2026-11-21.json` (file itu hanya berisi kuis Putaran 1) — jawaban di atas murni dari penalaran sendiri, belum bisa di-cross-check.
