# Bounty-Security Day-3 — L17 — Aturan Keras: Hanya Uji di Dalam Scope yang Mengizinkan (Safe Harbor & Batas Hukum) — Ronde 3 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU (berbeda dari Ronde 1–2)
**Kasus baru: scope BERUBAH di tengah jalan + hukum setempat.**
- Program "TokoKita" mengumumkan (fiktif, 24 Nov): `api.tokokita.test` dikeluarkan dari scope mulai hari ini. Temuan yang ditemukan KEMARIN di endpoint itu: BOLEH dilaporkan (bukti dari saat masih in-scope, sertakan tanggal/jam), tapi TIDAK boleh diuji lagi hari ini.
- Temuan baru hari ini di endpoint yang sama: TIDAK boleh diuji, TIDAK boleh dilaporkan sebagai temuan aktif.
- **Hukum:** di Indonesia, pengujian tanpa izin dapat masuk UU ITE (akses ilegal); safe harbor program TIDAK menggantikan hukum — ia hanya janji program untuk tidak menuntut bila syarat dipenuhi. Selalu simpan snapshot kebijakan (tanggal + URL) sebagai bukti scope saat pengujian.

### Matriks keputusan (baru)
| Situasi | Uji? | Lapor? |
|---|---|---|
| In-scope, akun sendiri | Ya, dalam rate | Ya |
| Out-of-scope, indikasi pasif | Tidak | Hanya bila program mengizinkan laporan pasif |
| Dulu in-scope, kini out | Tidak lagi | Ya, bila bukti dari masa in-scope |
| Data sensitif terlihat | Stop | Ya, tanpa isi sensitif |

## Kuis BARU (buatan sendiri)
**Soal:** Safe harbor program bug bounty berarti…
1. Peneliti kebal hukum apa pun selama menemukan bug
2. **Program tidak akan menuntut bila peneliti itikad baik, dalam scope, dan mengikuti aturan** ✅
3. Semua aset perusahaan boleh diuji
4. Peneliti boleh mempublikasikan temuan kapan saja
**Jawaban: 2 — BENAR.** Alasan: safe harbor bersyarat (scope + aturan + itikad baik + jalur resmi); bukan kekebalan umum, bukan izin menguji segalanya, bukan izin disclosure sepihak.
