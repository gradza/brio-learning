# L16 — Severity Web2: CVSS 4.0 (Ronde 3) — 23 Nov 2026

**Jalur:** Triage, Laporan & Validasi · **Topik #2** · **Lesson ID Space: 16**
**Sudut baru ronde 3:** CVSS vs severity PROGRAM — skor teknis yang sama bisa
mendapat severity berbeda di dua program karena konteks bisnis. Ronde 1–2
membuktikan cara menghitung; ronde ini membuktikan cara MENYAJIKAN skor ke
triager.

## Lab

File yang sama: `lab-16/cvss_lab.py`. Output (`lab-16/cvss-output.txt`):

```
== RONDE 3: CVSS vs severity program ==
  Reflected XSS (butuh klik): 8.5 (High)
  BFLA promote ke admin (lab L13): 8.7 (High)
  Self-XSS (korban menempel sendiri): 2.1 (Low)
  Stored XSS 8.6 (High) di konteks 'data pelanggan + pembayaran' -> Critical (program)
  Stored XSS 8.6 (High) di konteks 'blog statis tanpa data pengguna' -> Medium (program)
  Kesimpulan: skor CVSS sama, severity program berbeda — CVSS mengukur
  keparahan teknis, program menambahkan konteks bisnis.
```

## Temuan

- **Self-XSS = 2.1 Low — bukti angka atas pelajaran L8 Hari-1.** Self-XSS
  (korban menempelkan kode sendiri: AC:H, VC:N, VI:L) mendapat skor 2.1,
  jauh di bawah stored XSS (8.6–9.3) dan reflected XSS (8.5). Triager
  membunuh self-XSS bukan karena "tidak suka", melainkan karena metriknya
  memang rendah: penyerang tidak bisa memaksa korban lain, dampaknya
  terbatas pada diri sendiri. Angka ini memberi dasar kuantitatif untuk
  keputusan triase yang di Hari-1 masih kualitatif.
- **BFLA promote (8.7) > stored XSS (8.6) > reflected XSS (8.5):** ketiganya
  High, tapi urutannya masuk akal — BFLA memberi kendali admin penuh tanpa
  interaksi korban (PR:L, UI:N, dampak H/H/H). Perbedaan 0,1–0,2 antar
  temuan High menunjukkan skor BUKAN peringkat bounty yang presisi; program
  memakai tabel severity sendiri di atas skor ini.
- **Skor sama, severity berbeda — dibuktikan dengan pemetaan eksplisit:**
  stored XSS 8.6 (High) → Critical di program dengan data pelanggan +
  pembayaran, tetapi Medium di blog statis tanpa data pengguna. Inilah alasan
  materi melarang "hanya menuliskan skor tanpa menjelaskan dampak bisnis,
  siapa yang terdampak, dan apa yang bisa dilakukan penyerang setelahnya".
  Laporan yang baik = vektor CVSS + alasan per metrik + dampak bisnis +
  langkah reproduksi (L8 Hari-1: gerbang 7 pertanyaan).

## Kuis ronde 3 (buatan sendiri, segar)

**Soal:** Dua program memberi severity berbeda untuk temuan dengan skor CVSS
yang sama (8.6 High). Mengapa?
1. Salah satu triager salah menghitung — skor CVSS menentukan severity secara mutlak
2. CVSS mengukur keparahan teknis; program menambahkan konteks bisnis (data yang dipertaruhkan, siapa terdampak)
3. Skor CVSS sudah termasuk harga bounty, jadi program tinggal mengikuti
4. Severity program ditentukan oleh jumlah laporan yang masuk, bukan oleh temuan

**Jawaban saya: opsi 2** — terbukti di lab: stored XSS 8.6 yang sama
dipetakan ke Critical (data pelanggan + pembayaran) vs Medium (blog statis).
Opsi 1 salah: CVSS memang bukan penentu mutlak severity program.

## Kejujuran & batasan

- Skor dihitung pustaka `cvss` lokal (lihat ronde 1). Pemetaan severity
  program adalah tabel FIKTIF untuk latihan (bukan tabel program nyata) —
  dicatat jujur; program nyata punya tabelnya sendiri.
- Tidak ada skor atas temuan di sistem nyata.
