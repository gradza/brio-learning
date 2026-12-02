# Bounty-Security Day-3 — L24 — Severity Web3: Matriks Dampak Immunefi (Aset × Dampak), Bukan CVSS — Ronde 2 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — 3 kasus baru, klasifikasi + probabilitas (varian Polygon)
1. **Griefing: penyerang membuat kontrak tak bisa beroperasi dengan menguras token gas/fee** — Aset: operasional protokol. Dampak: gangguan, tanpa keuntungan finansial penyerang, reversibel. → **Medium** (griefing; daftar Sky/Enzyme). Probabilitas High tidak menaikkan ke Critical karena dampaknya Medium.
2. **Theft of unclaimed yield** — Aset: yield yang belum diklaim pengguna. Dampak: pencurian yield (bukan dana pokok). → **High** (bukan Critical — Critical mengecualikan unclaimed yield secara eksplisit).
3. **Temporary freezing of funds ≥5 blok** — Aset: dana pengguna (in-motion). Dampak: dana tertahan sementara, lalu kembali. → **High** (Sky: temporary freezing ≥5 blok = High; permanent = Critical).

## Kuis BARU (buatan sendiri)
**Soal:** Dua bug sama-sama mencuri dana. Bug A butuh kunci admin yang bocor; Bug B permissionless dan dapat dieksekusi kapan saja. Menurut matriks Dampak × Probabilitas (Polygon), mana yang bisa Critical?
1. Keduanya, karena dampaknya sama
2. **Hanya B — Critical butuh High Impact + High Probability (permissionless, dapat dieksekusi kapan saja)** ✅
3. Hanya A, karena butuh kunci admin
4. Tidak ada, pencurian dana selalu High
**Jawaban: 2 — BENAR.** Alasan: matriks Polygon (dibaca Ronde 1): Critical = High Impact + High Probability; prasyarat berat menurunkan probabilitas → severity turun walau dampak sama.
