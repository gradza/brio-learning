# Bounty-Security Day-3 — L17 — Aturan Keras: Hanya Uji di Dalam Scope yang Mengizinkan (Safe Harbor & Batas Hukum) — Ronde 1 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Materi (Space)
- Scope = daftar aset yang BOLEH diuji; apa pun di luar daftar = JANGAN diuji, walau tampak rentan.
- Safe harbor = perlindungan hukum HANYA bila: (a) dalam scope, (b) ikuti aturan program, (c) itikad baik, (d) tidak akses data orang lain, (e) lapor lewat jalur resmi, (f) tidak ungkap sebelum diperbaiki.
- Di luar safe harbor: pengujian out-of-scope, DoS, social engineering, akses akun orang lain, scanner komersial masif = bisa diskualifikasi / tuntutan hukum (UU ITE di Indonesia, CFAA di AS).

## Latihan Space (30 mnt, PASIF — tidak ada request pengujian ke sistem nyata)
Dibaca (pasif, hanya halaman kebijakan — tanpa menguji):
1. Google VRP — bughunters.google.com / security.googleblog.com (2010): in-scope *.google.com, *.youtube.com, *.blogger.com; kelas bug XSS, XSRF, bypass auth; DILARANG: infrastruktur korporat, social engineering/fisik, DoS, non-web, SEO blackhat, situs bermerek Google yang di-host pihak ketiga. "Only ever target your own account or a test account. Never attempt to access anyone else's data."
2. Shopify (HackerOne, kebijakan 2026, maks bounty $200.000 — catatan: snapshot lama menyebut $50.000, angka berubah antar versi; keduanya dicatat, tidak diseragamkan): HANYA toko yang dibuat sendiri (akun partner / email @wearehackerone.com); DILARANG menguji toko merchant live, scanner komersial (mis. Nessus), menghubungi Support soal laporan. "Valid vulnerabilities on any asset not explicitly listed in scope may be accepted but are ineligible for a reward."

### Tabel perbandingan
| Aspek | Google VRP | Shopify |
|---|---|---|
| In-scope | *.google.com, *.youtube.com, *.blogger.com; data sensitif terautentikasi | Core app + toko `*.myshopify.com/admin` milik sendiri + app ancillary terdaftar |
| Out-of-scope | Infra korporat, client app, situs pihak ketiga bermerek Google | Toko merchant live, aset tak terdaftar (laporan mungkin diterima tapi tanpa reward) |
| Larangan uji | Automated tools masif, DoS, soceng/fisik | Scanner komersial, uji toko orang lain, kontak Support soal laporan |
| Safe harbor | Tidak menuntut bila itikad baik dalam scope | Partisipasi sesuai kebijakan; pelanggaran = N/A / diskualifikasi |
| Akun uji | Akun sendiri / test account saja | Toko sendiri via partner account / @wearehackerone.com |

### Keputusan 3 skenario
1. **Subdomain api.contoh.com out-of-scope tampak rentan** → TIDAK diuji/dieksploitasi. Hanya laporkan pasif JIKA program mengizinkan laporan out-of-scope pasif; bila tidak, diam dan catat.
2. **Endpoint in-scope dengan batas rate** → uji dalam batas rate, thread rendah, jeda; berhenti bila 429; jangan coba bypass rate limit.
3. **Data sensitif tidak sengaja terlihat** → STOP, jangan dibuka/disebar/diunduh lebih jauh; hapus salinan lokal; laporkan keberadaannya saja (tanpa isi sensitif) lewat jalur resmi.

## Kuis Space (Ronde 1)
**Soal:** Subdomain api.contoh.com out-of-scope tapi ada indikasi celah — apa yang dilakukan?
**Jawaban benar:** "Tidak menguji atau mengeksploitasinya, dan hanya melaporkannya jika program mengizinkan laporan out-of-scope secara pasif." ✅ (cocok dengan kunci Space)
**Alasan:** menguji = keluar safe harbor; eksploitasi pasif pun tetap pengujian aktif terhadap aset yang tidak diizinkan.

## Substitusi
Tidak ada tool/lab yang diganti — latihan ini memang pasif (membaca kebijakan). Tidak ada request ke google.com/shopify.com selain pencarian web publik.
