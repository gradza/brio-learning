# L24 Ronde 2 (REVIEW) — Workflow Riset Grok Versi Komunitas: ETH (Paper Trading)

**Tanggal:** Sabtu, 21 November 2026 · **Koin BERBEDA dari Ronde 1:** ETH (Ronde 1: SOL)
**Status:** PAPER TRADING SAJA — tidak ada entry uang asli, tidak ada order, tidak ada wallet.

## ⚠️ KEJUJURAN LINGKUNGAN
Grok dan X **TIDAK bisa diakses langsung dari VM ini**. Padanan jujur yang dipakai:
sentimen dari pencarian web publik (bukan timeline X, bukan Grok); verifikasi dari data
chart nyata (klines Binance lokal, skrip `r2_verifikasi_data.py`) dan laporan media
sekunder yang mengutip sumber primer (Farside, CoinDesk, Cointelegraph). Saya **tidak
pernah mengklaim memakai Grok atau X**.

---

## Langkah 1 — Pindai sentimen (10 menit, dari pencarian web publik)

Nada dominan: **bearish / extreme fear** (Fear & Greed 11, menurut CoinStats). Tiga
klaim utama yang beredar:

### Klaim A — "ETF Ether spot AS outflow $131,2 jt pada 19 Nov; BlackRock ETHA $124,2 jt"
- Sumber beredar: CoinStats (mengutip Farside via Crypto Briefing).
- Konteks beredar: ETF Ether kehilangan ~$973 jt sepanjang November s.d. 19 Nov,
  termasuk $208,5 jt dalam 4 sesi berturut-turut 16–19 Nov (blockchainreporter,
  mengutip Farside).

### Klaim B — "Wallet terkait peretasan Binance memindahkan ~$594 jt ETH lewat jembatan
### DeFi pada 19–20 Nov"
- Sumber beredar: CoinStats (mengutip Cointelegraph).

### Klaim C — "ETH jebol support $1.700–$1.750 pada 20 Nov setelah bertahan 6 hari"
- Sumber beredar: CoinStats. Klaim terkait: likuidasi $311,87 jt dalam 24 jam (93,4%
  dari long); RSI harian 19,43 (oversold dalam).

---

## Langkah 2 — Verifikasi tiap klaim (15 menit)

| Klaim | Status | Bukti |
|---|---|---|
| A. Outflow ETF Ether $131,2 jt (19 Nov), ETHA $124,2 jt | **Benar** | Dikuatkan lintas sumber independen yang mengutip Farside: CoinStats dan blockchainreporter. Konsistensi internal: $131,2 jt (19 Nov) < $208,5 jt (total 4 sesi 16–19 Nov) — angkanya masuk akal satu sama lain. Catatan: sumber primer Farside tidak saya buka langsung; verifikasi ini bersandar pada dua pelapor sekunder yang independen dan konsisten. |
| B. Dana peretasan Binance ~$594 jt ETH lewat DeFi bridge, 19–20 Nov | **Tidak Terverifikasi** | Hanya ada laporan sekunder (CoinStats mengutip Cointelegraph). Saya tidak memeriksa data on-chain ETH secara langsung dari VM ini dan tidak bisa mengonfirmasi alamat/jumlahnya sendiri. Tidak dipakai sebagai dasar keputusan. |
| C. Jebol support $1.700–$1.750 pada 20 Nov setelah bertahan 6 hari | **Benar** | Data Binance lokal (`r2_verifikasi_data.py`): close 15–19 Nov semuanya di atas $1.750 ($1.835, $1.821, $1.825, $1.777, $1.757); candle 20 Nov low $1.581,47 dan close $1.623,09 — keduanya di bawah band. Jebolnya support terverifikasi penuh dari data primer. Selisih kecil: media menyebut low 24 jam $1.579,70 vs Binance $1.581,47 (selisih $1,77, beda exchange/snapshot — tidak material). |
| Pendukung: Fear & Greed 11 (Extreme Fear), RSI 19,43 | **Tidak Terverifikasi** | Angka dari media; saya tidak menghitung RSI/Fear & Greed sendiri dari data lokal di latihan ini. Arahnya (oversold/fear) konsisten dengan penurunan harga, tapi angkanya tidak saya verifikasi. |

**Data chart nyata (Binance lokal, D1):** close 21 Nov **$1.609,07**; 7 hari −9,05%;
14 hari −28,17%; 30 hari −32,65% (media menyebut −34,44% 30 hari / −15,97% 7 hari —
beda acuan, arah sama); hanya **$27,60 di atas low 120 hari ($1.581,47)**; di bawah
EMA 200 aproksimasi (−25,60%; catatan: EMA 200 dari 120 candle saja).

---

## Langkah 3 — Jurnal (15 menit)

### Hipotesis
ETH dalam **downtrend kuat dengan akselerasi**: jebol support $1.700–$1.750 yang
bertahan 6 hari, ditutup jauh di bawahnya ($1.623), lalu lanjut ke $1.609 keesokan
harinya. Outflow ETF terkonfirmasi dan besar ($131,2 jt sehari; ~$973 jt sebulan)
memberi penjelasan arus dana, bukan sekadar rumor. Berbeda dengan SOL di Ronde 1
(yang punya kabar positif), ETH tidak punya penyeimbang narasi positif hari ini —
Glamsterdam justru dijeda, CoinShares menjual seluruh posisi treasury ETH-nya
($16,6 jt). Hipotesis kerja: **downtrend berlanjut; belum ada dasar untuk entry.**

### Keputusan: **TIDAK ENTRY** (paper trading — tidak ada posisi dibuka)
Alasan:
1. Baru saja jebol support 6 hari dengan candle harian besar (−7,6% pada 20 Nov) —
   momentum turun, bukan basing.
2. Arus ETF negatif berlanjut 4 sesi berturut-turut; tidak ada satu pun hari inflow
   yang bisa dijadikan penyeimbang.
3. Klaim dana peretasan ($594 jt) tidak terverifikasi — ketidakpastian tambahan,
   bukan alasan entry.
4. Sentimen yang saya pindai bukan sentimen X — gambaran sentimen ritel sebenarnya
   tidak saya miliki.

### Level invalidasi
- **Close harian di atas $1.825** (close 17 Nov, resistance terdekat) → hipotesis
  downtrend melemah, evaluasi ulang untuk entry paper.
- **Close harian di bawah $1.581,47** (low 20 Nov) → konfirmasi kelanjutan turun;
  target bawah berikutnya $1.547 (support versi COINOTAG, media) lalu $1.506 (low
  Juni 2026 versi media — belum terverifikasi dari data lokal).
- Jika harga sideways di $1.600–$1.750 selama 3+ hari tanpa low baru → hipotesis
  berubah menjadi "basing", tetap tidak entry sampai ada close di atas $1.825.

### Risiko (jika keputusan ini salah)
- **Risiko utama:** RSI dilaporkan 19,43 (oversold dalam) — pantulan tajam bisa
  terjadi kapan saja tanpa berita. Melewatkan pantulan adalah risiko nyata dari
  keputusan tidak entry.
- **Risiko kedua:** Peter Schiff dkk. menyorot garis tren bulanan di ~$1.600 sebagai
  "lantai struktur bull market" — jika garis itu bertahan dan pasar mempercayainya,
  $1.600 bisa menjadi dasar yang kuat.
- **Risiko proses:** sentimen saya bukan sentimen X; narasi di X bisa berbeda.

### Rencana tindak lanjut
- Cek ulang besok: apakah $1.581,47 bertahan; apakah outflow ETF berlanjut hari ke-5.
- Keputusan 26 Nov (go/no-go testnet Hoodi untuk Glamsterdam) dicatat sebagai tanggal
  yang perlu dipantau — bukan alasan entry hari ini.

---

## Kuis review Ronde 2 (buatan sendiri — kuis Space tidak bisa diambil, lihat catatan blokir)
**Pertanyaan:** Dalam workflow ini, klaim "dana peretasan Binance $594 jt" hanya ada
di satu laporan sekunder dan tidak bisa dicek on-chain dari VM. Perlakuan yang benar?
- (a) Anggap benar karena sudah diberitakan.
- (b) Tandai **Tidak Terverifikasi**, jangan jadikan dasar keputusan, dan catat
  keterbatasannya di jurnal. ✓ **BENAR**
- (c) Abaikan saja tanpa mencatat — toh tidak memengaruhi harga.
- (d) Langsung short ETH karena kabar itu pasti menekan harga.
**Penalaran:** Materi L24 — klaim tanpa sumber primer yang bisa diverifikasi dianggap
belum terbukti. Menandainya dengan jujur dan mencatat keterbatasan adalah inti workflow;
(a) mempercayai rumor mentah, (c) menyembunyikan ketidakpastian, (d) menjadikan rumor
sebagai sinyal — semuanya melanggar materi.
