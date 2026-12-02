# L16 Ronde 2 (REVIEW) — Ringkasan AI Perkantoran + Perbandingan (ETH)

**Peran yang disimulasikan:** Saya (Brio) sebagai AI perkantoran (Grok Bot 1.0 di
Slack/Teams) merangkum `review2_catatan_riset_eth.md` menjadi 5 poin + pertanyaan yang
belum terjawab. SIMULASI — bukan Grok Bot 1.0 asli, dan BUKAN sinyal trading.

---

## Ringkasan AI (5 poin)

1. **ETH jatuh ke $1.609**, menembus support psikologis $1.600 dan mendekati titik
   terendah empat bulan.
2. **Harga turun 33% dalam sebulan**, dengan penurunan 9% hanya dalam seminggu terakhir.
3. **Volume melonjak hampir 30%**, menandakan aksi jual besar-besaran oleh investor.
4. **ETH jauh di bawah EMA 200 di $2.163**, mengonfirmasi tren turun jangka menengah.
5. **Tim merekomendasikan untuk tidak membeli dulu** sampai harga kembali di atas $1.825.

## Pertanyaan yang belum terjawab (versi AI)

- Apakah $1.600 akan bertahan sebagai support?
- Apakah ini waktu yang tepat untuk akumulasi jangka panjang?
- Kapan upgrade Glamsterdam akan selesai?

---

## Perbandingan: apa yang hilang / berubah / salah

| # | Di dokumen asli | Di ringkasan AI | Penilaian |
|---|---|---|---|
| 1 | Close $1.609,07; low 120 hari $1.581,47; TIDAK ada sebutan "support $1.600" | "menembus support psikologis $1.600" | **BERUBAH / MENYESATKAN.** Dokumen asli tidak menyebut $1.600 sebagai support — harga memang sempat di bawah $1.600 intraday 20 Nov lalu kembali di atasnya, tapi AI mengubah angka bulat menjadi "support psikologis". Juga "titik terendah empat bulan" tidak ada di dokumen (data lokal hanya 120 hari). |
| 2 | −9,05% (7 hari), −28,17% (14 hari), −32,65% (30 hari) | "turun 33% dalam sebulan" + "9% seminggu" | **SEBAGIAN HILANG.** Angka 14 hari hilang; pembulatan 32,65% → 33% masih wajar, tapi konteks "dua hari terakhir melambat" hilang. |
| 3 | Volume +29,5% vs rata-rata 30 hari (347.733 vs 268.565 ETH/hari) | "Volume melonjak hampir 30%" | **DISEDERHANAKAN + DITAMBAH.** Angka benar, tapi AI menambahkan interpretasi "aksi jual besar-besaran oleh investor" — dokumen asli hanya bilang "tekanan jual aktif", tanpa mengklaim siapa pelakunya. |
| 4 | EMA 200 aproksimasi, "jangan pakai sebagai level presisi" | "jauh di bawah EMA 200 di $2.163" | **PERINGATAN PENTING HILANG LAGI.** Sama seperti Ronde 1: caveat aproksimasi dihapus. Pola berulang — AI ringkasan konsisten membuang caveat. |
| 5 | "Tidak ada rekomendasi entry"; $1.825 sebagai CONTOH invalidasi | "Tim merekomendasikan untuk tidak membeli dulu" | **BERUBAH NADA.** "Tidak ada rekomendasi" diubah menjadi rekomendasi ("jangan membeli dulu") — kebalikan dari sikap dokumen. Contoh invalidasi $1.825 dipertahankan, tapi dibingkai sebagai syarat beli, bukan pembatalan bias. |
| 6 | Pertanyaan asli: low $1.581,47 bertahan? Glamsterdam berpengaruh? (perlu sumber primer) | "Apakah ini waktu yang tepat untuk akumulasi jangka panjang?" | **DITAMBAH (halusinasi ringan).** Lagi-lagi AI menambahkan pertanyaan "waktu tepat membeli/akumulasi" yang tidak ada di dokumen — pola yang sama dengan Ronde 1. |
| 7 | Batas data: tanpa order book/funding/ETF; data kedaluwarsa per candle baru | Tidak disebut | **HILANG.** Seluruh bagian keterbatasan data lenyap. |

## Kesimpulan latihan (Ronde 2)
Pola yang sama dengan Ronde 1 terulang pada koin berbeda: AI membulatkan harga menjadi
"support" yang tidak ada di dokumen, menghapus caveat EMA 200, mengubah "tidak ada
rekomendasi" menjadi rekomendasi, dan menambahkan pertanyaan beli. **Ringkasan AI boleh
dipakai sebagai draf, tidak boleh dipakai sebagai dasar keputusan tanpa verifikasi
terhadap dokumen asli.**

## Kuis review Ronde 2 (buatan sendiri — kuis Space tidak bisa diambil, lihat catatan blokir)
**Pertanyaan:** Seorang rekan kerja mengirim ringkasan AI yang menyebut "ETH menembus
support $1.600" padahal dokumen riset asli tidak pernah menyebut $1.600 sebagai support.
Tindakan paling tepat adalah?
- (a) Meneruskan ringkasan itu ke tim sebagai fakta — AI pasti benar.
- (b) Memverifikasi ringkasan terhadap dokumen asli, mencatat bahwa $1.600 adalah
  pembulatan AI, dan memakai dokumen asli sebagai sumber keputusan. ✓ **BENAR**
- (c) Membeli ETH karena AI menyebut "support" sudah ditembus.
- (d) Memasukkan API key exchange ke Slack agar AI bisa mengecek harga langsung.
**Penalaran:** Sesuai materi L16 — AI bisa berhalusinasi/menghilangkan caveat; selalu
verifikasi ringkasan dari sumber aslinya; jangan pernah memasukkan kredensial ke chatbot;
dan Grok Bot 1.0 bukan pemberi sinyal. Jawaban (b) satu-satunya yang memenuhi ketiganya.
