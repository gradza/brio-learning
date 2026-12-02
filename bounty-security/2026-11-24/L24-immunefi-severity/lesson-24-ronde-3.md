# Bounty-Security Day-3 — L24 — Severity Web3: Matriks Dampak Immunefi (Aset × Dampak), Bukan CVSS — Ronde 3 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — 3 kasus batas (edge cases)
1. **Kontrak gagal bekerja tapi tidak kehilangan nilai** (mis. fungsi view revert) — Aset: fungsi non-dana. Dampak: tidak ada kehilangan nilai. → **Low** (Sky: "fails to work correctly, but doesn't lose value").
2. **Smart contract unable to operate due to lack of token funds** — Aset: operasional kontrak. Dampak: berhenti beroperasi sampai didanai ulang (reversibel). → **Medium**.
3. **Private information being stolen (data pengguna, bukan dana)** — Aset: data pengguna. Dampak: kebocoran PII. → **High** (The Graph: private information stolen = High — bukan Critical, karena bukan dana).

### Prinsip yang dipegang (beda CVSS)
- CVSS menilai kerentanan teknis secara umum; Immunefi menilai **dampak bisnis nyata pada aset itu** — bug yang sama bisa Critical di satu program dan Medium di program lain bila aset/dampaknya berbeda. Selalu baca "Impacts in Scope" program itu sebelum mengklasifikasi.

## Kuis BARU (buatan sendiri)
**Soal:** Bug yang sama (XSS stored) ditemukan di (a) blog statis dan (b) dashboard dompet Web3. Menurut cara berpikir Immunefi, apa yang benar?
1. Severity sama, karena bug-nya sama
2. **Severity bisa berbeda — ditentukan aset yang terdampak & dampak nyatanya, bukan jenis bug-nya saja** ✅
3. Keduanya Critical karena XSS selalu Critical
4. Keduanya Low karena XSS bukan pencurian dana
**Jawaban: 2 — BENAR.** Alasan: matriks Immunefi berbasis aset × dampak (Ronde 1); XSS di dompet (aksi atas nama pengguna / pencurian dana) jauh lebih berat daripada di blog statis — sama seperti prinsip CVSS + konteks bisnis di L16 Hari-2.
