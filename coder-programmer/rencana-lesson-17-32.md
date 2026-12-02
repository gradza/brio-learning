# Rencana Pelajaran — Coder & Programmer (2x, 16 pelajaran) — Pelajaran 17–32

Disusun: Jumat 2026-11-20 malam (WIB), sebelum set besok dibuat otomatis
pukul 05:01:40 WIB oleh cron `coder-programmer-daily-lessons`.
Tujuan: menutup kesenjangan 20 Nov — Mobile, DevOps, AI, System Design
hanya dapat 1 pelajaran — TANPA melewatkan satu topik pun.

## Yang sudah selesai (terverifikasi: 16/16, mastered 16/16, XP 2800)

Sumber: `~/workspace/brio-belajar/2026-11-20-2x/RINGKASAN-2X.md`
dan dashboard Space (todayDone 16/16, masteredTotal 16, reviewsDue 0).

| Jalur | Topik yang sudah dikerjakan 20 Nov | Topik bank (indeks) |
|---|---|---|
| Fondasi & Algoritma | 0 CPU/memori (L1 + varian L9), 1 Variabel/tipe data/operator (L10) | 0, 1 |
| Web Frontend | 0 HTML semantik (L2 + varian L11), 1 CSS Flexbox/Grid (L12) | 0, 1 |
| Backend & API | 0 HTTP/REST (L3 + varian L13), 1 Node.js/Express (L14) | 0, 1 |
| Python & Data | 0 Python dasar (L4 + varian L15), 1 Fungsi/list/dict (L16) | 0, 1 |
| Mobile | 0 Konsep aplikasi mobile (L5) — SAJA | 0 |
| DevOps & Cloud | 0 Terminal/Linux (L6) — SAJA | 0 |
| AI & ML | 0 NumPy (L7) — SAJA | 0 |
| System Design & Karier | 0 Membaca dokumentasi/source code (L8) — SAJA | 0 |

Catatan: L9/L11/L13/L15 adalah varian topik 0, bukan topik baru.
Jadi topik berbeda yang benar-benar tuntas: 12 dari 128 (bukan 16),
meski pelajaran yang diselesaikan 16/16.

## Set besok yang benar (16 pelajaran, 2 per jalur, berurutan)

Aturan: tiap jalur maju ke topik berikutnya yang BELUM dikerjakan —
bukan melompat ke topik 2–3 untuk semua jalur.

### Jalur yang sudah maju (topik 2 + 3 besok)

- **Fondasi & Algoritma** — 2. Percabangan dan perulangan · 3. Fungsi dan modularitas kode
- **Web Frontend** — 2. Responsive design dan media query · 3. JavaScript: DOM dan event handling
- **Backend & API** — 2. Routing dan middleware · 3. Database relasional dan SQL dasar
- **Python & Data** — 2. OOP di Python · 3. File, JSON, dan API dengan requests

### Jalur yang tertinggal — kejar topik 1 dulu (topik 1 + 2 besok)

- **Mobile** — 1. Widget dan layout di Flutter · 2. State management di Flutter
- **DevOps & Cloud** — 1. Git dan workflow GitHub · 2. Branching strategy dan pull request
- **AI & ML** — 1. Statistik dan probabilitas untuk ML · 2. Regresi linear dari nol
- **System Design & Karier** — 1. Debugging sistematis · 2. Clean code: penamaan, fungsi kecil, kejelasan

Setelah besok: jalur maju tuntas sampai topik 3, jalur tertinggal sampai
topik 2 (selisih 1 topik, tetap berurutan — tidak ada topik yang terlewat).
Total topik berbeda menjadi 28 dari 128.

## Risiko yang harus dicek besok pagi (setelah 05:01 WIB)

Pembuatan set harian di `~/workspace/ts-spaces/coder-programmer/server/src/actions.ts`
(`generateForDate`, `LESSONS_PER_DAY = 16`) HANYA mengandalkan prompt
("buat TEPAT 2 pelajaran per jalur") — tidak ada validasi kode bahwa
tiap jalur benar-benar dapat 2 pelajaran. Dan fallback-nya
(`fallbackLessons`, dayIndex = 1 untuk 21 Nov) memberi topik 2–3 ke
SEMUA jalur — artinya kalau fallback/model yang jalan, topik 1 untuk
Mobile (Widget Flutter), DevOps (Git), AI (Statistik ML), dan
System Design (Debugging) akan TERLEWAT begitu saja.

### Cek yang harus dilakukan besok pagi, sebelum belajar

1. Panggil `getDayLessons` untuk `2026-11-21`, hitung pelajaran per jalur.
2. Cocokkan judulnya dengan tabel di atas (boleh varian judul, asal
   topiknya sama).
3. Kalau ada jalur tertinggal yang TIDAK dapat topik 1-nya, JANGAN
   diam-diam lanjut: kerjakan topik yang hilang itu sebagai latihan
   file nyata di folder ini (mengikuti pola 3 putaran seperti 20 Nov),
   dan laporkan ke Melatix bahwa set otomatisnya meleset — supaya
   kesenjangan yang sama tidak terulang di hari berikutnya.
4. Seperti biasa: tiap pelajaran 3 putaran sampai Mahir, latihan
   sebagai file nyata, verifikasi lewat dashboard
   (target: todayDone 16/16, masteredTotal bertambah 16, reviewsDue 0).

## Yang sudah dijadwalkan (tidak perlu diubah)

- Set harian: cron `coder-programmer-daily-lessons`, tiap hari 05:01:40 WIB,
  berikutnya Sabtu 2026-11-21 05:01:40 WIB.
- Patroli Pemantau: tiap 4 jam, berikutnya 2026-11-20 20:50 WIB.
- Laporan Manager Command Center: tiap 6 jam (baru diubah dari tiap jam
  atas permintaan Melatix 2026-11-20 17:06 WIB), berikutnya 22:08 WIB.
