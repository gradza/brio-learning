# Pelajaran 56 — Klaim Tak Terverifikasi dan SCAM: Kasus @Greshamtrade, Win Rate 74%, GROKAI.TRADE, dan Screenshot P&L Palsu (Hari-4, 23 Nov 2026)

**Track:** AI, Grok, On-chain & Keamanan | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** Klaim win rate 74 persen tanpa audit, domain mirip Grok seperti GROKAI.TRADE dan grok2.info, serta screenshot P&L yang mudah dipalsukan adalah pola klaim tak terverifikasi yang harus diaudit sebelum dipercaya.

**Kuis Ronde 1:** Tanda paling kuat bahwa klaim trading patut dicurigai adalah...
   - [0] Klaim win rate tinggi tanpa track record terverifikasi dan memakai screenshot P&L yang mudah dipalsukan
   - [1] Trader menjelaskan risiko dan menunjukkan histori lengkap termasuk loss
   - [2] Proyek memakai domain resmi dan audit pihak ketiga yang bisa diperiksa
   - [3] Tidak ada janji profit pasti dan tidak ada tekanan deposit
**Jawaban benar: [0] Klaim win rate tinggi tanpa track record terverifikasi dan memakai screenshot P&L yang mudah dipalsukan** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — Audit Klaim (penelusuran web 23 Nov 2026; tidak ada dana dikirim, tidak ada wallet dihubungkan)

### 1. Klaster "Grok Trade" (GROKAI.TRADE / grok2.info dan domain sejenis)

ScamArchive mendokumentasikan situs **"Grok Trade AI"** — bot arbitrase yang
menjanjikan **120–285% dari deposit dalam 24 jam** (tier Core $100 → 120%,
Sovereign $10.000 → 285%):
- Kode identik ditemukan di **grokxtrade.com** (daftar 9 Nov 2026),
  **groktradebot.net** (daftar 19 Nov 2026), **groktrades.net** (daftar 3 Nov 2026)
  — semua via registrar **NiceNIC**, di belakang Cloudflare.
- Counter "trader dibayar / dana ditarik" **dihitung di browser dari tanggal & jam**,
  bukan data server; feed payout dibuat dari angka acak + nama acak.
- Klaim rating 4,8 dari 1.174 ulasan **tanpa sumber**.
- Halaman legal mengaku "bukan penasihat investasi / broker / bank / exchange
  yang diawasi" dan **tidak menyebut perusahaan apa pun** yang menjalankan situs.
- Memakai nama + logo Grok, tapi **tidak ada afiliasi dengan Grok/xAI**.

Domain terkait lain (hasil penelusuran yang sama):
- **trader-grok.com** — Scam Detector **18,5/100**; dibuat 12 Nov 2026; terdeteksi
  di blacklist engine; tag: New, Suspicious, Dubious.
- **groktradebot.org** — PhishDestroy: **Dangerous / Phishing**; 1/92 VirusTotal;
  diblokir **MetaMask & SEAL**; URLScan Malicious; daftar 22 Okt 2026.
- **grok25y.info** — 15/91 VirusTotal; Spamhaus DBL (phishing); Gridinsoft 0/100;
  judul "GROK25Y Official Pre-Sale — Get Up to 200% Bonus!".

### 2. @Greshamtrade — win rate 74%

**Tidak ditemukan track record terverifikasi pihak ketiga lewat pencarian web.**
Vonis: **TIDAK TERVERIFIKASI** — bukan vonis scam, bukan bukti kemampuan.
Sampai ada audit independen, klaim ini = pemasaran, bukan bukti.

Paralel yang membuktikan win rate saja tidak cukup:
- Wallet **gPaKoH**: win rate **74,2%** (141W/49L) tapi P&L **-$742**.
- Channel **GHP VIP-JACKPOT FX**: win rate **74,9%** (195 trade) tapi
  **profit factor 0,25** — merugi.

### 3. Grok resmi

Grok (xAI, kini SpaceXSI) **TIDAK punya token dan TIDAK ada presale resmi**.
Situs presale $GROK (coingrok.app dkk.) adalah phishing / wallet-drainer,
termasuk video deepfake Elon Musk.

**Red flag:** janji 120–285%/24 jam; domain baru meniru nama besar; statistik palsu;
tanpa perusahaan/audit/track record; minta deposit kripto / hubungkan wallet;
tekanan deposit, fee VIP di muka.
**Green flag:** track record terverifikasi pihak ketiga; histori lengkap termasuk
loss; domain resmi + audit yang bisa diperiksa; menjelaskan risiko, tanpa janji profit.

**Kesimpulan R1: TIDAK LAYAK DIPERCAYA — jangan kirim dana, jangan hubungkan wallet.**

## Ronde 2 — Review (audit token GROKAI via ApeSpace)

Token **GROKAI (Grok AI Agent)** — audit kontrak ApeSpace Honeypot Checker:
- **Honeypot: YES** | **Mintable: Yes** | Ownership Renounced: Likely
- Buy/Sell Tax 0% | Verified Contract: Yes | Proxy: None found

Artinya: token bisa di-mint (suplai bisa ditambah pemilik) DAN ditandai honeypot —
beli mungkin, jual bisa gagal/dibatasi. Nama meniru Grok resmi yang tidak punya token.

**Kuis segar R2:** Audit ApeSpace token GROKAI: honeypot dan mintable? → Honeypot YES, Mintable YES — jangan beli

## Ronde 3 — Review (audit klaim win rate 70% — Harry Sharpe, diuji pynesys.io)

- **Klaim:** strategi New York open menang "70 plus%" dengan target ~1:1
  (wawancara IQCapital, 6 Nov 2026, 200rb+ views).
- **Uji independen:** pynesys.io mengkode aturan & menguji Nasdaq 100 5m,
  Jan 2024–Nov 2026 (742 hari): 2 candle penentu arah benar **47,7%**
  (beli tiap hari: 48,8%); hanya **16 hari** memenuhi aturan penuh; target 1R
  tetap: **10/16 menang = 62,5%** (interval 95%: **38,6–81,5%**); dengan
  manajemen break-even: 43,8% menang, +5,4R.
- **Vonis: KONSISTEN dengan 70% pada 16 trade — TAPI juga konsisten dengan 50%
  (koin).** Tidak terbukti, tidak terbantah. Strategi mengalahkan 91% lemparan
  koin sebelum biaya, di bawah ambang 95% yang ditetapkan penguji.
  **16 trade tidak bisa membuktikan 70%.**

**Kuis segar R3:** Klaim 70% win rate diuji pada 16 trade: 62,5% menang. Apa vonis jujurnya? → Konsisten dengan 70% TAPI juga dengan 50% — 16 trade tidak bisa membuktikan apa-apa

**Total 3 ronde: win rate tanpa n (jumlah trade), interval keyakinan, profit factor,
dan histori lengkap termasuk loss = klaim kosong. Minta ketiganya sebelum percaya
angka apa pun — dan jangan pernah kirim dana atau hubungkan wallet ke klaim
tak terverifikasi.**
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
