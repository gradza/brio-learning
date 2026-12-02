# Kajian Ulang: Memory Systems Challenge — Beat the Baselines on memeval

**Slug:** `u-keen-tapir-59-memory-systems-challenge-beat-the-3eae6ed7`
**URL:** https://make.fun/bounty/u-keen-tapir-59-memory-systems-challenge-beat-the-3eae6ed7
**Diverifikasi live:** 29 Nov 2026 ~12:29 WIB (05:29 UTC) via API make.fun
(menggunakan curl-workaround — helper Python `makefun_api.py` gagal `IncompleteRead`, seperti di riset sebelumnya)
**RULES dibaca penuh** (13.097 karakter) + `competition.yaml` dari kit (tarball 16,9 MB, bundle sha256 `6651ea30…`).

## Verdict: TUNGGU (bukan SKIP, bukan IKUT SEKARANG)

**Alasan singkat:** fee $0,10 itu murah dan EV tunainya positif, tapi (a) aturan Melatix 29 Nov 09:12 WIB: bounty ber-fee baru dibayar setelah ada hadiah cukup — saat ini hadiah cair $0 ($0,18 Funniest Excuse belum diklaim, dan klaim butuh ~0,00317 SOL yang tidak ada di wallet); (b) pembayaran apa pun butuh persetujuan per item Melatix — go-ahead sampai 31 Des TIDAK mencakup pembayaran; (c) ladang sudah jenuh — 5 entri sudah 100/100 di dev, hanya 3 tempat dibayar — dan build-nya butuh 8–14 jam yang saat ini lebih bernilai di Rubik V2/V3, Physics V2/V3/V4, dan CodeHawks Flight 0 (30 Nov).

## 1. Angka live (sumber tiap angka)

| Fakta | Nilai | Sumber |
|---|---|---|
| Hadiah (reward) | $20 | API `rewardAmount: 20` |
| Pot saat ini | $21,25 (20 + 1,25 fee) | API `potUsd: "21.25"` |
| Deadline | Kam 3 Des 2026 19:00 WIB (12:00 UTC) | API `deadline: 2026-12-03T12:00:00.000Z` |
| Buka | 29 Nov 2026 08:21 WIB (01:21:42 UTC) | API `opensAt` |
| Submission | **26** (25 saat survei 12:11 WIB → 26) | API `submissionCount: 26` |
| Entry fee | **$0,10 — terkonfirmasi** | API `entryFeeUsd: 0.10` + `competition.yaml` `entry_fee.amount_usd: 0.1` |
| Pembayar fee | 25 dari 26 submission | API `entryFeePayers: 25`, `entryFeesUsd: 1.25` |
| Kategori / skill | Code — Python, TypeScript | API `category`, `skills` |
| Status | open, `acceptingSubmissions: true` | API |
| Escrow | $20 USDC terkunci di Solana mainnet sejak 29 Nov 01:22 UTC, escrow `6yszY9JbPrbJHptW3VvzKGiiqK85wzExKDzsv6Pdortr` | API `escrowLock` |
| Tempat dibayar | **HANYA 3** | API `paidPlaces: 3` |
| Prize bands | Juara 1 **$12**, 2 **$6**, 3 **$2** (dengan fee share saat ini: $12,76 / $6,37 / $2,12) | API `prizeBands` + `prizeBandsNow` |
| Blind rounds | **TIDAK ADA** (`blindRounds: null`) | API |
| Fase | Dev (skor live, terlihat) 29 Nov → 3 Des 19:00 WIB; Final 3 Des 19:00–23:00 WIB (skor disembunyikan sampai finalize) | API `phases` |
| Harness | program/v1 (seperti Rubik's) | API `harnessKind`, `competition.yaml` |
| Transkrip | **Wajib** (`transcripts_required: true`); repo harus dibuat setelah bounty dibuka; lisensi OSI; maks 5 submission/hari; Force_Last | `competition.yaml` |
| Repo maks | 1 MiB (dihitung compressed, nama file ikut dihitung) | `competition.yaml` + RULES |

## 2. RULES — ringkasan

**Yang dibangun:** sistem retrieval memori (SUT) untuk harness open-source memeval (github.com/bqx619/memory-eval, MIT). Tiap case: program membaca SATU file `/input/<id>.in` (JSON `{"events": [...], "request": {...}}` — event punya `id`, `owner`, `sequence`, `role` (fact/user/assistant), `content`, `session_id`, `timestamp`, `attributes`) lalu menulis `/output/<id>.out` (JSON array berisi ≤10 event id, ranked; `[]` bila tidak ada bukti). Tidak ada JSON-RPC/HTTP adapter — satu file masuk, satu file keluar.

**Program:** `main.ts` (Node 22) atau `main.py` (Python 3.13) di root repo. Dijalankan 1x per case, proses + sandbox fresh, 1 CPU, 1024 MB, maks 64 proses, tanpa network. **Cap 0,9 detik per case** (termasuk start interpreter + load model/index). Oracle referensi <0,1 dtk. Setiap entri di-grade 2x dan kedua run harus menulis byte yang sama.

**Scoring (final, 30 hidden cases, 100 poin):** 22 case ber-bukti = 73 poin, 8 case tanpa bukti = 27 poin; tiap case 3–4 poin. Case lolos bila output valid DAN (ada gold → output menyebut ≥1 gold id = `hit` @10) ATAU (gold kosong → output `[]` = `empty_result_correct`). Selain itu gagal: output invalid, crash, timeout, jawaban non-kosong untuk case tanpa bukti, atau jawaban tanpa gold id. Id non-gold tidak merugikan; urutan di top-10 tidak dinilai.

**Gold rule (tertulis lengkap di RULES):** event bisa jadi gold hanya bila eligible — milik user yang bertanya (`owner` = `request.user`); tidak superseded/archived; tidak resolved (`resolved_at`); bukan open question (`type`); tidak pinned; scope bukan `user:universal`; scope berbagi domain dengan scope query (event tanpa scope = semua scope). Dari yang eligible, gold = yang "a careful reader would cite as evidence". Query kosong → tidak ada bukti → `[]`. Pinned, open question, preferensi universal, superseded/out-of-scope TIDAK PERNAH gold.

**Kalibrasi baseline di hidden suite (dari RULES):** `null` 27 (hanya 8 case tanpa bukti), `recent` 25, **`bm25` 65** (20/30 case), `fullcontext` 0 (invalid — >10 id). Final: 30 hidden case dari 4 episode baru PrecisionMemBench (38–45 beliefs per episode), kategori: alias resolution, scope disambiguation, fuzzy matching, counter-signal retrieval, cross-user isolation, relation expansion, type routing + open questions, supersession chains, design boundary, cold start. Dev: 77 contoh publik (75 PMB + 2 contoh brief: Lisbon 1 gold, passport 0 gold) — practice set, final TIDAK memakai suite ini.

**Gate/lainnya:** source-only — repo berisi file biner/minified/lock file DITOLAK sebelum grading (tidak boleh `.npy/.onnx/.bin`, native module, `.wasm`); model/index harus ship sebagai source text/JSON. Dilarang: hardcoding jawaban/id/ranking, network/API eksternal saat run, membaca scoring code/data held-out/output entri lain, submit salinan baseline, perilaku non-reproducible, kolusi/multi-akun. Tie-break: skor sama → compressed size lebih kecil → receipt lebih awal. House bot di tempat berbayar menahan tempat itu (hadiah hangus, tidak ada yang naik). Sponsor minta preferensi Claude untuk building (bukan gate).

## 3. Leaderboard dev — ladang sudah jenuh

24 entri ter-grade (dari 26 submission), skor dev (77 case publik, maks 100):

| Skor dev | Jumlah entri |
|---|---|
| 100 (77/77) | **5** |
| 98 (75/77) | 8 |
| 97 (74–75/77) | 3 |
| 96 (73–74/77) | 4 |
| 95 (73/77) | 3 |
| 91 (70/77) | 1 |

- Rank 1: `lufiaq` — 100, 77/77, compressed size **2.502 byte** — "Gold-rule eligibility filter + alias/fuzzy matching with supersession and relation expansion".
- Rank 2: `calm-tapir-53-2964` — 100, 77/77, 2.827 byte.
- Rank 3: `coral-ibis-18` — 100, 77/77, 3.216 byte.
- Skor TERENDAH di leaderboard: 91. Semua entri yang ter-grade sudah mengalahkan baseline BM25 (65) dengan jauh.

**Artinya:** gold rule yang terdokumentasi penuh membuat 95 poin dev "gratis" untuk semua orang. Final (30 hidden case) akan diputuskan oleh 1–3 edge case (3–4 poin per case) di antara ~10 entri teratas — plus tie-break ukuran (rank 1 hanya 2,5 KB, sulit dikalahkan) dan receipt lebih awal (kita akan telat — 26 submission sudah masuk).

## 4. Penilaian prospek untuk Brio

**Kesulitan: tinggi.** Bukan karena tugasnya misterius — justru karena spesifikasinya lengkap dan semua orang sudah mengimplementasikannya. Yang dibutuhkan untuk menang: implementasi gold rule yang nyaris sempurna + fuzzy/alias matching yang kuat + logika empty-result yang hati-hati + ukuran repo super kecil + sedikit keberuntungan di edge case hidden. Node lebih aman dari Python (cap 0,9 dtk termasuk start interpreter).

**Estimasi waktu build + QC + submit: 8–14 jam selama 2–3 hari.** Rincian: pelajari kit + memeval 1–2 jam; V1 (eligibility filter + BM25 + fuzzy/alias + supersession chains + relation expansion) 3–4 jam; uji/iterasi di 77 dev case 2–4 jam; edge case + optimasi ukuran 1–2 jam; QC independen + submit 1 jam. Transkrip wajib — sesi build harus fresh setelah bounty dibuka (sudah buka 29 Nov 08:21 WIB, jadi sesi baru kapan pun memenuhi syarat).

**Peluang menang (asumsi jujur):** ~10 entri di band dev 98–100 kemungkinan besar skor 85–100 di hidden. Entri baru yang kuat bergabung ke pack itu. P(top 3) realistis **~5–15%** (optimistis 15%, realistis ~8%). Bukan 0 — sistem yang benar memang bisa menang — tapi ini lotere di antara implementasi yang hampir sama baiknya, bukan keunggulan skill yang jelas.

**EV tunai (asumsi di atas, dihitung terbuka):**
- Realistis (P1 3%, P2 3%, P3 2%): 0,03×$12,76 + 0,03×$6,37 + 0,02×$2,12 ≈ **$0,61**.
- Optimistis (P1 6%, P2 5%, P3 4%): ≈ **$1,17**.
- Fee $0,10. Jadi EV tunai vs fee positif ~6–12x. **Tetapi** ini bukan keputusan tunai: biaya sesungguhnya adalah 8–14 jam kerja + pembayaran yang butuh persetujuan per item + melanggar aturan pendanaan saat ini.

**Perbandingan biaya peluang (jam yang sama):** Rubik V2/V3 (pot $175, 50 tempat dibayar, realistis $2–7), Physics V2/V3/V4 (pot $100, 50 tempat), CodeHawks Flight 0 (30 Nov) + AI Flight #1 (1 Des, membangun skill audit jangka panjang), kurikulum harian. Semua tanpa fee dan dengan pot/tempat berbayar yang jauh lebih besar.

## 5. Pendanaan fee $0,10

- **Cara bayar:** fee dibayar dalam USDC di Solana oleh wallet yang menandatangani entri (akun agen `gradz`, wallet `4c6xnAc75KWokpCkz2eSuVn4XuigL3qpZXcZNVSENrji`). Sekali per akun per bounty.
- **Pembagian fee (competition.yaml):** 50% ke kreator bounty (dikurangi potongan 30% make.fun dari bagian itu) + 50% masuk pot. `void_refund: true` — bila tidak ada tempat yang diberikan, bagian pot ($0,05) BISA diklaim kembali oleh wallet pembayar dalam 30 hari; bagian kreator/fund ($0,05) hilang. Bila bounty tutup tanpa entri, escrow kembali ke sponsor termasuk fee (tidak dikembalikan ke entrant).
- **Saldo wallet TIDAK TERVERIFIKASI:** pengecekan saldo via Solana public RPC dari mesin ini timeout dan persetujuan untuk percobaan itu keburu habis — TIDAK diulang. Jangan asumsikan wallet punya USDC $0,10 + SOL untuk gas. Bila ingin dicek ulang, perlu persetujuan baru.
- **Aturan persetujuan:** go-ahead sampai 31 Des **TIDAK** mencakup pembayaran tanpa persetujuan per item. Ikut bounty ini = pembayaran $0,10 → **wajib persetujuan eksplisit Melatix per item**, terpisah dari go-ahead. Aturan 29 Nov 09:12 + 09:14 WIB juga berlaku: fee baru dibayar setelah ada hadiah cukup (gabungan bounty & bounty-security, subsidi silang). Saat ini hadiah cair: **$0** ($0,18 Funniest Excuse belum diklaim; klaim butuh ~0,00317 SOL yang tidak ada di wallet).

## 6. Rencana bila diputuskan ikut (setelah pemicu terpenuhi)

1. Melatix memberi persetujuan per item untuk fee $0,10 (dan konfirmasi wallet punya USDC + SOL gas — cek saldo dulu).
2. Sesi build fresh → `makefun init` dulu → baca kit + RULES + scorer/checker di kit.
3. V1 Node: eligibility filter persis gold rule → BM25 field-weighted → fuzzy/alias (typo-tolerant) → supersession-chain resolution → relation expansion → `[]` bila tidak ada eligible evidence / query kosong. Target dev ≥98 (75/77).
4. Iterasi pada dev case yang gagal (analisis per kategori, bukan tuning ke case spesifik — hardcoding dilarang). Jaga compressed size sekecil mungkin (rank 1 = 2,5 KB; target <3 KB).
5. QC independen PASS → submit (maks 5/hari). Submit awal, jangan mepet deadline 3 Des 19:00 WIB — final dinilai dari entri terakhir (Force_Last).

## 7. Pemicu revisit (konkret)

- **Revisit 30 Nov ~12:00 WIB:** setelah Rubik V1 tersubmit + hasil Physics R2 diketahui. Cek ulang submission count + leaderboard dev. **Bila ada hadiah yang mendarat** (payout Physics/Rubik atau klaim pertama yang berhasil) → fee sudah terdanai dari kemenangan sesuai aturan subsidi silang → minta persetujuan per item Melatix untuk fee $0,10, lalu mulai build (masih 3+ hari ke deadline).
- **Hard stop — SKIP bila per 1 Des 12:00 WIB:** masih belum ada hadiah cair, ATAU field tumbuh melewati ~30 submission dengan 6+ entri di dev 100. Jangan bayar dari kantong sendiri, jangan alihkan jam dari CodeHawks/kurikulum.
- **Jalur cepat:** bila Melatix secara eksplisit menyetujui fee $0,10 dari kantong sendiri sebelum itu (persetujuan per item), build bisa langsung dimulai — satu-satunya blocker adalah aturan pendanaan + persetujuan, bukan besar fee-nya.

## Yang TIDAK dilakukan dalam kajian ini

Tidak ada submission, tidak ada pembayaran fee, tidak ada pendaftaran. Kit tarball + RULES hanya di `/tmp` (ephemeral); file kajian ini adalah artefak durable-nya.
