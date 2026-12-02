# Studi Metode: Bollinger Band × EMA50 — @HuffKi24015

- Sumber: https://x.com/HuffKi24015/status/2126283173831307325
- Cara diperoleh: X memblokir Brio (HTTP 403, browser cloud + text fetch, 28 Nov 2026 11:46–11:50 WIB) — dipelajari dari **teks post yang disalin Melatix** + **4 screenshot chart** yang dikirim Melatix 28 Nov 2026 11:52 WIB (2 di antaranya duplikat).
- Instrumen contoh: XAUUSD (gold), timeframe M30. Indikator: Bollinger Bands (±2σ), EMA50 (garis merah).
- Status: STUDI selesai 28 Nov 2026. Backtest BELUM dijalankan — menunggu keputusan Melatix.

## Teks asli post (Jepang, disalin Melatix apa adanya)

> マッッッジでトレーダー全員に「ボリンジャーバンド×EMA50」を使って欲しい。「え、余裕で取れるじゃんw」ってなる。今日から使えて、初心者でも余裕で月100万は狙える。
> 具体的な使い方は、
>
> ①バンドがキュッと細くなったら「待て」の合図
> ここで入るやつが一番負ける。力をためてる最中なんで、触らないのが正解。
> ②ローソク足がEMA50（赤）より上なら買いだけ。下は見なくていい
>
> ③+2σを「実体で」ブチ抜いて確定したらエントリー
> ヒゲだけ抜けたのは罠なんでスルー
> この1本を待てるかどうかで全部決まる
>
> ④あとはバンドに沿って勝手に伸びてくれる
> バンドの内側で陰線が確定したら利確
> このチャートだけで約39ドル幅。待って、入って、乗るだけ。
>
> しかも売りでも全く同じ。
>
> EMA50の下で−2σを実体で下抜けたら売り。
> 上でも下でも見るとこ一緒なんで、保存して次のチャートで探してみてください。

## Terjemahan (Indonesia)

"Saya serius ingin semua trader pakai 'Bollinger Band × EMA50'. Reaksinya pasti 'loh, gampang banget dapetnya w'. Bisa dipakai mulai hari ini, bahkan pemula pun bisa dengan santai mengincar 1 juta yen per bulan.
Cara pakainya:
① Kalau band menyempit rapat, itu sinyal 'TUNGGU'. Orang yang masuk di sini paling sering kalah. Lagi mengumpulkan tenaga, jadi jangan disentuh — itu yang benar.
② Kalau candle di atas EMA50 (merah), hanya beli. Yang bawah tidak perlu dilihat.
③ Kalau +2σ ditembus 'dengan body' dan terkonfirmasi, entry. Yang hanya ditembus wick itu jebakan, abaikan. Bisa menunggu satu candle ini atau tidak, itu yang menentukan segalanya.
④ Setelah itu harga akan memanjang sendiri mengikuti band. Kalau candle bearish terkonfirmasi di dalam band, take profit. Chart ini saja sekitar $39 lebarnya. Tunggu, masuk, ikut saja.
Dan untuk sell persis sama.
Di bawah EMA50, kalau −2σ ditembus ke bawah dengan body, sell. Atas maupun bawah, yang dilihat sama, jadi simpan dan cari di chart berikutnya."

## Aturan formal (versi Brio — lihat § Gap untuk yang belum terdefinisi)

1. **Tunggu squeeze:** Bollinger Band menyempit (bandwidth kecil) = jangan entry, harga sedang "mengumpulkan tenaga".
2. **Filter arah EMA50:** harga/candle di atas EMA50 → long saja; di bawah EMA50 → short saja.
3. **Entry (breakout body):** candle close dengan **body** menembus +2σ (long) / −2σ (short). Tembus hanya-wick = jebakan, abaikan. Entry di close candle breakout itu.
4. **Ride the band:** setelah entry, harga "berjalan" mengikuti band.
5. **Exit:** candle berlawanan arah (bearish untuk long) yang **close kembali ke dalam band** → take profit di close candle itu. Mirror untuk short (candle bullish close kembali ke dalam band).
6. Sell = cerminan persis buy (EMA50 di bawah, tembus −2σ dengan body).

## Pembacaan 4 screenshot (XAUUSD M30)

- **Gambar 1 — setup (squeeze):** kotak kuning 26 Nov ~15:30–23:30 WIB, harga ~3557–3586, band menyempit rapat; EMA50 (merah) ~3560–3572 menanjak di bawah harga. Label: ① バンドが細い＝まだ待つ (band tipis = masih tunggu); ② EMA50（赤）の上＝買いだけ (di atas EMA50 merah = beli saja).
- **Gambar 2 & 3 — entry (duplikat, isi sama):** candle bullish besar 27 Nov ~00:30–01:00, close ~3601, menembus +2σ (~3586) dengan body — lingkaran hijau ③. Label: ③ +2σを実体で抜けて確定 → この足の確定でエントリー (tutup di atas +2σ dengan body → entry saat candle ini close). Setelah itu harga naik ke 3673.78 (27 Nov ~11:30).
- **Gambar 4 — contoh sell + buy (tampilan lebar 23–26 Nov):** kotak teks: 売り：EMA50の下で −2σを実体で下抜け (sell: di bawah EMA50, −2σ ditembus ke bawah dengan body); 買い：EMA50の上で +2σを実体で上抜け (buy: di atas EMA50, +2σ ditembus ke atas dengan body); 上でも下でも、見るところは同じ (atas/bawah, yang dilihat sama). Contoh sell (lingkaran pink, 24 Nov ~14:30): harga tembus −2σ lalu jatuh ~3620 → ~3437 (~$180). Contoh buy (lingkaran hijau, 26 Nov ~16:30): harga tembus +2σ lalu naik ke ~3673.

## Yang TIDAK disebutkan penulis (gap — harus didefinisikan sebelum backtest)

1. **Stop loss: tidak ada sama sekali.** Metode ini hanya punya entry + exit (TP via aturan exit). Backtest butuh SL yang didefinisikan sendiri (varian: di bawah/atas EMA50, low/high candle breakout, atau mid-BB).
2. **Parameter Bollinger:** deviasi 2σ disebutkan; **periode tidak disebutkan** (standar 20 — asumsi, belum terverifikasi).
3. **"Band tipis" (squeeze) tidak terukur** — murni visual. Untuk backtest butuh ambang kuantitatif (mis. bandwidth di bawah persentil-20 dari 100 candle terakhir).
4. **Kriteria EMA50 ambigu:** candle mana yang dibandingkan dengan EMA50 — candle breakout? harga saat entry? (Untuk backtest: close candle breakout di atas/bawah EMA50.)
5. **"Di dalam band" untuk exit ambigu:** yang dimaksud kembali ke bawah +2σ (untuk long) — definisi kerja: candle bearish pertama yang close-nya kembali di bawah +2σ (long) / di atas −2σ (short).
6. **Klaim "約39ドル幅" (sekitar $39) tidak cocok dengan pembacaan chart:** entry breakout ~3601 → high 3673.78 = ~$73. Angka $39 tidak terlacak sumbernya dari chart yang ditampilkan — klaim penulis, belum terverifikasi.
7. **Klaim "初心者でも余裕で月100万" (pemula pun santai bisa 1 juta yen/bulan):** hype pemasaran, tidak ada bukti.
8. **Ukuran posisi / risiko per trade:** tidak disebutkan.

## Penilaian Brio

- **Mekanisme (squeeze → ekspansi volatilitas → band walk) adalah setup klasik dan generik lintas market** — bukan khusus gold. Bollinger squeeze/breakout sudah lama dipakai di semua market. Jadi secara prinsip bisa diuji di kripto.
- **Gold M30 vs kripto berbeda karakter:** gold punya sesi (London/New York) dan volatilitas relatif lebih rendah; kripto 24/7, volatilitas lebih tinggi, false breakout lebih sering. Apakah edge-nya bertahan di kripto adalah pertanyaan empiris — hanya bisa dijawab backtest.
- **Bukti di post = 2 contoh winner saja (cherry-pick), tanpa statistik, tanpa contoh loser.** Bukan bukti adanya edge. Perlu backtest sebelum ada kesimpulan apa pun.
- **Kelemahan struktural vs metode yang sudah diuji:** tidak ada SL (MK dan Atif punya SL jelas); aturan exit ("candle di dalam band") rawan keluar terlalu cepat di tren kuat; squeeze visual = diskresi tinggi.
- **Kelebihan:** aturannya sederhana (2 indikator), simetris long/short, entry terkonfirmasi di close (bukan wick) — mengurangi false breakout.

## Spesifikasi backtest yang bisa diuji (DRAFT — menunggu persetujuan Melatix)

- **Universe kripto:** 15 simbol Binance yang sama dengan backtest own-method v3 / FVG (IS 2024 / OOS Jan–Okt 2025, fee 0.04%).
- **Gold:** perlu sumber data XAUUSD M30 (kandidat: Yahoo Finance / Dukascopy) — ketersediaan belum diverifikasi. Binance/OKX tidak menyediakan XAUUSD.
- **TF:** M30. **Indikator:** BB(20, 2σ) + EMA50 (periode BB asumsi 20 — catat sebagai asumsi).
- **Entry long:** candle close dengan body di atas +2σ DAN close di atas EMA50 → entry di close candle itu. Short mirror.
- **Squeeze (2 varian):** (a) tanpa syarat squeeze; (b) breakout harus didahului squeeze — bandwidth (upper−lower)/middle di bawah persentil-20 dari 100 candle terakhir, dalam 24 jam sebelum breakout.
- **SL (3 varian, karena penulis tidak menyebut):** (a) di bawah/atas EMA50; (b) low/high candle breakout; (c) mid-BB (SMA20).
- **Exit:** candle berlawanan arah yang close kembali ke dalam band (di bawah +2σ long / di atas −2σ short) → close di close candle itu. Timeout 48 jam.
- **Target penilaian (sama seperti v3/FVG):** OOS avg R ≥ +0.10R, PF ≥ 1.2, n ≥ 30, fee-adj 0.04% > 0, IS avg R > 0.
- **Ukuran:** risk 0.5% per trade (paper).
