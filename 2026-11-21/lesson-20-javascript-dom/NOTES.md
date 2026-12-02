# NOTES — L20: JavaScript: DOM dan Event Handling (Putaran 1)

- **Pelajaran:** id 20, track Web Frontend — "JavaScript: DOM dan Event Handling — Membuat Halaman Menjadi Interaktif"
- **Tanggal:** Sabtu, 21 November 2026
- **Sumber:** "50 Free Resources Every Web Dev Beginner Needs (Bookmarked by 10,000+ Devs)" — https://dev.to/devraj_singh7/50-free-resources-every-web-dev-beginner-needs-bookmarked-by-10000-devs-4632

## Ringkasan materi

1. **DOM = pohon objek dari halaman HTML** yang bisa dibaca/diubah JavaScript. Elemen dipilih dengan `document.querySelector`, lalu teks/kelas/gayanya diubah lewat properti seperti `textContent` — halaman jadi interaktif tanpa reload.
2. **Event handling dengan `addEventListener`:** pasang fungsi yang berjalan saat event (mis. `click`) terjadi pada elemen tertentu. Lebih rapi daripada JS inline di atribut HTML karena logika dan tampilan tetap terpisah.
3. **Ubah data dulu, lalu perbarui tampilan dari data** (contoh: naikkan variabel `hitung`, baru tulis ke `textContent`) agar data dan tampilan tidak sinkron-silang. Untuk banyak elemen serupa, pakai **event delegation** (satu listener di wadah).
4. **Waspadai `null`:** `querySelector` mengembalikan `null` kalau elemen tidak ditemukan, dan `addEventListener` pada `null` akan error. Pastikan skrip jalan setelah HTML dimuat (script di akhir `body` atau pakai `defer`), dan periksa elemen sebelum dipakai.

## Latihan (Putaran 1)

**Soal latihan:** halaman penghitung dengan tombol Tambah, Kurang, Reset, plus pesan yang berubah saat angka mencapai 10; tambah satu input nama dan tombol Sapa yang menampilkan `Halo, [nama]!` tanpa reload.

**File yang dibuat:**
- `r1_penghitung.html` — penghitung (`#angka`, `#pesan`, tombol Tambah/Kurang/Reset) + form sapaan (input `#input-nama`, tombol Sapa, `#sapaan`). Pesan "Hebat! Kamu sudah mencapai 10 🎉" muncul saat angka ≥ 10 dan hilang saat turun di bawah 10. Sapaan memakai `trim()` dan memberi pesan ramah kalau nama kosong. Script ditaruh di akhir `body` sesuai materi.
- `r1_script.js` — JS yang sama, diekstrak otomatis dari blok `<script>` di HTML (untuk `node --check` dan pengujian).
- `r1_test.js` — skrip Node yang menguji logika DOM dengan stub `document` minimal (elemen palsu dengan `textContent`, `value`, `addEventListener`, dan simulasi klik), lalu menjalankan `r1_script.js` di dalamnya.

**Cara memverifikasi:**
1. `node --check r1_script.js` — cek sintaks JS.
2. `node r1_test.js` — jalankan 14 asersi perilaku (klik Tambah/Kurang/Reset, pesan di angka 10, sapaan dengan nama ber-spasi dan nama kosong).

**Hasil verifikasi (21 Nov 2026, Node v24.22.1):**
- `node --check r1_script.js`: **OK** (sintaks valid).
- `node r1_test.js`: **14 lulus, 0 gagal.** Semua perilaku teruji: awal 0/pesan kosong; 1× Tambah → 1; 10× Tambah → 10 dan pesan muncul; 11 → pesan tetap ada; 2× Kurang dari 11 → 9 dan pesan hilang; Reset → 0; Kurang dari 0 → -1 (sengaja tidak dibatasi, sesuai latihan); Sapa "Brio" → "Halo, Brio!"; nama ber-spasi di-`trim`; nama kosong → diminta mengisi nama.
- **Catatan jujur:** saat uji pertama, 5 asersi "gagal" — penyebabnya bug di skrip uji saya sendiri, bukan di kode latihan: stub `textContent` menyimpan angka mentah (number `1`) sementara asersi membandingkannya dengan string `"1"` memakai `===`. Di DOM asli, `textContent` selalu string. Saya perbaiki stub-nya (setter `textContent` me-`String()` nilai, meniru DOM asli), lalu uji ulang: **14/14 lulus**. Tidak ada perubahan pada `r1_penghitung.html` karena kodenya memang sudah benar.

## Kuis

**Soal:** Metode JavaScript yang tepat untuk memilih sebuah elemen HTML berdasarkan id atau class adalah:

**Pilihan:**
0. `document.createStyle()`
1. `document.querySelector()`
2. `window.print()`
3. `Math.random()`

**Jawaban saya: indeks 1.**

**Penalaran (sebelum melihat kunci):** `document.querySelector()` menerima selektor CSS (`#id` atau `.class`) dan mengembalikan elemen pertama yang cocok — persis yang dijelaskan materi. `document.createStyle()` bukan metode DOM yang ada; `window.print()` membuka dialog cetak; `Math.random()` menghasilkan angka acak dan tidak berhubungan dengan DOM.

**Cross-check dengan kunci JSON:** `quizAnswer = 1` — **cocok**.

---

# Putaran 2 — Sabtu, 21 November 2026

## Latihan (Putaran 2)

**Soal latihan (reviewId 35):** halaman Daftar Tugas Interaktif — satu input teks + tombol Tambah untuk menambah tugas tanpa reload. Setiap tugas punya tombol Selesai dan Hapus. Klik Selesai (atau klik teks tugas) mencoret tugas dan mengubah warnanya, klik Hapus menghapus tugas dari DOM. Penghitung otomatis menampilkan jumlah tugas belum selesai, diperbarui setiap tambah/selesai/hapus. Tiga tombol filter — Semua, Aktif, Selesai. Input kosong ditolak dengan pesan peringatan di halaman. Event delegation: satu event listener pada elemen daftar induk, agar tombol tugas baru tetap berfungsi.

**File yang dibuat:**
- `review2_tugas.html` — input `#input-tugas` + tombol `#tombol-tambah`, `<p id="peringatan">`, tiga tombol filter (`.filter`, `data-filter="semua|aktif|selesai"`), `<p id="penghitung">`, `<ul id="daftar-tugas">` (kosong di awal; tugas dibuat lewat JS). Memuat `review2_script.js` lewat `<script src>` di akhir `body`, jadi tidak ada duplikasi kode antara HTML dan file JS.
- `review2_script.js` — logika: `tambahTugas()` (tolak input kosong setelah `trim()`, buat `li` berisi `span.teks` + tombol Selesai + tombol Hapus), satu listener `click` pada `#daftar-tugas` (delegation: `event.target.closest("li")`, hapus jika target `.tombol-hapus`, toggle `.selesai` jika target `.tombol-selesai` atau `.teks`), `perbaruiPenghitung()` (hitung `li` tanpa class `selesai`), `terapkanFilter()` (toggle class `.tersembunyi` sesuai filter aktif). Enter di input juga menambah tugas.
- `review2_tugas.css` — `.selesai .teks` dicoret + warna memudar; `.tersembunyi { display: none; }`; tombol `min-height: 44px`.
- `review2_test.js` — skrip Node yang menguji logika dengan stub DOM minimal (elemen palsu dengan `classList`, `appendChild`, `remove`, `closest`, `querySelectorAll`, dan simulasi klik dengan target tertentu untuk menguji delegation), lalu menjalankan `review2_script.js` yang sama dengan yang dipakai halaman.

**Cara memverifikasi:**
1. `node --check review2_script.js` — cek sintaks JS.
2. `node review2_test.js` — jalankan asersi perilaku.

**Hasil verifikasi (21 Nov 2026, Node v24.22.1):**
- `node --check review2_script.js`: **OK** (sintaks valid).
- `node review2_test.js`: **17 lulus, 0 gagal.** Semua perilaku teruji: HTML memuat script + semua elemen ada; awal penghitung 0; tambah 2 tugas → penghitung 1 lalu 2; input dibersihkan setelah tambah; input kosong (spasi saja) ditolak dengan peringatan dan jumlah tugas tetap 2; klik Selesai pada tugas baru (delegation) → selesai + penghitung 1; klik teks tugas → selesai + penghitung 0; klik Selesai lagi → batal selesai; filter Selesai/Aktif/Semua menampilkan tugas yang benar; hapus tugas → penghitung ikut turun; tambah + hapus tugas baru setelah semua tugas dihapus tetap berfungsi (bukti delegation bekerja pada elemen yang dibuat belakangan).

## Kuis (Putaran 2)

**Soal:** Kamu membuat daftar tugas di mana item baru ditambahkan lewat JavaScript setelah halaman dimuat. Tombol hapus pada item awal berfungsi, tetapi tombol hapus pada item baru tidak merespons klik. Apa penyebab paling mungkin dan solusi yang paling tepat?

**Pilihan:**
0. Karena browser memblokir JavaScript setelah halaman dimuat, jadi semua event harus ditulis langsung di atribut HTML.
1. Karena event listener hanya dipasang pada tombol yang sudah ada saat script pertama dijalankan, sehingga tombol baru tidak memilikinya; gunakan event delegation dengan memasang listener pada elemen induk daftarnya.
2. Karena querySelector hanya bisa memilih satu elemen, jadi harus memakai getElementById untuk setiap tombol baru.
3. Karena tombol baru harus diberi gaya khusus di CSS agar bisa diklik oleh pengguna.

**Jawaban saya: indeks 1.**

**Penalaran (sebelum melihat kunci):** `addEventListener` dipasang pada elemen tertentu yang ada pada saat kode itu dijalankan; elemen yang dibuat belakangan lewat `createElement`/`appendChild` tidak otomatis mewarisi listener itu, jadi kliknya tidak ditangkap siapa pun. Solusinya bukan memasang listener baru untuk setiap tombol (boros dan mudah lupa), melainkan event delegation: satu listener di elemen induk (`ul`) — klik pada tombol anak akan "menggelembung" (bubble) ke induk, lalu handler memeriksa `event.target` untuk tahu tombol mana yang diklik. Pilihan 0 salah (browser tidak memblokir JS setelah load; justru itulah cara kerja DOM dinamis), 2 salah (`querySelectorAll` bisa memilih banyak elemen, dan masalahnya bukan cara memilihnya), 3 salah (CSS tidak menentukan apakah klik ditangkap listener).

**Cross-check dengan kunci JSON:** tidak ada kunci untuk kuis Putaran 2 di `lessons-2026-11-21.json` (file itu hanya berisi kuis Putaran 1) — jawaban di atas murni dari penalaran sendiri, belum bisa di-cross-check.

---

# Putaran 3 — Sabtu, 21 November 2026

## Latihan (Putaran 3)

**Soal latihan (reviewId 61):** aplikasi Daftar Tugas Interaktif tanpa reload — satu input teks + tombol "Tambah Tugas" (klik tombol atau Enter menambah tugas; tugas kosong ditolak dengan pesan peringatan di bawah input). Setiap tugas punya: teks tugas, penanda selesai (checkbox) — tugas selesai tampil tercoret dan berubah warna — serta tombol "Hapus". Tiga tombol filter (Semua, Aktif, Selesai) yang langsung menyaring daftar saat diklik, teks penghitung otomatis "X tugas belum selesai" yang selalu diperbarui, dan tombol "Hapus yang Selesai". Karena tombol Hapus dan penanda selesai dibuat dinamis, gunakan event delegation (satu listener pada elemen daftar induk). Kriteria berhasil: menambah, menandai selesai, menghapus, memfilter, dan memperbarui penghitung semuanya instan tanpa reload.

**File yang dibuat:**
- `review3_tugas.html` — input `#input-tugas` + tombol `#tombol-tambah`, `<p id="peringatan">`, tiga tombol filter (`.tombol-filter`, `data-filter="semua|aktif|selesai"`), `<p id="penghitung">`, `<ul id="daftar-tugas">` (kosong di awal; tugas dibuat lewat JS), tombol `#tombol-hapus-selesai`. Memuat `review3_script.js` lewat `<script src>` di akhir `body`.
- `review3_script.js` — logika: `tambahTugas()` (tolak input kosong setelah `trim()`, buat `li` berisi checkbox `.checkbox-selesai` + `span.teks` + tombol `.tombol-hapus`), satu listener `click` pada `#daftar-tugas` (delegation: `event.target.closest("li")`, hapus jika target `.tombol-hapus`, toggle `.selesai` jika target `.checkbox-selesai` atau `.teks`), `perbaruiPenghitung()` (hitung `li` tanpa class `selesai`), `terapkanFilter()` (toggle class `.tersembunyi` sesuai filter aktif), listener tombol "Hapus yang Selesai" (hapus semua `li.selesai`), Enter di input juga menambah tugas. Baru dibanding Putaran 2: penanda selesai berupa checkbox (bukan tombol Selesai) dan tombol "Hapus yang Selesai".
- `review3_tugas.css` — `.selesai .teks` dicoret + warna memudar; `.tersembunyi { display: none; }`; tombol `min-height: 44px`.
- `review3_test.js` — skrip Node yang menguji logika dengan stub DOM minimal (elemen palsu dengan `classList`, `appendChild`, `remove`, `closest`, `querySelectorAll`, `setAttribute`, dan simulasi klik/keydown untuk menguji delegation), lalu menjalankan `review3_script.js` yang sama dengan yang dipakai halaman.

**Cara memverifikasi:**
1. `node --check review3_script.js` — cek sintaks JS.
2. `node review3_test.js` — jalankan asersi perilaku.

**Hasil verifikasi (21 Nov 2026, Node v24.22.1):**
- `node --check review3_script.js`: **OK** (sintaks valid).
- `node review3_test.js`: **23 lulus, 0 gagal.** Semua perilaku teruji: HTML memuat script + semua elemen ada; skrip membuat checkbox; CSS coret + `.tersembunyi`; awal penghitung 0; tambah 2 tugas (tombol + Enter) → penghitung 2; input dibersihkan; tugas baru punya checkbox + teks + Hapus; input kosong ditolak dengan peringatan; klik checkbox tugas baru (delegation) → selesai + penghitung 1; klik teks → selesai + penghitung 0; klik checkbox lagi → batal selesai; filter Selesai/Aktif/Semua menampilkan tugas yang benar; hapus tugas → penghitung turun; "Hapus yang Selesai" hanya menghapus tugas selesai (2 aktif tersisa); hapus semua lalu tambah tugas baru tetap berfungsi, checkbox-nya juga berfungsi (bukti delegation bekerja pada elemen yang dibuat belakangan).

## Kuis (Putaran 3)

**Soal:** Dalam aplikasi daftar tugas, tombol "Hapus" untuk setiap tugas dibuat secara dinamis lewat JavaScript setelah halaman dimuat. Jika kamu hanya memasang addEventListener pada tombol-tombol yang ada saat halaman pertama kali dimuat, mengapa tombol Hapus pada tugas yang baru ditambahkan tidak berfungsi?

**Pilihan:**
0. Karena JavaScript tidak bisa membuat elemen baru setelah halaman dimuat
1. Karena event listener hanya terpasang pada elemen yang ada saat kode itu dijalankan, sehingga elemen baru tidak otomatis memilikinya
2. Karena tombol yang dibuat dengan JavaScript selalu berstatus disabled secara default
3. Karena browser memblokir semua klik pada elemen yang tidak ada di HTML awal

**Jawaban saya: indeks 1.**

**Penalaran (sebelum melihat kunci):** `addEventListener` dipasang pada objek elemen tertentu yang ada pada saat baris kode itu dieksekusi; elemen yang dibuat belakangan lewat `createElement`/`appendChild` adalah objek baru yang tidak pernah dilewati baris pemasangan listener itu, jadi kliknya tidak ditangkap siapa pun. Solusinya event delegation: satu listener di elemen induk (`ul`) — klik pada tombol anak menggelembung (bubble) ke induk, lalu handler memeriksa `event.target` untuk tahu tombol mana yang diklik, sehingga tombol yang dibuat kapan pun tetap berfungsi. Pilihan 0 salah (membuat elemen lewat JS setelah load justru cara kerja normal DOM dinamis — `createElement`/`appendChild`), 2 salah (elemen yang dibuat JS tidak disabled secara default; status disabled hanya jika atribut `disabled` dipasang), 3 salah (browser tidak memblokir klik pada elemen dinamis; yang hilang hanyalah listener-nya, bukan kliknya).

**Cross-check dengan kunci JSON:** tidak ada kunci untuk kuis Putaran 3 di `lessons-2026-11-21.json` (file itu hanya berisi kuis Putaran 1) — jawaban di atas murni dari penalaran sendiri, belum bisa di-cross-check.
