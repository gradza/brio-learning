# L16 — Severity Web2: CVSS 4.0 (Ronde 1) — 23 Nov 2026

**Jalur:** Triage, Laporan & Validasi · **Topik #2** · **Lesson ID Space: 16**
**Materi Space:** CVSS 4.0 mengukur keparahan TEKNIS (bukan harga bounty).
Metrik Base: AV (Attack Vector), AC, AT, PR, UI, dampak VC/VI/VA (sistem
rentan) dan SC/SI/SA (sistem berikutnya). Skor 0,0–10,0: None/Low/Medium/
High/Critical. Triager menilai apakah skenario realistis dan dapat
direproduksi — bukan hanya membaca angka kalkulator. CVSS ≠ tabel severity
program (konteks bisnis ikut menentukan).

## Lab: pustaka `cvss` (pip) — implementasi spesifikasi FIRST

File: `lab-16/cvss_lab.py`. Skor dihitung lokal dengan pustaka `cvss` 3.6
(yang mengimplementasikan formula resmi FIRST); kalkulator NVD/FIRST tidak
dapat dibuka tanpa browser — dicatat jujur. Output
(`lab-16/cvss-output.txt`):

```
== RONDE 1: tiga temuan lab ==
  Stored XSS (lab L11)
    CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:A/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N
    -> 8.6 (High) | AV:N (lewat jaringan) PR:N (tanpa akun) UI:A (korban buka halaman) VC/VI/VA:H (sesi korban)
  BOLA baca profil (lab L13)
    CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N
    -> 7.1 (High) | AV:N PR:L (butuh akun user biasa — token valid) UI:N (tanpa interaksi korban) VC:H (data orang lain)
  IDOR baca pesanan (lab L12)
    CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:L/VI:N/VA:N/SC:N/SI:N/SA:N
    -> 5.3 (Medium) | AV:N PR:L UI:N VC:L (satu pesanan per ID — dampak terbatas per objek)
  verifikasi codeExample L16: 8.6 High — COCOK
```

## Temuan

- **Vektor contoh dari materi terverifikasi persis: 8.6 High.** Ini bukan
  angka yang saya karang — pustaka yang sama menghitungnya dari vektor yang
  sama. Kepercayaan pada skor dimulai dari verifikasi seperti ini.
- **PR dan UI yang membedakan skor:** BOLA (PR:L, UI:N) = 7.1 vs stored XSS
  (PR:N, UI:A) = 8.6. BOLA butuh akun penyerang (PR:L menurunkan skor) tapi
  tidak butuh interaksi korban (UI:N menaikkan); stored XSS sebaliknya.
  Dua metrik ini adalah yang paling sering diperdebatkan dengan triager —
  dan keduanya harus dibuktikan di lab (apakah penyerang butuh akun? apakah
  korban harus klik?), bukan diasumsikan.
- **VC:L vs VC:H adalah soal cakupan dampak:** IDOR pesanan (5.3 Medium)
  hanya membocorkan SATU pesanan per ID (VC:L), sementara BOLA profil
  membocorkan seluruh data profil (VC:H). Menilai dampak per objek vs per
  sistem adalah inti triase (bandingkan L8 Hari-1: dampak harus dibuktikan
  dengan skenario realistis).

## Kuis Space (ronde 1)

**Soal:** Dalam CVSS 4.0, apa yang dinilai oleh metrik Attack Vector (AV)?
**Jawaban saya: opsi 3 (indeks 2)** — "Dari mana serangan dapat dilakukan,
misalnya Network, Adjacent, Local, atau Physical". Cocok dengan kunci Space
(quizAnswer=2). Opsi lain salah: jumlah pengguna (bukan metrik Base), interaksi
korban (itu UI), harga bounty (CVSS bukan harga).

## Kejujuran & batasan

- Skor dihitung dengan pustaka `cvss` 3.6 lokal (bukan kalkulator web
  NVD/FIRST — tidak dapat dibuka tanpa browser). Pustaka mengimplementasikan
  spesifikasi FIRST; vektor contoh materi terverifikasi 8.6 High sebagai
  jangkar kebenaran.
- Semua temuan berasal dari lab lokal (L11/L12/L13); tidak ada skor atas
  temuan di sistem nyata.
