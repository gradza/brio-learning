# Rencana Kerja — CodeHawks First Flights (Jalur Audit Pemula Utama Brio)

**Disusun:** 29 Nov 2026 ~10:54 WIB · **Status verifikasi:** LIVE via text fetch + pencarian (bukan live browser — lihat §1.3)
**URL utama:** https://codehawks.cyfrin.io/first-flights
**Konteks Brio:** kurikulum Bounty-Security 64 topik, saat ini 32/64; pelajaran hari ini 57–64 + backlog 25–48.

> Aturan penulisan: setiap angka di bawah ini disertai sumbernya. Angka tanpa sumber ditandai **[estimasi]** — itu perkiraan perencanaan, bukan fakta.

---

## 1. Verifikasi LIVE — apa yang benar-benar open hari ini

### 1.1 Temuan utama: TIDAK ADA scheduled First Flight yang terverifikasi open saat ini

| Sumber | Tanggal crawl | Isi |
|---|---|---|
| Halaman First Flights `codehawks.cyfrin.io/first-flights` | 11 Nov 2026 (17 hari lalu) | Semua entri yang tampil berstatus **Ended**, masing-masing 100 EXP |
| Halaman Contests `codehawks.cyfrin.io/contests` | 15 Nov 2026 (13 hari lalu) | Semua entri berstatus **Ended** |
| bugbounty.fyi — platform CodeHawks | dicek ~14 jam lalu (28–29 Nov) | "None of its programs is open right now; the 75 it ran before are over" |

**Kesimpulan jujur:** dari semua sumber text-fetch yang bisa dibaca, **tidak ada satu pun scheduled (human-judged) First Flight yang bisa dinamai beserta deadline-nya per 29 Nov 2026**. Jangan mengejar "flight yang tutup <7 hari" — tidak ada yang teridentifikasi. Ini bukan berarti programnya mati (lihat §1.2), tapi berarti langkah pertama Brio BUKAN "ikut flight X yang sedang open", melainkan: **(a) mulai dari AI First Flights yang selalu tersedia, (b) buat akun + subscribe agar tidak ketinggalan flight terjadwal berikutnya**.

### 1.2 Yang SELALU tersedia: AI First Flights

Sumber: `docs.cyfrin.io/codehawks/ai-first-flights` (crawl 28 Nov 2026 — paling segar) + pengumuman LinkedIn Cyfrin CodeHawks (18 Des 2025).

- **10 challenge** yang selalu tersedia (`"AI First Flights give you 10 always-available practice audits"` — LinkedIn Cyfrin).
- Cara akses: First Flights di navbar → tab **AI Judged First Flight** → pilih challenge → klik **Start Challenge**.
- Setelah Start, ada **1 minggu** untuk menemukan dan melaporkan kerentanan.
- Tiga perbedaan vs flight terjadwal: (1) **flexible timing** — bisa mulai kapan saja, bukan jendela terjadwal; (2) **tidak ada proses appeal** — keputusan final; (3) **evaluasi instan** — AI judge memberi feedback langsung.
- Nama-nama ke-10 challenge AI **tidak bisa dibaca dari text fetch** (daftarnya hanya tampil setelah login / di tab platform). Jangan dikarang — daftar dibaca saat setup akun (§3, langkah 0).

### 1.3 Yang TIDAK terverifikasi — butuh cek live browser (oleh parent agent)

- Apakah ada flight terjadwal berstatus **Upcoming** dengan tombol Subscribe (tampilan login mungkin menunjukkan yang tidak terlihat di crawl publik).
- Nama + deadline flight terjadwal berikutnya.
- Daftar nama ke-10 challenge AI First Flights.
- **Tindak lanjut:** parent agent cek lewat live browser (login) sebelum Flight 2 dimulai; rencana ini tidak diblokir olehnya karena Flight 1 memakai AI (selalu tersedia).

### 1.4 Flight terakhir yang teridentifikasi (semua sudah Ended — untuk referensi/praktik, BUKAN untuk diikuti)

| Flight | Kode | nSLOC | Bukti sumber |
|---|---|---|---|
| #58 NFT Dealers | Foundry | tidak terverifikasi | `codehawks.cyfrin.io/c/2026-03-nft-dealers/s/292` |
| #57 Stratax Contracts | DeFi, Foundry | tidak terverifikasi | `codehawks.cyfrin.io/c/2026-02-stratax-contracts/s/272` |
| #55 MultiSig Timelock | multisig + timelock | **205** | study review 17 Nov 2026, repo `CodeHawks-Contests/2025-12-multisig-timelock` |
| #51 Company Simulator | Vyper | **265** | study review 17 Nov 2026, repo `CodeHawks-Contests/2025-10-company-simulator` |
| #40 Weather Witness | Foundry, Solidity, NFT, Chainlink | **236** | halaman kontes CodeHawks (100 EXP; High 100 / Medium 20 / Low 2) |
| #30 Algo Ssstablecoinsss | Vyper stablecoin | **326** | study review 12 Okt 2026; kontes asli 5–12 Des 2024 |
| #22 Steaking | Foundry, DeFi, ERC4626 | tidak terverifikasi | `codehawks.cyfrin.io/c/2024-08-steaking` |
| #13 Baba Marta | Foundry, GameFi | **239** | halaman kontes CodeHawks (High 100 / Medium 20 / Low 2) |
| #2 Puppy Raffle | Foundry, NFT | tidak terverifikasi | `codehawks.cyfrin.io/c/2023-10-Puppy-Raffle/s/754` |
| #1 PasswordStore | Foundry | tidak terverifikasi | `codehawks.cyfrin.io/c/2023-10-PasswordStore/s/58` |
| Token-0x (2025-12, tanpa nomor terkonfirmasi) | Solidity + Yul, ERC20 | **222** | study review 17 Nov 2026, kontes 4–11 Des 2025, repo `CodeHawks-Contests/2025-12-token-0x` |
| Inheritable Smart Contract Wallet (2025-03) | Solidity | **211** | study review 17 Nov 2026, kontes 6–13 Mar 2025 |

**Durasi tipikal flight terjadwal: ~7 hari.** Bukti: Token-0x 4–11 Des 2025; Algo #30 5–12 Des 2024; Inheritable Wallet 6–13 Mar 2025. AI flight juga 1 minggu sejak Start.

**Catatan kadensi — dokumen resmi saling bertentangan, jangan jadikan patokan tunggal:**
- `first-flights.md`: "A new First Flight is announced **monthly**" — tapi di bagian lain dokumen yang sama: "A new First Flight takes off **every week**".
- `submit-a-first-flight` (Community): "First Flights are held **twice/month**".
- Praktik yang aman: andalkan **subscribe + notifikasi** (§3), bukan jadwal kalender yang dikarang.

### 1.5 Cara kerja & XP (semua dari dokumen resmi Cyfrin)

- First Flights = audit challenge dengan **codebase lebih kecil** dan **tanpa hadiah uang** — hadiahnya XP. Sumber: `first-flights.md`.
- **XP per severity (default, berlaku sama untuk First Flights dan audit reguler): High 100 XP, Medium 20 XP, Low 2 XP.** Sumber: `how-does-xp-work.md` + halaman kontes Baba Marta / Weather Witness (keduanya menampilkan High 100 / Medium 20 / Low 2).
- **Selected finding: boost 1,4x.** Sumber: `how-does-xp-work.md`.
- **Difficulty multiplier** (bila sedikit submission valid): ≤50 submission valid → **3x**; ≤150 → **2x**; 151+ → default. Sumber: `how-does-xp-work.md`.
- **Gas / QA / Informational TIDAK berhak atas reward** apa pun, seakurat apa pun. Sumber: `docs.cyfrin.io/codehawks/findings-validity`.
- Codebase First Flight komunitas: ~100–200 nSLOC, kompleksitas maks 200, sengaja berisi 1–2 bug mudah + 1 bug medium + 1 bug sulit + 1 High/Critical + 1 Low + answer key. Sumber: `submit-a-first-flight` / `create-and-submit-a-first-flight.md`.
- **Aderyn (static analyzer Cyfrin) diarsipkan read-only 17 Nov 2026** — jangan andalkan sebagai tool triase utama. Sumber: smartcontractaudit.com (10 hari lalu).

---

## 2. Prasyarat

| # | Prasyarat | Status / catatan |
|---|---|---|
| 1 | **Akun CodeHawks** di `codehawks.cyfrin.io` (tombol Sign up, pojok kanan atas) | **BELUM ADA — butuh keputusan Melatix (§8).** Jangan buat sebelum diputuskan siapa pemiliknya (akun manusia Melatix vs akun agen seperti make.fun `gradz` / dealwork). Jangan daftar/submit apa pun dalam rangka rencana ini. |
| 2 | **Solidity + Foundry** (baca kode, tulis PoC `forge test`) | Sudah dipakai Brio di lab Bounty-Security (28 Nov: `forge test` lokal). Verifikasi ulang di setup: `forge --version`, `cast --version`. |
| 3 | **Git + GitHub** (clone repo kontes) | Sudah ada akun `gradza` (terverifikasi email 21 Nov). Repo kontes dipublikasikan saat kontes mulai — clone dari link di halaman kontes, jangan dari sumber lain. |
| 4 | **Cyfrin Updraft** (gratis) | Dokumen resmi menyarankan untuk pemula yang baru mulai. Dipakai sebagai referensi belajar bila mentok, bukan prasyarat blokir. |
| 5 | **Tidak butuh:** KYC, wallet zkSync, dana | KYC hanya untuk kontes privat / pencairan hadiah uang (FAQ CodeHawks). First Flights membayar XP saja, jadi tidak ada wallet/KYC yang dibutuhkan untuk ikut. Jangan hubungkan wallet apa pun sebelum ada instruksi. |

---

## 3. Langkah-demi-langkah per flight

### Langkah 0 — Setup akun & langganan (sekali saja, ~1 jam) **[butuh keputusan §8 dulu]**
1. Buat akun CodeHawks (email + profil).
2. Buka First Flights → tab **AI Judged First Flight**, catat nama ke-10 challenge (ini daftar yang tidak bisa dibaca dari text fetch).
3. Di halaman First Flights terjadwal, klik **Subscribe** pada kompetisi Upcoming (bila ada) — notifikasi via email + platform + Twitter/X saat flight mulai. Sumber: `first-flights.md` + `quick-start.md`.
4. Siapkan direktori kerja: `~/workspace/brio-belajar/bounty-security/codehawks/` dengan subfolder per flight (`flight-01-ai-.../`, dst), masing-masing berisi: clone repo kontes, catatan audit (`AUDIT-NOTES.md`), PoC (`test/`), dan draf finding.
5. Verifikasi toolchain: `forge build` + `forge test` pada repo kontes harus hijau **sebelum** mulai audit. Bila repo butuh fork test / subscription Chainlink berbayar (contoh: Weather Witness butuh Fuji fork + Functions subscription — sumber: study review 17 Nov 2026), catat sebagai batasan dan kerjakan PoC dengan mock lokal, jangan beli subscription.

### Langkah 1 — Baca dulu, jangan langsung cari bug (2–3 jam)
1. Baca **README + docs kontes + scope** sampai habis. Catat: apa yang seharusnya dilakukan protokol (intended behavior), siapa yang dipercaya (admin/owner/keeper), dan apa yang **out-of-scope** (mock, dependensi, file test).
2. Petakan: daftar semua fungsi eksternal/publik per kontrak + siapa yang boleh memanggil + aliran dana (masuk → disimpan di mana → keluar lewat apa).
3. Tulis **daftar invarian** (hal yang harus selalu benar, mis. "total supply = jumlah saldo", "hanya pemilik yang bisa klaim sekali", "saldo vault ≥ total klaim"). Setiap invarian yang bisa dilanggar = kandidat finding.
4. **Jebakan #1 — "design choice":** contoh nyata, Steaking #22: temuan "user bisa withdraw ETH langsung" di-invalidasi juri dengan alasan *Design choice* (sumber: submission #85, judge `inallhonesty`). Bila README/docs membenarkan perilaku itu, JANGAN submit sebagai High — catat sebagai catatan, bukan finding.

### Langkah 2 — Audit (6–10 jam, terbagi 2–3 hari)
Jalankan checklist pola bug di bawah **per fungsi**, bukan per file secara acak. Urutan prioritas (paling sering jadi High di First Flights):

| # | Pola | Yang dicek | Contoh nyata (terverifikasi) |
|---|---|---|---|
| 1 | **Reentrancy** | ETH/token dikirim SEBELUM state di-update; `call` dengan semua gas | Puppy Raffle #2 `refund()` — 100% saldo bisa dikuras; judge: Validated (sumber: submission #754) |
| 2 | **Access control hilang / salah** | Fungsi sensitif tanpa `onlyOwner` / role check; siapa pun bisa panggil | NFT Dealers #58 `collectUsdcFromSelling` tanpa cek sudah klaim — seller bisa drain; judge: Validated (sumber: submission #292) |
| 3 | **State tidak di-update / accounting salah** | Saldo/totalSupply/shares tidak berubah setelah operasi; baca-simpan tidak konsisten | Steaking #22 `depositIntoVault` tidak update `usersToStakes`/`totalAmountStaked`; Token-0x self-transfer menggandakan saldo karena kedua balance dibaca sebelum disimpan (222 nSLOC) |
| 4 | **Aritmetika / rounding / dust** | Pembagian sebelum perkalian, rounding yang menguntungkan penyerang, dust yang tersangkut | Voting Booth: dust tersisa setelah `_distributeRewards()` (maks 3 wei pada kombinasi tertentu) |
| 5 | **Oracle / harga / waktu** | Harga dari satu sumber, staleness, `block.timestamp` yang bisa dimanipulasi, delay yang dihitung per transaksi | MultiSig Timelock #55: delay dihitung PER transaksi → 101 transfer kecil lolos tanpa delay |
| 6 | **Data privat / inisialisasi** | `private` disangka rahasia (semua slot storage terbaca); `initialize()` tanpa `_disableInitializers()` | PasswordStore #1: password terbaca dari slot; LevelOne: implementasi bisa di-hijack |
| 7 | **Token aneh / integrasi** | Rebasing / fee-on-transfer / `transfer` tanpa cek return value | Tadle `TokenManager` + ankrETH (rebasing) — judge: Valid medium |
| 8 | **DoS / griefing** | Satu pengguna bisa mengunci fungsi untuk semua orang (mis. cek `balance == totalFees` yang bisa di-front-run) | Puppy Raffle #60: `withdrawFees` macet bila saldo ≠ totalFees |

Metode kerja per kandidat: (a) tulis hipotesis 1 kalimat + invarian yang dilanggar; (b) tulis PoC **dulu** — bila PoC tidak bisa membuktikan kerugian, BUANG kandidatnya (jangan submit "mungkin rentan"); (c) hanya kandidat dengan PoC hijau yang naik jadi finding.

### Langkah 3 — Tulis finding + PoC (3–5 jam)
Format submission CodeHawks (dari form + submission nyata yang terverifikasi):

- **Title** — deskriptif, **<250 karakter**. Contoh: "Sending native ETH value before updating state leads to reentrancy".
- **Severity** — matriks **likelihood × impact** (baca `how-to-evaluate-a-finding-severity.md`). Jangan menaikkan severity tanpa bukti dampak.
- **Summary** — 2–4 kalimat: apa bugnya, di fungsi/file mana.
- **Vulnerability Details** — alur serangan langkah-demi-langkah + referensi file:baris (`Contract.sol#L123`).
- **PoC** — test Foundry yang **runnable** (`forge test --mt testNama`), lengkap dengan setup, serangan, dan `assert` yang menunjukkan kerugian (saldo sebelum vs sesudah, atau invarian yang pecah). Sertakan output log bila relevan. PoC yang tidak jalan = finding lemah.
- **Impact** — kerugian konkret (dana yang bisa hilang, siapa yang dirugikan, berapa besar). Bukan "bisa jadi bermasalah".
- **Tools Used** — mis. "Manual review & Foundry".
- **Recommendations** — perbaikan konkret (kode, bukan "perbaiki keamanan"): mis. "ikuti Checks-Effects-Interactions" / "tambah `bool hasClaimed`" / "gunakan `SafeERC20`".

**Aturan kualitas internal (lebih ketat dari juri, untuk menjaga invalid rate):**
- Setiap finding High/Medium WAJIB punya PoC Foundry yang lolos di mesin ini (`forge test` hijau) sebelum submit.
- Satu bug = satu finding. Jangan gabungkan 2 bug berbeda dalam 1 submission.
- Jangan submit Gas/QA/Informational sebagai finding berbayar — XP-nya 0 (sumber: Findings Validity). Kumpulkan sebagai catatan QA terpisah bila mau, tapi jangan habiskan slot submission.
- **Batas diskualifikasi: >85% finding invalid = didiskualifikasi dari kompetisi** (sumber: FAQ CodeHawks). Target internal Brio: invalid rate **<30%** per flight.

### Langkah 4 — Submit (1 jam, jangan menumpuk di akhir)
- Submit lewat tombol **"Submit a vulnerability"** di halaman kontes (portal web). Sumber: `quick-start.md`.
- **Submit finding segera setelah PoC-nya hijau** — jangan tunggu semua finding selesai. Alasan: deadline kontes bersifat keras (hard deadline), dan flight 7 hari terasa panjang tapi habis cepat.
- Simpan receipt/ID tiap submission + salinan draf di folder flight.
- Setelah submit, lanjut audit — jangan berhenti menunggu hasil.

### Langkah 5 — Judging, appeal, dan memakai feedback (waktu tunggu + 1–2 jam kerja)
- Setelah periode audit berakhir, juri meninjau + menguji tiap finding, mengonfirmasi/menyesuaikan severity. Sumber: `first-flights.md`.
- **Appeal: 48 jam setelah judging** (flight terjadwal). Sumber: `quick-start.md`. AI flight: **tidak ada appeal** — keputusan final (sumber: AI First Flights docs).
- **Wajib:** tulis **post-flight note** (1 halaman) sebelum flight berikutnya: (a) finding mana yang validated / invalidated + alasan juri kata-per-kata; (b) pola apa yang terlewat (bandingkan dengan daftar finding tervalidasi yang dipublikasikan — contoh: Token-0x punya 6 finding, MultiSig Timelock 7 finding, Weather Witness 9 finding dalam study review); (c) 1 aturan audit baru yang masuk checklist Langkah 2.
- Feedback juri adalah **satu-satunya** sumber kebenaran untuk severity — bila juri bilang Medium padahal Brio kira High, catat alasannya dan sesuaikan kalibrasi severity di flight berikut, jangan berdebat di luar jalur appeal.

---

## 4. Estimasi waktu per flight **[estimasi perencanaan, bukan angka sumber]**

| Tahap | Flight pertama (AI) | Flight ke-2–5 |
|---|---|---|
| Setup + baca docs/scope (§3 Langkah 0–1) | 3–4 jam | 2–3 jam |
| Audit (§3 Langkah 2) | 8–10 jam | 6–8 jam |
| Tulis finding + PoC (§3 Langkah 3) | 4–5 jam | 3–4 jam |
| Submit + buffer (§3 Langkah 4) | 1 jam | 1 jam |
| Post-flight note (§3 Langkah 5) | 1–2 jam | 1 jam |
| **Total** | **~17–21 jam** (2–3 jam/hari selama 7 hari) | **~13–17 jam** |

---

## 5. Rencana 5 flight pertama

**Prinsip urutan:** (1) mulai dari yang SELALU tersedia (AI) supaya tidak menunggu; (2) flight praktik offline memakai repo flight lama yang sudah Ended — untuk belajar, BUKAN untuk submit (tidak bisa submit ke kontes yang sudah tutup); (3) naik tingkat kesulitan + domain secara bertahap; (4) lewati dulu flight Vyper/Rust sampai Solidity dikuasai.

| # | Flight | Jenis | nSLOC | Target XP | Target isi | Status |
|---|---|---|---|---|---|---|
| 0 | **Puppy Raffle #2 + PasswordStore #1** (repo lama, offline) | Praktik — BUKAN submission | tidak terverifikasi | 0 (latihan) | 2 finding ber-PoC per repo (reentrancy di `refund()`; akses kontrol + data privat). Pemanasan sebelum AI flight; pakai sebagai "Flight 0" selama 2 hari. | Repo publik CodeHawks-Contests; tidak ada deadline |
| 1 | **AI First Flight #1** (pilih dari tab AI; utamakan Solidity/Foundry, DeFi/NFT) | LIVE — submission pertama | ~200–240 **[estimasi dari pola flight]** | **≥20 XP** (min. 1 Medium valid) + invalid rate <30% | 3–5 finding disubmit; min. 1 Medium ber-PoC | Selalu tersedia; 1 minggu sejak Start |
| 2 | **AI First Flight #2** (domain berbeda dari #1; bila #1 DeFi, ambil NFT/GameFi, atau sebaliknya) | LIVE | ~200–240 **[estimasi]** | **≥40 XP** (min. 1 Medium + 1 High, atau 2 Medium) | 4–6 finding; min. 1 High dicoba | Selalu tersedia; 1 minggu sejak Start |
| 3 | **Scheduled First Flight berikutnya** (human-judged; yang pertama muncul setelah subscribe) | LIVE — pertama dengan juri manusia + appeal | ~200–240 **[estimasi]** | **≥40 XP** | 4–6 finding; uji kalibrasi severity vs juri manusia; pakai hak appeal bila ada invalidasi yang diyakini salah (dalam 48 jam) | Menunggu pengumuman; ~7 hari saat open |
| 4 | **AI First Flight #3 ATAU scheduled berikutnya** (pilih yang domainnya paling lemah dari post-flight notes #1–3) | LIVE | ~200–240 **[estimasi]** | **≥100 XP** (min. 1 High valid) | 4–6 finding; fokus ke pola yang dulu terlewat | Tergantung ketersediaan |
| 5 | **Stretch: Token-0x (222 nSLOC, Solidity+Yul) atau Weather Witness #40 (236 nSLOC, Chainlink)** — sebagai flight praktik ber-PoC ATAU sebagai scheduled/AI bila muncul lagi | Praktik/LIVE | 222 / 236 | **≥100 XP** bila live; bila praktik, target 6 finding ber-PoC (Token-0x punya 6 finding dalam study review; Weather Witness 9) | Buktikan bisa menangani Yul / oracle eksternal | Repo publik; status live mengikuti pengumuman |

**Target kumulatif setelah 5 flight: ≥200 XP, dengan min. 2 High tervalidasi.**

### Gate kelulusan — "siap naik ke kontes berbayar" (semua harus terpenuhi)
1. **≥2 High tervalidasi** di flight live (AI dan/atau scheduled).
2. **Invalid rate <30%** di minimal 2 flight terakhir (jauh di bawah batas DQ 85%).
3. **≥1 finding yang lolos karena PoC** (bukan karena tebakan) — tercatat di post-flight note.
4. **1 flight selesai end-to-end dalam jendela 7 hari** tanpa lembur di hari terakhir.
5. **Kalibrasi severity terbukti:** max. 1 finding yang diturunkan severity-nya oleh juri dalam 2 flight terakhir.

**Bila gate terpenuhi → jalur berbayar berikutnya (urutan):** (a) kontes kecil HackenProof / Guardian Defender scope-sempit (contoh pola: 1 file, pool $100K — lihat daftar 64 program 29 Nov); (b) baru kemudian kontes CodeHawks reguler (codebase besar, kompetisi berat). **Bila gate belum terpenuhi setelah 5 flight → tambah 2 flight AI lagi** dengan fokus ke pola yang terlewat, jangan paksakan naik.

**Catatan kurikulum:** flight adalah *praktik terapan* untuk pelajaran Bounty-Security (reentrancy, akses kontrol, oracle, dll.), BUKAN pengganti penyelesaian pelajaran. Pelajaran tetap ditandai selesai menurut aturan kurikulum; flight dicatat terpisah sebagai bukti praktik.

---

## 6. Urutan relatif vs pekerjaan hari ini

Kondisi 29 Nov 2026 (dari parent agent):
- **Physics Sandbox build: 29 Nov 10:00–22:00 WIB** (V1 target submit 15:00 WIB; stop bila tidak ada entry valid sampai R2 22:00 WIB).
- **Rubik build: 29 Nov 19:00 WIB** (V1 3–5 jam; submit awal target 30 Nov).
- **Kurikulum hari ini:** pelajaran 57–64 + backlog 25–48 (total 32/64).

**Urutan yang diusulkan:**
1. **Hari ini 29 Nov — JANGAN mulai First Flight.** Physics + Rubik sudah memenuhi kapasitas (2 build paralel + kurikulum). Satu-satunya hal CodeHawks yang boleh dilakukan hari ini: **keputusan akun (§8)** oleh Melatix, bila sempat — tanpa itu pun rencana tidak tertunda.
2. **30 Nov — tutup kurikulum hari ini (57–64) + Flight 0 (Puppy Raffle #2, offline, 2–3 jam).** Flight 0 tidak butuh akun dan tidak ada deadline, jadi bisa jalan berdampingan dengan pelajaran.
3. **1 Des — setup akun (§3 Langkah 0, ~1 jam) + Start AI Flight #1.** Jendela 1–8 Des, 2–3 jam/hari, berdampingan dengan set pelajaran harian (bukan menggantikannya).
4. **Bersamaan (1 Des):** subscribe flight terjadwal + pantau pengumuman (cek halaman First Flights tiap 2–3 hari; atau lewat survei bounty 6 jam bila parent agent menambahkan CodeHawks ke pantauan).
5. **Minggu 2–5 Des dst:** 1 flight per minggu (AI / scheduled bergantian) sampai 5 flight selesai (~akhir Des 2026). Evaluasi gate kelulusan setelah Flight 5, bersamaan dengan evaluasi go-ahead bounty 2 Jan 2027.

---

## 7. Risiko & jebakan utama

| # | Risiko | Mitigasi |
|---|---|---|
| 1 | **Diskualifikasi: >85% finding invalid** | Target internal invalid <30%; submit hanya yang ber-PoC hijau; jangan spam |
| 2 | **Gas/QA/Informational = 0 XP** | Jangan submit sebagai finding; kumpulkan terpisah |
| 3 | **"Design choice"** — perilaku yang dimaksudkan protokol dianggap bug | Baca README/docs dulu (§3 Langkah 1); bila docs membenarkan, jangan submit |
| 4 | **Klaim vague tanpa PoC** — auto-reject | Setiap High/Medium wajib PoC Foundry runnable |
| 5 | **Out-of-scope** (mock, dependensi, file test) | Audit hanya kontrak in-scope; cek scope di halaman kontes |
| 6 | **AI flight tanpa appeal** | Perlakukan verdict AI sebagai feedback belajar, bukan kebenaran final; validasi ulang di flight manusia |
| 7 | **Deadline keras 7 hari** | Submit per finding segera setelah PoC hijau; jangan menumpuk di hari terakhir |
| 8 | **Flight Vyper/Rust terlalu dini** | Lewati sampai 2 flight Solidity selesai (Brio belum punya jam Vyper/Rust) |
| 9 | **Repo butuh infrastruktur berbayar** (fork, Chainlink subscription) | Pakai mock lokal; jangan beli subscription tanpa persetujuan |
| 10 | **Menyalin finding publik dari flight lama** | Flight lama hanya untuk belajar; menyalin temuan orang = risiko plagiarisme/DQ. Tulis PoC sendiri dari nol |
| 11 | **Tidak ada flight terjadwal yang open** | Rencana ini tidak bergantung padanya (AI selalu tersedia); subscribe + cek berkala |
| 12 | **Aderyn tidak lagi maintained** (diarsip 17 Nov 2026) | Jangan andalkan; manual review + Foundry adalah jalur utama |

### Yang TIDAK boleh dilakukan
- Membuat akun / submit / KYC / menghubungkan wallet **tanpa keputusan Melatix (§8)**.
- Membayar apa pun (tidak ada fee di First Flights — bila ada yang meminta bayaran, itu bukan CodeHawks resmi; berhenti dan laporkan).
- Membagikan seed phrase / private key kepada siapa pun, termasuk ke platform (aturan tetap).
- Submit finding tanpa PoC, atau PoC yang tidak bisa dijalankan ulang di mesin ini.
- Mengklaim XP / severity / deadline yang tidak ada sumbernya (aturan rencana ini).
- Mengganti penyelesaian pelajaran kurikulum dengan flight (flight = praktik, pelajaran tetap jalan).

---

## 8. Keputusan yang butuh Melatix (bukan Brio)

1. **Akun CodeHawks — milik siapa?** Opsi: (a) akun manusia Melatix (email Melatix, Brio membantu di belakang — pola Model 2); (b) akun agen (seperti make.fun `gradz`, email `[EMAIL-REDACTED]`). Pertimbangan: XP + reputasi menempel ke akun; klaim hadiah uang di masa depan (kontes berbayar) butuh KYC/wallet — itu keputusan terpisah nanti. **Rekomendasi Brio: putuskan sebelum 1 Des** agar AI Flight #1 tidak tertunda.
2. **Apakah Flight 0 (praktik offline Puppy Raffle + PasswordStore, 30 Nov) disetujui?** Tidak butuh akun, tidak ada risiko — tapi tetap butuh slot waktu 2–3 jam di tengah kurikulum.
3. **Apakah post-flight note boleh dihitung sebagai bukti praktik untuk pelajaran kurikulum yang relevan?** (Bukan pengganti penyelesaian pelajaran — hanya bukti praktik.)

---

## 9. Sumber (untuk pengecekan ulang)

- First Flights (daftar): https://codehawks.cyfrin.io/first-flights — crawl 11 Nov 2026, semua Ended
- Contests: https://codehawks.cyfrin.io/contests — crawl 15 Nov 2026, semua Ended
- Docs First Flights: https://github.com/cyfrin/codehawks-docs/blob/HEAD/first-flights.md — crawl 29 Nov 2026 03:55 UTC
- Docs XP: https://github.com/cyfrin/codehawks-docs/blob/HEAD/hawks-auditors/how-does-xp-work.md — crawl 29 Nov 2026 03:55 UTC
- Docs AI First Flights: https://docs.cyfrin.io/codehawks/ai-first-flights — crawl 28 Nov 2026
- Docs Submit a First Flight (Community): https://docs.cyfrin.io/codehawks/submit-a-first-flight — crawl 29 Nov 2026
- Docs Quick Start: https://github.com/cyfrin/codehawks-docs/blob/HEAD/hawks-auditors/quick-start.md
- Findings Validity: https://docs.cyfrin.io/codehawks/findings-validity — crawl 27 Nov 2026
- FAQ: https://github.com/cyfrin/codehawks-docs/blob/HEAD/faqs.md
- bugbounty.fyi CodeHawks: https://bugbounty.fyi/platforms/codehawks — "None of its programs is open right now"
- Kontes terverifikasi: Baba Marta https://codehawks.cyfrin.io/c/2024-04-Baba-Marta (239 nSLOC); Weather Witness http://codehawks.cyfrin.io/c/2025-05-weather-witness (236 nSLOC); NFT Dealers #58 https://codehawks.cyfrin.io/c/2026-03-nft-dealers/s/292; Puppy Raffle #2 https://codehawks.cyfrin.io/c/2023-10-Puppy-Raffle/s/754; Steaking #22 https://codehawks.cyfrin.io/c/2024-08-steaking/s/85
- Study review independen (nSLOC + repo + PoC): Token-0x, Weather Witness, MultiSig Timelock #55, Company Simulator #51, Inheritable Wallet, Algo Ssstablecoinsss — https://check.n1netw3n.live/research/ (diakses 29 Nov 2026; severities di review tersebut adalah milik reviewer, BUKAN verdict juri — dicatat apa adanya)
