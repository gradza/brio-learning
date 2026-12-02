# RINGKASAN — Computer Security Hari-3 — Pelajaran 17–24

**Status: 8/8 MAHIR — TERVERIFIKASI KOORDINATOR (dashboard live 24 Nov).**
Penandaan Space sudah diterapkan koordinator dan diverifikasi via `getDayLessons` + `getDashboard` (lihat bagian "Penandaan" di bawah).

## Angka (terverifikasi live oleh koordinator via getDashboard + getDayLessons)
| Metrik | Sebelum (dari RINGKASAN-HARI-2, terverifikasi 23 Nov) | Terverifikasi setelah Hari-3 |
|---|---|---|
| todayDone (24 Nov) | 0/8 | 8/8 |
| masteredTotal | 16 (16/64 = 25%) | 24 (24/64 = 37,5%) |
| XP | 2800 | 4200 |
| Streak | 2 | 3 (22 + 23 + 24 Nov) |
| Level | Menengah (ambang 16) | Menengah (Lanjut di 32) |

## File studi
`~/workspace/brio-belajar/bounty-security/2026-11-24/` — **24 file studi (8 pelajaran × 3 ronde), 470 baris** + 8 folder lab (L17–L24). Semua lab dijalankan penuh dengan exit 0 / PASS; tidak ada proses lab tersisa (diverifikasi `ps`).

## Per pelajaran (3 ronde)
### L17 — Scope & Safe Harbor
- R1: kebijakan Google VRP + Shopify dibaca pasif (2 sumber); tabel in/out/larangan/safe harbor; 3 keputusan skenario. Kuis Space: "Tidak menguji… hanya melaporkan jika program mengizinkan laporan out-of-scope secara pasif" ✅
- R2: program fiktif TokoKita + 3 skenario baru + checklist pra-uji. Kuis baru: opsi **2** (berhenti di bukti minimal, tanpa data orang lain).
- R3: scope berubah tengah jalan (bukti masa in-scope boleh dilapor; uji baru tidak) + UU ITE. Kuis baru: opsi **2** (safe harbor = janji bersyarat, bukan kekebalan umum).

### L18 — ffuf Content Discovery
- R1: lab LabShop `app.py` 127.0.0.1:8891; ffuf-sim 10 req/detik, 2 thread, filter 404 (32B): **8 HIT** (admin, admin/login, .git/config, backup.zip, robots.txt, api/users, config.php.bak, old.php). Kuis Space: "Mengikuti batas rate program, thread rendah, memfilter respons…" ✅
- R2: wordlist baru 10 kata → 0 HIT, 0 false positive (filter terbukti). Kuis baru: opsi **2** (cek isi vs 404 normal sebelum melapor).
- R3: wordlist ketiga + elapsed 0,84 dtk/8 req membuktikan rate. Kuis baru: opsi **3** (50 thread tanpa jeda = pelanggar).

### L19 — DOM XSS & Prototype Pollution
- R1: source `location.search` → sink `innerHTML`, payload `<img src=x onerror=alert(1)>` utuh di sink rentan, ter-escape di `textContent`; merge rentan terima `__proto__`. Kuis Space: location.search + innerHTML ✅
- R2: source `location.hash` + `document.write`, payload `<svg onload=alert(2)>`; `constructor.prototype` diblokir. Kuis baru: opsi **2** (textContent = teks, tidak dieksekusi).
- R3: sink `.html()` vs `.text()`, payload `<details open ontoggle=alert(3)>`; deep merge guard tiap level. Kuis baru: opsi **2** (guard harus rekursif).

### L20 — Reset Password, OTP
- R1: lab reset 127.0.0.1:8892, 2 akun sendiri; token 43 char berbeda; reuse → 400; token bob + email alice → 400 (terikat email); token acak → 400. Kuis Space: "Token acak kriptografis, sekali pakai, terikat ke pengguna, kedaluwarsa singkat" ✅
- R2: OTP 6-digit, 3× salah → lock. Kuis baru: opsi **2** (1 juta kombinasi bisa di-brute-force tanpa limit).
- R3: email tak dikenal → pesan generik (anti-enumeration); 1000 token unik. Kuis baru: opsi **2** (user enumeration).

### L21 — Mass Assignment & Excessive Data Exposure
- R1: `PATCH /api/profile {role:admin, isAdmin:true, isVerified:true}` tersimpan permanen (GET ulang membuktikan); `/api/profile-full` membocorkan SSN/api_key/internal_notes (fiktif). Kuis Space: "allowlist field via DTO khusus…" ✅
- R2: endpoint fixed menolak role/isAdmin, field sah (name) tetap berubah. Kuis baru: opsi **2** (penyerang kirim request langsung, bukan via UI).
- R3: nested `profile.role` + alias `verified` ditolak fixed; email sah berubah. Kuis baru: opsi **2** (allowlist > denylist vs alias/nested).

### L22 — Reentrancy
- R1: `Vault.sol` (vuln vs fixed) + simulasi Python: deposit 10 → dicuri **60** (6×10), eth 110→50. Kuis Space: "Fungsi lain memanfaatkan state yang belum diperbarui setelah pemanggilan eksternal" ✅
- R2: cross-function `borrow()` lolos 2× atas saldo basi + read-only view basi; dampak 50 (paid 30 + borrowed 20). Kuis baru: opsi **2** (read-only reentrancy).
- R3: fixed (CEI + guard) → re-enter ditolak, hanya 10 keluar. Kuis baru: opsi **2** (cek → update state → panggil eksternal).

### L23 — Nuclei
- R1: simulasi Nuclei vs lab localhost: 3 HIT severity≥medium (missing CSP, backup high, .git medium); tech-detect info + panel low terfilter. Kuis Space: "Hanya memindai target in-scope yang mengizinkan, rate terkendali, template tidak merusak" ✅
- R2: template YAML sendiri `exposed-header.yaml` 2/2 MATCH + FP check PASS. Kuis baru: opsi **2** (verifikasi manual sampel match sebelum lapor).
- R3: template ketiga (config.php.bak), 5/5 found, rate terbukti, assert localhost-only. Kuis baru: opsi **3** (scan 10.000 host acak tanpa izin = pelanggaran).

### L24 — Severity Web3 (Immunefi)
- R1: matriks Immunefi v2.3 (aset × dampak) dari halaman scope Immunefi/CoW/Sky/Enzyme/Polygon; 3 kasus: Reentrancy Vault → Critical; emergencyWithdraw terbuka → Critical; Telephone takeover → High (Critical bila owner bisa menguras dana). Kuis Space: "Kombinasi jenis aset yang terdampak dan dampak nyata…" ✅
- R2: griefing → Medium; theft of unclaimed yield → High; temporary freezing ≥5 blok → High. Kuis baru: opsi **2** (Critical butuh High Impact + High Probability).
- R3: kontrak gagal tanpa kehilangan nilai → Low; tak bisa beroperasi karena kekurangan token → Medium; PII dicuri → High. Kuis baru: opsi **2** (severity ikut aset & dampak, bukan jenis bug saja).

## Kuis Space ronde 1 (jawaban benar per kunci tugas)
L17 "Tidak menguji… hanya melapor bila diizinkan pasif" · L18 "Mengikuti batas rate program…" · L19 "location.search + innerHTML" · L20 "Token acak kriptografis, sekali pakai, terikat, kedaluwarsa singkat" · L21 "allowlist field via DTO khusus…" · L22 "Fungsi lain memanfaatkan state yang belum diperbarui…" · L23 "Hanya memindai target in-scope…, rate terkendali, template tidak merusak" · L24 "Kombinasi jenis aset… dan dampak nyata…"

## Kuis ronde 2–3 (buatan sendiri; nomor opsi 1–4)
L17→2/2, L18→2/3, L19→2/2, L20→2/2, L21→2/2, L22→2/2, L23→2/3, L24→2/2. Soal + alasan lengkap ada di tiap file ronde 2/3.

## Penandaan — DITERAPKAN & TERVERIFIKASI KOORDINATOR (24 Nov)
- **Ronde 1:** `completelesson {lessonId: 17..24, quizCorrect: true}` — semua ok (jawaban dicocokkan dengan kunci Space).
- **Ronde 2:** `generatereviewround` + `completereviewround` — reviewId 33–40 (L17–24; jawaban dijawab koordinator dari materi, dicocokkan dengan quizAnswer Space).
- **Ronde 3:** `generatereviewround` + `completereviewround` — reviewId 41–48 (L17–24; jawaban dicocokkan dengan quizAnswer Space).
- **Verifikasi akhir:** tiap lesson via `getDayLessons` (completed=true, mastered=true, roundsDone=3, quizCorrect=true, pendingReview=null); `getDashboard`: todayDone 8/8, completedTotal 24, masteredTotal 24, XP 4200, streak 3, level Menengah 50%, reviewsDue 0, totalDays 3.

## Kejujuran & batasan
- **Hard scope dipatuhi penuh:** tidak ada scan/test terhadap target nyata apa pun. Semua lab di localhost / aplikasi fiktif milik sendiri. Program nyata (Google VRP, Shopify, Immunefi) hanya DIBACA kebijakannya (pasif). Web3 hanya simulasi Python + file Solidity; tidak ada transaksi mainnet/testnet.
- **Substitusi (dicatat jujur di tiap file):** ffuf TIDAK terinstal → simulasi Python; Nuclei TIDAK terinstal → simulasi Python (template/matcher direproduksi); PortSwigger Academy butuh browser → lab lokal + model sink Python (eksekusi `onerror` di browser nyata TIDAK dijalankan — yang dibuktikan tag lolos utuh vs ter-escape); Juice Shop/DVWA butuh Docker (TIDAK terinstal) → aplikasi rentan lokal buatan sendiri; Foundry/solc TIDAK terinstal → kontrak Solidity sebagai file + simulasi Python. Tidak ada substitusi yang diklaim sebagai tool aslinya.
- **Koreksi atas draf sendiri (3):** (1) L22 `simulate.py` draf pertama menghitung curian dari return berantai → angka salah 10 (padahal eth berkurang 60); diperbaiki dengan pelacakan `total_paid_to_attacker` eksplisit → 60, rerun PASS. (2) L22 `simulate_r2.py` draf pertama memakai `transfer()` yang mengurangi saldo di tengah reentrancy → assert gagal; diganti model `borrow()` → PASS. (3) Lab L18/L23 membocorkan header default `Server: BaseHTTP/0.6 Python/3.12.3` (override `send_response` menambah header kedua) → template tech-detect & backup false negative di run pertama; diperbaiki dengan `server_version="LabShop/1.0"`; rerun penuh PASS. Run gagal dicatat, tidak disembunyikan.
- **Insiden lingkungan:** port 8891 sempat `Address already in use` saat rerun (TIME_WAIT; `ss` tidak menunjukkan listener) → diatasi `allow_reuse_address=True` + jeda 6 detik; bind kembali normal setelah jeda.
- **Pelajaran yang TIDAK mencapai Mahir: TIDAK ADA.** Semua 8 pelajaran 3/3 ronde PASS dengan latihan file nyata + kuis terverifikasi.

## Berikutnya
- Hari-4 (25 Nov): topik #4 tiap jalur, 8 pelajaran, 3 ronde sampai Mahir. Kurikulum setelah Hari-3: 24/64 (37,5%); selesai 29 Nov bila 8/hari.
