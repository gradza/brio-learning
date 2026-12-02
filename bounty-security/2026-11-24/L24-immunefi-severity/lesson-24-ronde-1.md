# Bounty-Security Day-3 — L24 — Severity Web3: Matriks Dampak Immunefi (Aset × Dampak), Bukan CVSS — Ronde 1 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Materi (Space)
- Immunefi TIDAK memakai CVSS. Severity = kombinasi **jenis aset yang terdampak × dampak nyata terhadap aset itu** (Immunefi Vulnerability Severity Classification System v2.3; tiap program mendaftar "Impacts in Scope" sendiri).
- Contoh dari halaman scope Immunefi (dibaca pasif, 24 Nov): Critical = direct theft of user funds (at-rest/in-motion, selain unclaimed yield), permanent freezing of funds, protocol insolvency; High = theft of unclaimed yield, permanent freezing of unclaimed yield, temporary freezing ≥5 blok; Medium = griefing, theft of gas, kontrak tak bisa beroperasi karena kekurangan token; Low = kontrak gagal bekerja tapi tidak kehilangan nilai.
- Varian program: Polygon memakai matriks Dampak × Probabilitas (Critical butuh High Impact + High Probability, permissionless & dapat dieksekusi kapan saja).

## Latihan Space (30 mnt, PASIF) — 3 kasus, klasifikasi per matriks Immunefi
1. **Reentrancy Vault (L22, fork lokal)** — Aset: dana pengguna di vault (at-rest). Dampak: pencurian langsung dana pengguna (60 dari deposit 10; korban ikut terkuras). Prasyarat: tanpa izin (permissionless), dapat diulang. → **Critical** (direct theft of user funds).
2. **Access control terbuka — `emergencyWithdraw` tanpa modifier (L14 Hari-2, fork lokal)** — Aset: seluruh dana vault. Dampak: pengurasan 40 dari 100 oleh siapa saja. Prasyarat: tanpa izin. → **Critical** (direct theft of user funds).
3. **Telephone — owner bisa diambil alih (L06 Hari-1, `tx.origin`)** — Aset: kepemilikan kontrak (bukan dana langsung). Dampak: pengambilalihan owner → DAPAT mengarah ke pencurian bila owner punya fungsi penarikan dana; sendiri (tanpa fungsi dana) dampaknya tata kelola/kepercayaan. → **High** (bila tidak ada jalur langsung ke dana; naik ke Critical bila owner dapat menguras dana — klasifikasi mengikuti dampak NYATA, bukan potensi abstrak).

## Kuis Space (Ronde 1)
**Soal:** Menurut matriks Immunefi severity ditentukan terutama oleh…
**Jawaban benar:** "Kombinasi jenis aset yang terdampak dan dampak nyata terhadap aset tersebut." ✅
**Alasan:** persis definisi v2.3 di atas; kasus 1–3 diklasifikasikan dengan dua sumbu itu, bukan skor CVSS.

## Substitusi (jujur)
- Latihan ini pasif (analisis laporan/level yang sudah dipelajari di fork lokal); **tidak ada pengujian kontrak mainnet**, tidak ada transaksi. Sumber: halaman scope Immunefi (Immunefi, CoW, Sky, Enzyme, Polygon) dibaca lewat pencarian web.
