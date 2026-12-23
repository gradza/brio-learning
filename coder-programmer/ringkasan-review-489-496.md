# Review Coder & Programmer id 489-496 — ronde 2+3 (run)

Batch: 489 Performa Mobile, 490 UI Mobile/Aksesibilitas,
491 Secrets Management, 492 Serverless Webhook/Antrean,
493 Fine-Tuning LLM, 494 AI Agents Tool Use,
495 Pola Wawancara Coding, 496 Portofolio GitHub.

- Ronde 2: review id 337-344, berkas `review-<id>-r2/main.py`
  (+ wireframe MD 490, KEPUTUSAN.md 496, wawancara.md 495),
  uji run 8/8 lulus, kuis benar 8/8.
- Ronde 3: review id 345-352, berkas `review-<id>-r3/main.py`
  (+ KEPUTUSAN.md 490/496, RUNBOOK-ROTASI.md 491, LAPORAN.md 493,
  wawancara.md 495), uji run 8/8 lulus, kuis benar 8/8, Mahir.
- Bukti nyata: repo git dummy 491 r2 (token palsu tetap di
  `git log -p -S` setelah dihapus, rotasi env terbukti), pindai
  3 secret palsu + hook penolak 491 r3; kontras WCAG dihitung rumus
  nyata 490 r3 (17,40:1 lulus, abu muda 2,64:1 ditolak);
  idempotency serverless duplikat bersamaan + partial batch 492;
  persetujuan agen terikat alat+argumen sekali pakai 494 r3
  (hanya skenario sah mengubah harga); sliding window/hash map
  vs brute force 300 kasus acak 495 r3.

Catatan jujur pengganti/simulasi:
- 489 r2/r3: tanpa Flutter/perangkat/DevTools; angka frame model
  ber-asumsi eksplisit (decode 2,5 ns/piksel), bukan ukur perangkat.
  Byte bitmap nyata: 36 MB -> 230 KB (r2), 48 MB -> 0,52 MB (r3).
- 493: baseline disimulasikan aturan kata kunci, bukan LLM; keputusan
  r2 NO-GO, r3 REVISI dengan ambang eksplisit.
- 496: audit lokal + salin folder bersih (bukan incognito/git clone
  GitHub); klaim "siap produksi" dilunakkan.
- 495: simulasi wawancara tertulis, bukan rekaman suara.

Verifikasi Space `coder-programmer` getdashboard:
- Sebelum: completedTotal 192, masteredTotal 168, reviewsDue 8
  (489-496), todayDone 16/16, XP 31200, streak 6.
- Sesudah: completedTotal 192, masteredTotal 176 (+8), reviewsDue 8
  (batch baru 497-504), todayDone 16/16, XP 32000 (+800), streak 6.
- Angka pelajaran (192 selesai, 176 Mahir) terpisah dari total topik
  kurikulum 128 (16 topik x 8 track); pelajaran adalah varian berulang.

Builder: `build_review_489_496_r2.py`, `build_review_489_496_r3.py`.
