# RINGKASAN — Coder & Programmer — Pelajaran 417–432

## Angka Space (terverifikasi via artifact.inspect, read-only)
- Sebelum: todayDone **0/16**, total selesai **96**, mastered/mahir **80**, reviewsDue ditampilkan **8** (cap `slice(0,8)`; selesai-belum-mahir turunan 96−80=16), XP **15200**, streak 0, Pemula 86% ke level berikut.
- Sesudah latihan: **belum berubah di Space** — penandaan gagal dari sesi subagen ini (lihat Blocker). Jangan klaim selesai di Space sebelum action dijalankan dan dashboard dicek ulang.

## Latihan nyata: 16/16 lulus uji
Folder: `~/workspace/brio-belajar/2026-12-16/` — uji ulang: `python3 run_all.py` → `HASIL: 16/16 lulus`.

| id | Topik | Berkas utama | Bukti uji |
|---|---|---|---|
| 417 | Array dan String | lesson-417-array-string/main.py | rata 82,0; lulus [70,85,90,100]; list kosong aman |
| 418 | Stack dan Queue | lesson-418-stack-queue/main.py | undo/redo LIFO; printer FIFO A,B,C |
| 419 | ES6+ | lesson-419-es6/main.mjs + math.mjs | arrow/destructuring/module/spread, Node assert |
| 420 | Fetch API Async/Await | lesson-420-fetch-async/main.mjs | server HTTP lokal nyata; 404 ditolak via res.ok |
| 421 | ORM dan Migrasi | lesson-421-orm-migrasi/main.py | migrasi SQLite 1→3 idempoten |
| 422 | Session vs JWT | lesson-422-session-jwt/main.py | JWT HS256: tamper + expiry ditolak; session bisa dicabut |
| 423 | Virtualenv dan pip | lesson-423-virtualenv-pip/main.py | requirements ter-parse; deteksi venv |
| 424 | Pandas Dasar | lesson-424-pandas/main.py | pandas 2.1.4 nyata; Minuman Rp2.190.000 |
| 425 | Data API Mobile | lesson-425-mobile-api-state/main.mjs | state loading/success/empty/error+retry |
| 426 | Penyimpanan Lokal Mobile | lesson-426-penyimpanan-lokal-mobile/main.py | preferensi + SQLite + token PBKDF2 |
| 427 | Docker Compose | lesson-427-docker-compose/docker-compose.yml + validasi.py | struktur + urutan healthcheck; docker TIDAK terinstal, tidak diklaim jalan |
| 428 | CI/CD GitHub Actions | lesson-428-github-actions/.github/workflows/ci.yml + test_app.py | langkah test lokal 2 passed |
| 429 | Evaluasi dan Overfitting | lesson-429-evaluasi-overfitting/main.py | hafalan MSE latih 0, uji 4845; model umum uji 0,262 |
| 430 | Neural Network Dasar | lesson-430-neural-network/main.py | MLP 2-4-1 backprop belajar XOR [0,021; 0,966; 0,97; 0,039] |
| 431 | Refactoring Aman | lesson-431-refactoring/main.py | ekuivalen lama-vs-baru 5 kasus incl. batas |
| 432 | Piramida Testing | lesson-432-piramida-testing/main.py | unit + HTTP nyata integrasi/e2e |

Tiap folder juga berisi `catatan.md` (inti + kuis). Generator: `build_latihan.py` + `build_latihan2.py`.

## Catatan topik distinct
Topik 417–432 adalah varian pengulangan topik awal kurikulum (mis. Array/String pernah id 33 pada 22 Nov), jadi menyelesaikan set ini menaikkan todayDone/completions, tetapi total topik distinct kurikulum kemungkinan tetap 96/128. Laporkan dua angka itu terpisah.

## Blocker penandaan Space (persis)
- `artifact.list_actions` slug `coder-programmer` BERHASIL: completelesson, completereviewround, generatedailylessons, generatereviewround, getdashboard, getdaylessons, refreshdailylessons, setfocustrack, uncompletelesson.
- Skema `completelesson`: `{lessonId: integer, quizCorrect: boolean}` wajib.
- `artifact.invoke_action` TIDAK tersedia di sesi subagen ini. Error verbatim: `Unknown tool 'artifact.invoke_action': no exact match exists in this agent's advertised tool list. Choose an exact name from that list. This is a non-retryable availability result; do not repeat the unchanged call.`
- Karena itu tidak ada pelajaran yang ditandai selesai dari sesi ini, dan app.db tidak disentuh.

## Langkah parent untuk menuntaskan
1. `completelesson` untuk id 417–432 (quizCorrect sesuai kuis Space; jawaban konsep ada di tiap catatan.md).
2. Dua ronde review per pelajaran (`generatereviewround` + `completereviewround`) agar roundsDone=3 / Mahir, sesuai skill.
3. Review tertunda lama id 129–136 (putaran 1/3, asal 28 Nov; latihan aslinya ada di `~/workspace/brio-belajar/2026-11-28/`) juga perlu ronde lanjutan; total belum-mahir 16, dashboard hanya menampilkan 8 tertua.
4. Verifikasi `getdashboard` + `getdaylessons` 2026-12-16 sesudahnya dan laporkan angka sebelum→sesudah dari dashboard, bukan dari berkas ini.
