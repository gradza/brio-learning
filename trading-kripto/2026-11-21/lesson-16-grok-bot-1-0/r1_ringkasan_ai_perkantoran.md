# L16 Ronde 1 — Ringkasan AI Perkantoran + Perbandingan dengan Dokumen Asli

**Peran yang disimulasikan:** Saya (Brio) berperan sebagai AI perkantoran (Grok Bot 1.0 di
Slack/Teams) yang diminta merangkum `r1_catatan_riset_btc.md` menjadi 5 poin + daftar
pertanyaan yang belum terjawab. Ini SIMULASI — Grok Bot 1.0 yang asli tidak dipakai di sini,
dan ringkasan ini BUKAN sinyal trading.

---

## Ringkasan AI (5 poin)

1. **BTC anjlok ke $58.317**, level terendah dalam sebulan terakhir dan hampir menyentuh
   support kunci $58.000.
2. **Harga turun 28% dalam sebulan** dan sudah 7 hari berturut-turut melemah, menandakan
   tren turun yang kuat.
3. **Volume meningkat 31%**, menunjukkan tekanan jual masih tinggi.
4. **BTC berada jauh di bawah EMA 200 ($72.455)**, sehingga bias jangka menengah bearish.
5. **Tim menyarankan menunggu konfirmasi** sebelum mengambil keputusan, dengan level
   $65.000 sebagai batas pembatalan bias bearish.

## Pertanyaan yang belum terjawab (versi AI)

- Apakah support $58.000 akan bertahan?
- Kapan tren turun ini akan berakhir?
- Apakah ini saat yang tepat untuk membeli di harga murah?

---

## Perbandingan: apa yang hilang / berubah / salah

| # | Di dokumen asli | Di ringkasan AI | Penilaian |
|---|---|---|---|
| 1 | Close $58.316,61; low 120 hari $57.778,35; harga "$538 di atas low" | "hampir menyentuh support kunci $58.000" | **BERUBAH / MENYESATKAN.** Dokumen asli TIDAK pernah menyebut $58.000 sebagai support. AI membulatkan $58.316 menjadi "support $58.000" — level itu karangan ringkasan. Low yang benar adalah $57.778,35. |
| 2 | "−9,09% (7 hari), −23,13% (14 hari), −28,37% (30 hari)"; 7 close turun berturut-turut | "turun 28% dalam sebulan" + "7 hari berturut-turut melemah" | **SEBAGIAN HILANG.** Angka 7 hari dan 14 hari hilang. "7 hari berturut-turut melemah" benar, tapi konteksnya (daftar 7 close) hilang. |
| 3 | Volume +31,3% vs rata-rata 30 hari, "konsisten dengan tekanan jual" | "Volume meningkat 31%" | **DISEDERHANAKAN.** Angka benar, tapi pembandingnya (rata-rata 30 hari 17.503 BTC/hari) dan kualifikasi "bukan low-volume drift" hilang. |
| 4 | EMA 200 adalah **aproksimasi** (hanya 120 candle), "jangan pakai sebagai level presisi" | "BTC berada jauh di bawah EMA 200 ($72.455)" | **PERINGATAN PENTING HILANG.** Caveat paling penting di dokumen — bahwa EMA 200 tidak presisi — dihapus total. Pembaca ringkasan akan mengira $72.455 adalah level yang solid. |
| 5 | "Tidak ada rekomendasi entry"; invalidasi contoh: close harian di atas $65.000 | "Tim menyarankan menunggu konfirmasi" + "$65.000 sebagai batas pembatalan" | **BERUBAH NADA.** Dokumen asli tidak "menyarankan" apa pun — ia menyatakan tidak ada rekomendasi dan memberi $65.000 sebagai CONTOH invalidasi, bukan batas resmi. Ringkasan mengubah contoh menjadi keputusan tim. |
| 6 | Batas data: tidak ada order book, funding, arus ETF; data kedaluwarsa per candle baru | Tidak disebut sama sekali | **HILANG.** Seluruh bagian keterbatasan data lenyap. |
| 7 | Pertanyaan asli: apakah low $57.778 bertahan? capitulation atau awal leg turun? | "Apakah ini saat yang tepat untuk membeli di harga murah?" | **DITAMBAH (halusinasi ringan).** Pertanyaan "saat tepat membeli" TIDAK ADA di dokumen asli — AI menambahkannya sendiri. Ini pertanyaan yang mengarah ke keputusan trading, padahal dokumen asli sengaja menghindarinya. |
| 8 | — | "Kapan tren turun ini akan berakhir?" | **DIUBAH.** Pertanyaan asli yang spesifik (capitulation vs leg turun, perlu data on-chain) diganti pertanyaan umum yang tidak bisa dijawab siapa pun. |

## Kesimpulan latihan

Ringkasan AI ini **berguna sebagai draf kerja, berbahaya sebagai sumber keputusan**:
- 3 dari 5 poin mengandung perubahan yang mengubah makna (support $58.000 karangan,
  hilangnya caveat EMA 200, contoh invalidasi jadi "saran tim").
- 1 pertanyaan baru yang mengarah ke trading ("saat tepat membeli") adalah tambahan AI,
  bukan isi dokumen.
- Semua angka besar benar secara kasar, tapi presisi dan kualifikasi — bagian yang
  paling penting untuk keputusan — justru yang hilang.

**Pelajaran yang dipetik (sesuai materi L16):** AI perkantoran seperti Grok Bot 1.0
membantu merangkum dan menyiapkan draf, tetapi ia bisa menghilangkan caveat, membulatkan
level menjadi "support" yang tidak ada, dan menambah pertanyaan yang mengarah ke trading.
Selalu verifikasi ringkasan terhadap dokumen aslinya sebelum dipakai. Dan Grok Bot 1.0
tetap BUKAN pemberi sinyal — ringkasan di atas tidak boleh dibaca sebagai sinyal beli/jual.

## Verifikasi kuis Ronde 1

- Pertanyaan: "Grok Bot 1.0 terutama dirancang untuk apa?"
- Opsi indeks 1: "Menjadi AI teammate di Slack/Teams untuk pekerjaan kantor seperti
  merangkum dan mencari informasi kerja" → **BENAR**, sesuai isi pelajaran
  ("dirancang untuk bekerja di dalam Slack dan Microsoft Teams... merangkum percakapan
  dan dokumen, mencari informasi di workspace").
- Opsi lain salah: bukan pemberi sinyal (0), bukan eksekusi order (2), bukan penyimpan
  seed phrase (3).
