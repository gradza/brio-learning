# L16 — Severity Web2: CVSS 4.0 (Ronde 2) — 23 Nov 2026

**Jalur:** Triage, Laporan & Validasi · **Topik #2** · **Lesson ID Space: 16**
**Sudut baru ronde 2:** SATU temuan, TIGA analis, TIGA skor — membuktikan
batas CVSS yang diajarkan materi ("skor bergantung pada asumsi yang dipilih,
dua orang bisa menghasilkan skor berbeda"). Triager memilih skenario yang
TERBUKTI, bukan yang paling tinggi.

## Lab

File yang sama: `lab-16/cvss_lab.py`. Output (`lab-16/cvss-output.txt`):

```
== RONDE 2: satu temuan, asumsi berbeda ==
  Analis A (UI:A, PR:N) — korban klik link: 8.6 (High)
  Analis B (UI:N, PR:N) — XSS tereksekusi otomatis tanpa klik: 9.3 (Critical)
  Analis C (UI:A, PR:L) — butuh akun penyerang: 8.5 (High)
  rentang: 8.5–9.3 — triager memilih skenario yang TERBUKTI di lab: stored XSS L11
  dieksekusi otomatis saat admin membuka halaman (UI:N) -> skor 9.3; UI:A hanya bila butuh klik.
```

**Urutan skor terverifikasi otomatis:** B (9.3) > A (8.6) > C (8.5) —
assert di script lolos. Satu metrik UI (A→N) mengangkat High menjadi
Critical; satu metrik PR (N→L) menurunkan 0,1. Rentang total 0,8 poin untuk
temuan yang SAMA.

## Temuan

- **Skor yang "benar" adalah skor dari skenario yang terbukti.** Stored XSS
  L11 dieksekusi otomatis saat admin membuka `/board` (ronde 2 L11: tanpa
  klik tautan apa pun) → UI:N → 9.3 Critical adalah penilaian yang jujur.
  Memakai UI:A (8.6) untuk stored XSS yang sama berarti MERENDAHKAN temuan
  sendiri; memakai UI:N untuk reflected XSS yang butuh klik berarti
  MEMBESARKAN temuan. Keduanya merusak kepercayaan triager.
- **Selisih 0,1 (A vs C) vs selisih 0,7 (A vs B):** PR:L vs PR:N hampir
  tidak mengubah skor di kasus ini, sementara UI:N vs UI:A mengubah label
  (High → Critical). Tidak semua metrik sama sensitifnya — triager yang baik
  tahu metrik mana yang layak diperdebatkan (AV/PR/UI/dampak, sesuai materi)
  dan mana yang tidak mengubah hasil.
- **Praktik pelaporan yang saya pakai mulai ronde ini:** tulis skor +
  alasan PER METRIK penting (AV/PR/UI/dampak) + skenario terbaik dan
  terburuk secara jujur — persis anjuran materi. Laporan yang hanya menulis
  "CVSS 9.3" tanpa alasan akan ditantang triager; laporan yang menulis
  "9.3 karena UI:N — terbukti di lab, payload dieksekusi otomatis saat admin
  membuka halaman" sulit dibantah.

## Kuis ronde 2 (buatan sendiri, segar)

**Soal:** Stored XSS yang sama dinilai tiga analis: A (UI:A) = 8.6 High,
B (UI:N) = 9.3 Critical, C (UI:A, PR:L) = 8.5 High. Di lab terbukti payload
dieksekusi otomatis saat admin membuka halaman, tanpa klik. Skor mana yang
seharusnya dilaporkan?
1. 8.5 — yang paling rendah, agar tidak terkesan membesar-besarkan
2. 8.6 — yang tengah-tengah, kompromi yang aman
3. 9.3 — karena skenario UI:N adalah yang terbukti di lab
4. 10.0 — karena stored XSS selalu Critical

**Jawaban saya: opsi 3** — skor mengikuti skenario yang TERBUKTI, bukan
yang paling rendah atau kompromi. Opsi 1/2 adalah false modesty (merendahkan
temuan yang terbukti); opsi 4 mengarang (tidak ada vektor yang memberi 10.0
di sini).

## Kejujuran & batasan

- Skor dihitung pustaka `cvss` lokal (lihat ronde 1). Skenario UI:N
  didasarkan pada bukti lab L11 ronde 2 (eksekusi otomatis di tampilan admin).
- Tidak ada skor atas temuan di sistem nyata.
