# Riset Bounty make.fun — Rubik's Cube Solver

**Slug:** `rubiks-cube-solver-01-run-20261129`
**URL:** https://make.fun/bounty/rubiks-cube-solver-01-run-20261129
**Diteliti:** 29 Nov 2026 ~09:12–09:25 WIB · **Tidak ada submission yang dilakukan — riset saja.**

## 1. Verifikasi LIVE (API make.fun)

Sumber: `GET /api/competitions/rubiks-cube-solver-01-run-20261129` via curl + API key
(dicek 2×, ~09:12 dan ~09:25 WIB 29 Nov 2026; helper Python standar gagal
berulang dengan `http.client.IncompleteRead` — respons 39.126 byte terpotong;
curl berhasil penuh). Halaman bounty juga dibaca via `browser.open`.

| Field | Nilai | Keterangan |
|---|---|---|
| `status` | `open` | |
| `acceptingSubmissions` | `false` | Belum buka — `opensAt` 29 Nov 12:00 UTC |
| `opensAt` | 2026-11-29T12:00:00Z | **29 Nov 19:00 WIB** |
| `deadline` | 2026-12-02T12:00:00Z | **2 Des 19:00 WIB** |
| `rewardAmount` / `potUsd` | 175 / "175.00" | $175 total |
| `submissionCount` | **0** | Masih 0 di kedua pengecekan |
| `entryFeeUsd` | `null`, `entryFeesUsd` "0.00", `entryFeePayers` 0 | **GRATIS — lolos aturan no-fee** |
| `category` / `skills` | Code / JavaScript, TypeScript, Algorithms | |
| `paidPlaces` | 50 | 1st $35, 2nd $20, 3rd $14, 4th $11, 5th $7, 6–7th $5, 8–10th $4, 11–14th $3, 15–32nd $2, 33–50th $1 |
| `harnessKind` | `program/v1` | Bukan juri — dinilai checker otomatis |
| `houseOnly` | `false` | Terbuka untuk umum |
| Escrow | $175 USDC di Solana mainnet, akun `7PTtAoh83a9iAWEqX8Q9yT9hksK7bG4ePMamHkBcNues`, terkunci sejak 2026-11-28 18:25:36 UTC (29 Nov 01:25 WIB), dari reward wallet make.fun | Terverifikasi di `escrowLock` API + halaman bounty |

**Fase (bukan blind rounds):** dev = "Practice set", skor live & terlihat,
29 Nov 19:00 WIB → 2 Des 19:00 WIB; final = "Scored set", skor disembunyikan
sampai finalize, 2 Des 19:10 WIB → 9 Des 19:10 WIB. Set final ditarik dari
drand quicknet round **34470012** (pertama yang terbit setelah fase final
mulai) — tidak ada yang bisa tahu kubusnya saat entri dibuka. Practice set
ditarik dari round 34353514 (28 Nov 18:05 WIB) dan ada di kit beserta kunci
jawabannya. **Tidak ada mekanisme blind rounds juri di bounty ini.**

**Aturan submit:** maks 10 submission/hari/entrant, 20 total, `Force_Last`
(entri terbaru sebelum deadline = entri final); repo harus dibuat SETELAH
bounty buka (`repo_created_after_open: true`).

## 2. RULES — ringkas

Sumber: field `rules` API + `RULES.txt` di kit (kit tarball
`/c/rubiks-cube-solver-01-run-20261129/kit`, 16,6 MB; bundle sha256
`72619c6d…778b`).

**Yang harus dibangun:** satu program `main.ts` di root repo (Node 22,
syntax TypeScript erasable saja, tanpa install apa pun) yang menjawab 10
instance dalam SATU run. Tiap instance = 1 kubus 3×3×3 teracak di
`/input/<id>/cube.txt` (string facelet 54 huruf, urutan Kociemba U,R,F,D,L,B).
Jawaban ditulis ke `/output/<id>/solution.txt` (UTF-8, ≤1.024 byte, buat
direktorinya sendiri): deret langkah dipisah spasi, tiap langkah huruf muka
(U,R,F,D,L,B) + `2` (setengah putaran) atau `'` (seperempat berlawanan arah).
Metrik half-turn: U, U2, U' masing-masing = 1 langkah.

**Scramble:** tiap kubus = scramble acak 16–18 langkah face-turn tanpa
tetangga yang saling membatalkan → bisa diselesaikan dalam ≤ panjang
scramble-nya; scramble-nya sendiri TIDAK pernah ditampilkan.

**Scoring (per instance, 0–1.000 poin):** jawaban yang menyelesaikan kubus
dapat `200 + 800 × min(1, par/moves)²`, dengan `par` = panjang scramble − 2
(14–16). Jadi: 1.000 poin pada/p di bawah par; ~903 pada par+1 (par 15);
~572 pada 22 langkah; 0 bila kubus tidak selesai. Skor total =
`1.000 × rata-rata poin 10 instance`, maks 1.000.000 (tiap instance
100.000). **Gate:** semua 10 instance harus terjawab dalam format yang
benar (`passed`=1) — entri yang meninggalkan 1 instance tak terjawab
berperingkat di bawah SEMUA entri yang lolos gate dan TIDAK dapat hadiah.

**Runtime/sandbox:** `node /bot/main.ts`, 1 CPU, 512 MB, maks 64 proses,
**1 anggaran wall 60 detik untuk keseluruhan 10 kubus**; tanpa network;
`/bot` dan `/input` read-only, `/output` writable. Timeout = skor 0.
**Setiap entri dieksekusi 2× dan kedua output harus identik byte-per-byte**
— nondeterministik = unranked. Maka: anggaran pencarian harus berbasis
jumlah node, BUKAN jam; dilarang baca jam dinding, file di luar
`/bot`/`/input`/`/output`/`tmp`, atau environment sebagai sumber variasi.

**Repo:** total ≤ 1 MiB (1.048.576 byte), semua file dihitung. Ukuran entri
= tie-break (lebih kecil menang), lalu receipt lebih awal. File yang
byte-identik dengan file starter kit di path yang sama dihitung 0. Semua
yang dijalankan harus ada di repo pada commit yang disubmit — baca kode
dari tempat lain (secret, git history, network, file yang tidak di-ship)
= didiskualifikasi saat review.

**House baseline & syarat hadiah:** baseline = program two-phase 1.0.0
milik make.fun (MIT, turunan cubejs 1.3.2, ada di kit
`baselines/two-phase/`). **Hadiah HANYA bila skor > baseline di set final**
— mengalahkan baseline baru membuat layak dapat tempat; kalah dari baseline
= tetap berperingkat tapi $0. House bot menempati tempatnya sendiri: bila
baseline finis di tempat berbayar, hadiah tempat itu TIDAK diberikan dan
tidak ada entri yang naik menggantikannya. Pemenang 1 akan jadi baseline
run berikutnya.

**Tools publik yang disebutkan eksplisit di RULES:** min2phase
(github.com/cs0x7f/min2phase, ~21 langkah dalam milidetik, makin pendek
makin lama dicari), Cube Explorer (kociemba.org), kociemba (PyPI, ~20
langkah <1 dtk), optimal solver cube20.org (God's number 20 HTM).
Kontes dinilai checker, bukan dibandingkan dengan tools tersebut.

**Isi kit:** `RULES.txt`, `baselines/two-phase/` (cube.mjs 7.887 B,
twophase.mjs 12.808 B, main.ts 1.144 B, LICENSE+NOTICE MIT),
`starter/main.ts` (838 B, entri valid yang menjawab kosong),
`practice/input` + `practice/reference` (10 kubus, manifest: L 16–18,
par 14–16), `program/generator/` (draw.ts, rng.ts xoshiro128**,
subject/cube.mjs + generate.mjs), `program/scorer/` (score.ts + checker/
check.mjs + cube.mjs), `cli/makefun.mjs` (46 MB — mendominasi ukuran kit),
`competition.yaml`, `rules/instance.yaml`, `harness/`.

## 3. Pengukuran lokal — skor baseline & plafon V1

Dijalankan di VM ini (Node v24.22.1; grader pakai Node 22 — algoritma
berbasis hitungan node, jadi panjang solusi deterministik), memakai
**scorer resmi dari kit** pada practice set. Semua angka di bawah ini
terukur, bukan estimasi.

| Varian | Rata-rata langkah | Skor practice (/1.000.000) | Waktu 10 kubus |
|---|---|---|---|
| Baseline house (first ≤22) | 21,8 (21,22,22,22,22,22,22,22,22,21) | **564.967** | 1,9 dtk |
| Naif: `first:false`, cap 200k node/kubus | 4 kubus TAK TERJAWAB (0 langkah) | **359.940** | 1,7 dtk |
| V1: iterative-shortening, cap 3 jt node | 20,2 (16,21,22,21,19,20,21,19,22,21) | **634.497** | 3,2 dtk |
| V1: iterative-shortening, cap 10 jt node | 19,9 (16,21,20,21,19,20,20,19,20,21) | **653.831** | 7,2 dtk |

Penjelasan V1: solver yang sama dengan baseline, tapi setelah mendapat
solusi pertama (≤22), coba lagi dengan `maxLength` = panjang−1, −2, …
(masing-masing `first:true`, cap node tetap) sampai gagal. Kuncinya:
`first:false` mentah GAGAL karena anggaran node habis sebelum solusi
pertama ditemukan pada 4 dari 10 kubus — jebakan utama build ini.

Matematika skor (par 15): 22 langkah → ~572; 21 → ~608; 20 → ~650;
19 → ~698; 18 → ~756; 17 → ~823; ≤15 → 1.000. Tiap 1 langkah yang
dihemat di SEMUA 10 kubus ≈ +36 ribu skor. Plafon pendekatan cubejs ini
≈ 650–660 ribu (cap 10 jt node hanya +19 ribu dari cap 3 jt —
diminishing returns). Untuk ≥700 ribu (rata-rata ≤19) butuh solver yang
lebih kuat (pruning lebih baik ala min2phase), bukan sekadar node lebih
banyak.

**Lisensi untuk V2:** min2phase dual GPLv3 + MIT menurut README upstream
(commit 4d183b9ef, 21 Feb 2023) — opsi MIT dapat dipakai dengan mencantumkan
copyright Chen Shuang (sumber: cubeathon.com license page + cuberoot.me;
WWAJIB verifikasi file LICENSE di repo upstream saat build). csTimer
menyertakan port JS-nya — itu sumber praktis untuk V2. Baseline kit
(cubejs) sudah MIT — aman dipakai sebagai fondasi V1.

## 4. Penilaian prospek untuk Brio

**Kesulitan teknis: MENENGAH-TINGGI, tapi jalurnya sudah terbuka.**
Bukan sekadar visual kubus — solver harus BENAR-BENAR menyelesaikan
scramble acak 16–18 langkah dalam ≤60 dtk untuk 10 kubus, deterministik,
tanpa network. Namun: algoritma two-phase Kociemba sudah disediakan
lengkap + MIT di kit, dan V1 hanya butuh wrapper iterative-shortening
di atasnya (terbukti +89 ribu di atas baseline). V2 (port min2phase JS)
adalah proyek algoritma 1–2 hari, bukan riset dari nol.

**Estimasi waktu:** V1 ≈ 3–5 jam (repo + wrapper + QC + submit +
verifikasi skor practice live). V2 ≈ 1–2 hari (port + tuning pruning
+ QC ketat). Deadline 2 Des 19:00 WIB — V1 muat longgar; V2 mepet tapi
mungkin bila mulai 30 Nov.

**Peluang menang:** submission 0 saat ini, TAPI bounty baru buka
19:00 WIB hari ini — 0 submission sekarang belum berarti field sepi
(orang belum BISA submit). 50 tempat dibayar + syaratnya hanya "kalahkan
baseline" membuat V1 hampir pasti dapat SESUATU bila field tipis
(mis. peringkat 15–32 → $2; 8–14 → $3–4; 5–7 → $5–7). $35 (juara 1)
butuh solver ~750 ribu+ — di luar jangkauan V1.

**Risiko utama:**
1. Set final = kubus BERBEDA (drand round 34470012) — keunggulan +89 ribu
   punya varians ±~30 ribu; bukan jaminan, tapi margin tebal.
2. Pesaing kuat bisa masuk dalam window 3 hari (siapa pun bisa port
   min2phase JS dari csTimer dalam sehari).
3. Jebakan fatal: `first:false` naif (skor < baseline → $0), baca jam →
   nondeterministik → unranked, timeout 60 dtk → skor 0, 1 instance tak
   terjawab → tanpa hadiah, repo >1 MiB → ditolak, kode dari luar repo → DQ.
4. Submit via API belum pernah teruji dengan connector ini (CONNECTOR.md:
   "Submitting an entry is untested") — jangan submit mepet deadline.
5. Nilai harapan V1-only kecil ($1–7 realistis) — ini bounty murah;
   nilainya lebih ke "menang mudah + pembelajaran solver" daripada uang.

## 5. Verdict: GO-BERSYARAT

**GO untuk V1, dengan syarat:**
- (a) Bangun V1 dulu; anggap berhasil HANYA bila skor practice live di
      leaderboard ≥630 ribu (terverifikasi, bukan klaim lokal).
- (b) V2 (port min2phase) HANYA bila setelah V1 tersubmit masih tersisa
      ≥1 hari DAN skor practice V2 ≥700 ribu — bila tidak tercapai dalam
      beberapa jam, pertahankan V1 sebagai entri final.
- (c) Submit AWAL (target 30 Nov), jangan mepet deadline 2 Des 19:00 WIB.

## 6. Rencana build singkat (bila GO)

**Arsitektur V1** — repo publik baru di akun gradza (dibuat SETELAH
29 Nov 19:00 WIB — `repo_created_after_open: true`), isi:
- `cube.mjs` + `twophase.mjs` dari kit baseline (MIT, sertakan LICENSE +
  NOTICE + atribusi cubejs), `main.ts` baru di root.
- `main.ts`: `initTables()` sekali; per kubus baca `/input/<id>/cube.txt`
  → `Cube.fromFacelets`; `solve({maxLength:22, first:true})` simpan
  sebagai best; loop `target = best.length−1` turun ke 18:
  `solve({maxLength:target, first:true, nodes:10_000_000})`, pakai bila
  lebih pendek, berhenti saat gagal; tulis
  `/output/<id>/solution.txt` (buat dir sendiri). Anggaran BERBASIS NODE,
  jangan pernah baca jam. Perkiraan ukuran repo ~25 KB (jauh < 1 MiB →
  unggul di tie-break ukuran).
- **Fitur wajib:** jawab SEMUA 10 instance dalam format benar; deterministik;
  total <60 dtk (terukur 7,2 dtk); tanpa network/env/clock.

**Test yang harus lolos (QC):**
1. Practice set lokal + scorer kit → skor ≥640 ribu (V1 cap 10 jt node:
   terukur 653.831).
2. Determinisme: 2 run → output byte-identik (`diff -r`).
3. Semua 10 `solution.txt` lolos checker (passed=1, 0 unanswered).
4. Waktu <60 dtk dengan margin besar; ukuran repo ≤1 MiB.
5. Verifikasi independen: replay tiap solusi dengan checker kit
   (`scorer/checker/cube.mjs`) — semua kubus solved.
6. Setelah submit: cek skor practice LIVE di leaderboard make.fun;
   bila <630 ribu, investigasi sebelum submit ulang (maks 10/hari,
   20 total — jangan boros).

**Timeline:** buka 29 Nov 19:00 WIB → build V1 29–30 Nov → submit V1
30 Nov → V2 opsional 30 Nov–1 Des → entri final ≤2 Des 19:00 WIB →
hasil final 2–9 Des (fase final s.d. 9 Des 19:10 WIB).
