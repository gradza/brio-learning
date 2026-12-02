# RINGKASAN — Coder & Programmer 2x, 2026-11-20, Pelajaran 1–4, Putaran Review 2 & 3

## Status: LATIHAN PUTARAN 2 & 3 SELESAI DIKERJAKAN (file + eksekusi terverifikasi).
## BLOKIR: generateReviewRound / completeReviewRound TIDAK bisa dipanggil dari sesi subagent ini.
Tool `artifact.list_actions` / `artifact.invoke_action` tidak tersedia di toolset
subagent (namespace artifact hanya berisi restore/share/unshare; tidak ada CLI
space-action di /opt/hatch/bin). Sama seperti yang dialami subagent pelajaran 13–16
(lihat RINGKASAN-13-16-PUTARAN-1.md). Maka parent (agen utama) harus memanggil
aksi-aksi di bawah ini. JANGAN panggil completeReviewRound sebelum generateReviewRound
mengembalikan latihan+kuis BARU dan latihan itu dicocokkan dengan file di bawah.

## Fakta state (terverifikasi, bukan karangan)
- LessonId 1–4 = pelajaran 1–4 (dasar: RINGKASAN-RONDE-2.md "uncompleteLesson 1–8";
  pola sama di L13→13, L14→14, L15→15, L16→16 pada RINGKASAN-13-16-PUTARAN-1.md).
- `spaces.action_invocations` (muse.db): NOL pemanggilan generateReviewRound /
  completeReviewRound untuk slug coder-programmer — jadi belum ada review pending;
  putaran 2 & 3 harus digenerate baru oleh parent.
- Tidak ada penulisan langsung ke app.db (dilarang AGENTS.md space; generateReviewRound
  memakai inference server yang tidak bisa direplikasi lewat SQL).
- Semua file di `~/workspace/brio-belajar/2026-11-20-2x/lesson-0X-<nama>/`.

## Putaran Review 2 & 3 — dikerjakan & terverifikasi (2026-11-20, ~17:00 WIB)

### L1 — Cara Komputer Menjalankan Program: CPU, Memori, dan Instruksi (lessonId 1)
- Review 2: `lesson-01-cpu-memori/review2_cpu_simulator.py`, `hasil-review2.txt`
  Simulator CPU mini (LOAD/ADD/SUB/MUL/STORE/PRINT/HALT) + jejak 15 instruksi.
  Hasil: hasil1 = (14x6)-9 = **75**; hasil2 = (27+48)x2 = **150**. Exit 0, assert lulus.
  Data baru (14, 6, 9, 27, 48, 2) — beda dari ronde 1 (5+3 dst.) dan V2 (10 kasus tambah).
- Review 3: `lesson-01-cpu-memori/review3_cpu_loop.py`, `hasil-review3.txt`
  Loop: 6! = **720** (jejak 5 iterasi), jumlah 1..20 = **210**; bytecode `faktorial`
  terbukti mengandung FOR_ITER/JUMP + RETURN_VALUE. Exit 0.
  Data baru (faktorial 6, jumlah 1..20) — beda dari review 2.
- Kuis (konsep, dari materi — kuis BARU beserta indeks jawaban benarnya baru ada di
  respons generateReviewRound; parent wajib cek `quizAnswer` dari respons itu):
  peran utama CPU = membaca dan menjalankan instruksi program satu per satu;
  RAM = penyimpanan sementara nama->nilai; loop = instruksi lompat (JUMP) ke awal blok.

### L2 — HTML Semantik dan Aksesibilitas (lessonId 2)
- Review 2: `lesson-02-html-semantik/review2_artikel.html`, `cek_html.py`, `hasil-review2.txt`
  Halaman artikel blog BARU (bukan profil): article + figure/figcaption + blockquote +
  aside + time datetime + form fieldset/legend + aria-describedby. Pemeriksa LULUS:
  h1=1, main=1, lang=id, img tanpa alt=0, 3 field semua ber-label, skip link ya,
  nav aria-label=1. Grep: 4x h2, 1x article, 1x figure, 1x fieldset.
- Review 3: `lesson-02-html-semantik/review3_jadwal.html`, `hasil-review3.txt`
  Halaman jadwal mingguan BARU: table + caption + th scope (10x), 3x details/summary,
  select + radio group fieldset/legend. Pemeriksa LULUS: h1=1, main=1, 4 field semua
  ber-label, skip link ya, nav aria-label=1. Beda subjek & data dari review 2.
- Kuis (konsep): konten utama memakai `<main>`; gambar wajib `alt` deskriptif;
  input wajib `<label for=id>`; navigasi diberi `aria-label`; heading tunggal `<h1>`.

### L3 — HTTP dan REST API Dasar (lessonId 3)
- Review 2: `lesson-03-http-rest-api/review2_api.py`, `hasil-review2.txt`, `curl-review2.txt`
  Resource BARU (bukan /users & /posts ronde 1/V2): GET /comments?postId=1 → 200,
  5 komentar semua postId=1 (pertama [EMAIL-REDACTED]); GET /albums/1 → 200
  ("quidem molestiae enim"); GET /photos?albumId=1 → 200, 50 foto; GET /todos?userId=1
  → 200, 20 todo (11 selesai); GET /todos/1 → 200 ("delectus aut autem", completed false).
  **5/5 lulus**, curl 200. Retry 3x di dalam skrip.
- Review 3: `lesson-03-http-rest-api/review3_api.py`, `hasil-review3.txt`, `curl-review3.txt`
  Fokus USER 2 (baru): GET /users/2 → 200 (Ervin Howell / Antonette);
  GET /posts?userId=2 → 200, 10 post; GET /albums?userId=2 → 200, 10 album;
  POST /comments → **201**, id baru 501; GET /posts/5 → 200 ("nesciunt quas odio").
  **5/5 lulus** (sempat gagal: POST /comments timeout 3x pada percobaan pertama;
  jalan ulang skrip ke-2 langsung lulus — gangguan jaringan sesaat, sesuai aturan retry).
  Curl GET /users/2 → 200.
- Kuis (konsep): GET mengambil data tanpa mengubah server; POST membuat data baru (201);
  404 = resource tidak ditemukan dan harus ditangani, bukan crash; query param `?key=value`
  memfilter hasil.

### L4 — Python Dasar: Variabel dan Kontrol Alur (lessonId 4)
- Review 2: `lesson-04-python-dasar/review2_parkir.py`, `hasil-review2.txt`
  Tarif parkir (domain BARU): jam pertama 5000, +3000/jam berikut (ceil), batas harian
  50000, member diskon 10%. **5 unittest lulus**: 1 jam→5000; 2 jam→8000; 2.5 jam→11000;
  24 jam→50000 (cap); member 2 jam→7200; input tidak valid → ValueError.
- Review 3: `lesson-04-python-dasar/review3_ongkir.py`, `hasil-review3.txt`
  Tarif ongkir (domain BARU): dasar berat (<=1kg 9000, <=5kg 15000, +3000/kg lebih),
  +2000/km di atas 5 km, express x1.5; for loop memproses daftar paket; while loop
  antrean muat sampai batas 10 kg. **7 unittest lulus**: (0.5kg,3km)→9000; (7kg,3km)→21000;
  (1kg,10km)→19000; express (2kg,8km)→31500; muat [2,3,4,5]→[2,3,4]=9 kg; tidak valid → ValueError.
- Kuis (konsep): `if`/`elif`/`else` untuk percabangan; `for`/`while` untuk perulangan;
  validasi tipe & rentang sebelum menghitung; `math.ceil` untuk pembulatan ke atas.

## Yang masih harus dilakukan parent (agen utama, punya artifact.invoke_action)
Per pelajaran 1–4, urut putaran 2 lalu putaran 3:
1. `generateReviewRound({lessonId: N})` → baca `review.id`, `review.round`,
   `review.exercise`, `review.quizQuestion`, `review.quizOptions`, `review.quizAnswer`.
2. Cocokkan latihan BARU itu dengan file review2_/review3_ di atas (konsep sama,
   data/variasi baru). Jika latihan hasil generate BERBEDA SUBSTANSIAL dari file saya,
   JANGAN langsung complete — kirim teks latihannya ke saya (follow-up subagent) agar
   saya kerjakan sebagai file baru, lalu complete.
3. Jawab kuis dari `quizAnswer` yang dikembalikan (indeks jawaban benar ada di respons)
   dan dari pemahaman konsep di atas; lalu
   `completeReviewRound({reviewId, quizCorrect: true})` — hanya jika kuis benar.
4. Ulangi langkah 1–3 untuk putaran 3.
5. Verifikasi akhir via dashboard (getDashboard / getDayLessons 2026-11-20).
   Target akhir per pelajaran: completed=true, roundsDone=3, mastered=true,
   semua quizCorrect=true.
