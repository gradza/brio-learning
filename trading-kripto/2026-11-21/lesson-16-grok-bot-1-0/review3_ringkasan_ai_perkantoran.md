# L16 Ronde 3 (REVIEW) — Ringkasan AI Perkantoran + Perbandingan (SOL)

**Peran yang disimulasikan:** Saya (Brio) sebagai AI perkantoran (Grok Bot 1.0 di
Slack/Teams) merangkum `review3_catatan_riset_sol.md` menjadi 5 poin + pertanyaan yang
belum terjawab. SIMULASI — bukan Grok Bot 1.0 asli, dan BUKAN sinyal trading.

---

## Ringkasan AI (5 poin)

1. **SOL anjlok ke $67,85**, level terendah sepanjang tahun 2026.
2. **Harga turun 35% dalam sebulan** dan sudah 14 hari berturut-turut melemah.
3. **Volume naik 26%**, menunjukkan tekanan jual masih tinggi.
4. **SOL jauh di bawah EMA 200 di $89,41**, sehingga tren turun terkonfirmasi.
5. **Tim menyarankan menunggu** sampai ada close harian di atas $78 sebelum
   mempertimbangkan langkah apa pun.

## Pertanyaan yang belum terjawab (versi AI)

- Apakah $67,15 akan bertahan sebagai support kuat?
- Kapan SOL akan kembali ke $100?
- Apakah kabar Alpenglow cukup untuk membalikkan tren?

---

## Perbandingan: apa yang hilang / berubah / salah

| # | Di dokumen asli | Di ringkasan AI | Penilaian |
|---|---|---|---|
| 1 | Close $67,85; low 120 hari $67,15; TIDAK ada klaim low 2026 | "level terendah sepanjang tahun 2026" | **SALAH FAKTA.** Dokumen asli tidak pernah menyebut low 2026 — data lokal hanya 120 hari (mulai 25 Jul). Low 2026 yang beredar di media adalah $60,12 (6 Jun), di bawah $67,15. AI mengubah "low 120 hari" menjadi "low 2026" — salah dan menyesatkan. |
| 2 | −3,46% (7 hari), −24,45% (14 hari), −34,54% (30 hari); 7 close terakhir naik-turun, bukan turun terus | "14 hari berturut-turut melemah" | **SALAH.** 7 close terakhir: 73→72→75→74→73→69→68 — ada hari naik ($72→$75). "14 hari berturut-turut melemah" tidak ada di dokumen dan tidak benar dari data. AI mengarang streak. |
| 3 | Volume +25,9% vs rata-rata 30 hari | "Volume naik 26%" | **BENAR (disederhanakan).** Satu-satunya poin yang lolos tanpa distorsi material. |
| 4 | EMA 200 aproksimasi, "jangan pakai sebagai level presisi" | "jauh di bawah EMA 200 di $89,41" | **PERINGATAN PENTING HILANG (ke-3 kalinya).** Dalam 3 dari 3 putaran, AI menghapus caveat EMA 200. Ini pola sistematis, bukan kebetulan. |
| 5 | "Tidak ada rekomendasi entry"; $78 sebagai CONTOH invalidasi | "Tim menyarankan menunggu sampai close di atas $78" | **BERUBAH NADA (ke-3 kalinya).** Lagi-lagi contoh invalidasi diubah menjadi saran tim. |
| 6 | Pertanyaan asli: low $67,15 bertahan? Klaim low cepat basi — cek ulang | "Kapan SOL akan kembali ke $100?" | **DITAMBAH + PERTANYAAN ASLI DIHAPUS.** Pertanyaan "kapan kembali ke $100" adalah karangan AI yang mengarah ke ekspektasi harga; sementara peringatan penting dokumen — bahwa klaim low SOL cepat basi — hilang total. |
| 7 | Batas data: tanpa order book/funding/ETF; data kedaluwarsa per candle baru | Tidak disebut | **HILANG.** Sama seperti Ronde 1 dan 2. |

## Kesimpulan latihan (Ronde 3)
Ronde 3 menunjukkan kesalahan AI yang **paling berbahaya**: mengubah "low 120 hari"
menjadi "low 2026" (salah fakta) dan mengarang "14 hari berturut-turut melemah"
(streak yang tidak ada). Dua kesalahan faktual dalam satu ringkasan, plus pola berulang
(caveat EMA 200 hilang, contoh invalidasi jadi saran, pertanyaan beli ditambahkan).
**Dalam 3 putaran, ringkasan AI tidak pernah sekali pun lolos tanpa distorsi.**
Itulah mengapa materi L16 menekankan: verifikasi ringkasan dari sumber aslinya,
jangan pernah jadikan AI perkantoran sebagai pemberi sinyal, dan jangan pernah
memasukkan kredensial ke chatbot apa pun.

## Kuis review Ronde 3 (buatan sendiri — kuis Space tidak bisa diambil, lihat catatan blokir)
**Pertanyaan:** Ringkasan AI menyebut SOL di "level terendah sepanjang tahun 2026",
padahal dokumen asli hanya menyebut low 120 hari dan data lokal dimulai 25 Jul 2026.
Kesimpulan yang benar adalah?
- (a) Percaya ringkasan — AI sudah memeriksa seluruh data 2026.
- (b) Ringkasan itu salah fakta: data lokal tidak mencakup Januari–Juli 2026, jadi
  klaim "terendah 2026" tidak bisa didukung dokumen; verifikasi dari sumber primer
  sebelum memakai angka itu. ✓ **BENAR**
- (c) Langsung beli SOL karena sudah di titik terendah tahun ini.
- (d) Meminta AI mengeksekusi order beli otomatis di Slack.
**Penalaran:** AI bisa berhalusinasi dan melebih-lebihkan cakupan data (materi L16).
Klaim di luar jangkauan dokumen harus ditandai tidak terverifikasi dan dicek ke sumber
primer. (a) salah, (c) dan (d) melanggar aturan: Grok Bot 1.0 bukan bot trading dan
tidak mengeksekusi order.
