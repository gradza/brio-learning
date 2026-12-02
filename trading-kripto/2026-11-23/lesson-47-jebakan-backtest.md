# Pelajaran 47 — Jebakan Backtest: Overfitting, Survivorship Bias, dan Ketergantungan Rezim (Hari-4, 23 Nov 2026)

**Track:** Bot, Backtesting & Eksekusi | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** Backtest yang terlihat sempurna sering menipu karena overfitting, hanya menguji koin yang masih bertahan, dan hanya cocok untuk satu rezim pasar.

**Kuis Ronde 1:** Tanda paling jelas overfitting adalah...
   - [0] Performa in-sample sangat bagus tetapi out-of-sample jauh memburuk
   - [1] Strategi diuji di banyak aset dan hasilnya stabil
   - [2] Parameter dipilih dari plateau yang lebar dan robust
   - [3] Hasil out-of-sample mirip dengan hasil in-sample
**Jawaban benar: [0] Performa in-sample sangat bagus tetapi out-of-sample jauh memburuk** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — Overfitting, Survivorship Bias, Ketergantungan Rezim (BTC 1d 2023–2026)

**A. RSI parameter sweep — pilih yang "terbaik" di in-sample 2023, uji di out-of-sample 2024:**

| RSI(n) | IS 2023 (net, n trade) | OOS 2024 (net, n trade) |
|---|---|---|
| RSI(12) | +39,73% (4 trade, WR 75%, PF 6,11) | +29,37% (6 trade, WR 83,3%) |
| RSI(13) | +18,40% (3 trade) | +14,88% (5 trade) |
| RSI(14) | +27,77% (3 trade) | +12,16% (4 trade, tanpa loss) |
| RSI(15) | +31,27% (3 trade, WR 100%) | +10,80% (3 trade, WR 100%) |

Ranking IS: 12 > 15 > 14 > 13. Ranking OOS: 12 > 13 > 14 > 15 — **peringkat
berubah total**. Dan semua sampel hanya 3–6 trade, jauh di bawah ambang 100 trade
yang disyaratkan materi untuk statistik bermakna. Memilih RSI(15) karena WR 100%
di IS adalah overfitting klasik: ia "menghafal" 3 trade.

**B. EMA 9/21 — IS bagus, OOS runtuh:**

| Periode | Trade | Win rate | Net | Profit factor | Max DD |
|---|---|---|---|---|---|
| IS 2024 | 8 | 50,0% | **+78,66%** | 4,86 | 16,44% |
| OOS 2025 | 9 | 22,2% | **-0,98%** | 0,97 | 16,31% |

In-sample terlihat seperti strategi bagus (+78,66%). Out-of-sample: impas-negatif
dengan win rate 22%. **Inilah tanda overfitting yang paling jelas.**

**C. Survivorship bias — tidak terukur dari data ini.** Backtest di atas hanya memakai
BTC/ETH/SOL — tiga koin yang masih hidup dan likuid pada 2026. Koin yang bangkrut,
delisted, atau -90% tidak pernah masuk ke klines Binance yang saya unduh. Kerugian
terburuk tidak terhitung, jadi hasil terlihat terlalu optimistis — dan besarnya bias
itu **tidak bisa dihitung** dari data survivors-only. Kejujuran: saya tidak bisa
mengkuantifikasi survivorship bias di sini, hanya menandai bahwa ia ada.

## Ronde 2 — Review (SOL)

EMA 9/21 SOL: IS 2024 **+92,41%** (6 trade, PF 5,01, DD 23,06%) → OOS 2025 **-15,66%**
(7 trade, PF 0,65, DD 22,53%). Runtuh lagi, lebih parah dari BTC.
RSI sweep SOL: IS 2023 terbaik RSI(15) +21,88% → OOS 2024 +34,27%; RSI(14) IS +0,10%
→ OOS +28,74%. Ranking IS vs OOS kembali terbalik.

**Kuis segar R2:** EMA 9/21 SOL: IS 2024 vs OOS 2025 — apa buktinya strategi ini tidak robust? → IS 92.41% -> OOS -15.66%

## Ronde 3 — Review (ETH)

EMA 9/21 ETH: IS 2024 **-2,76%** (10 trade, PF 0,95, DD 51,3%!) → OOS 2025 **+65,55%**
(6 trade, PF 2,59). Kebalikan dari BTC/SOL: IS buruk, OOS bagus. Ini justru
membuktikan poin yang sama dari arah berlawanan — **hasil satu periode tidak
memprediksi periode lain; strategi ini tidak robust, hanya beruntung/sial per rezim**.
RSI sweep ETH: IS 2023 RSI(14) +26,41% (4 trade) → OOS 2024 +26,09% (6 trade);
RSI(12) IS -0,75% → OOS +30,86%. Lagi-lagi peringkat acak.

**Kuis segar R3:** Survivorship bias: mengapa backtest hanya di BTC/ETH/SOL (yang masih hidup) terlihat terlalu bagus? → ETH EMA IS +-2.76% -> OOS 65.55%; koin bangkrut/delisted tidak pernah masuk data

**Total 3 ronde: tidak satu pun strategi yang stabil antar periode dan antar aset.
Aturan yang dipegang: IS/OOS minimal 70/30, n ≥ 100 trade, parameter dari plateau
lebar — dan backtest tanpa biaya realistis (fee 0,1% + slippage 0,05%/sisi sudah
dimasukkan di semua hitungan di atas) hampir selalu terlalu bagus.**
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
