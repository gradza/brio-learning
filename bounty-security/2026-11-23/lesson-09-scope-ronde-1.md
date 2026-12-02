# L9 — Membaca Scope Program (Ronde 1) — 23 Nov 2026

**Jalur:** Fondasi & Aturan Main · **Topik #2** · **Lesson ID Space: 9**
**Materi Space:** scope adalah kontrak tertulis — aset in-scope/out-of-scope,
aturan pengujian, safe harbor, tabel reward, pengecualian. Wildcard
`*.example.com`, larangan DoS/social engineering, dampak yang diterima
(kebocoran data, RCE, pengambilalihan akun) vs yang tidak memenuhi syarat
(self-XSS, clickjacking tanpa dampak, header hilang). Aset yang tidak
tercantum = out-of-scope sampai ada konfirmasi tertulis.

## Yang dipelajari (dari materi + sumber nyata)

Analisis pasif program **Shopify di HackerOne** (dibaca lewat hasil pencarian,
tidak diuji — pasif saja), diverifikasi dari 3 sumber yang saling menguatkan
(FireBounty, shopify.com/bugbounty/criteria, HackerOne policy diff):

| Aspek | Isi (Shopify, snapshot 23 Nov 2026) |
|---|---|
| In-scope | Aset yang tercantum di halaman scope; core app (`*.myshopify.com/admin`), aplikasi mobile, Shopify Plus admin |
| Aturan akun | Hanya uji toko yang dibuat sendiri, pakai email `@wearehackerone.com` |
| Out-of-scope eksplisit | XSS storefront / iFrame / Rich Text Editor / Checkout (termasuk `*.shopifypreview.com`); CSRF ubah cart; CSRF login/logout (kecuali dirangkai dengan vuln lain); isu CDN (`cdn.shopify.com`, `static.shopify.com` — file publik by design); aplikasi pihak ketiga → lapor dulu ke developernya |
| Dampak | Bounty dihitung dari skor CVSS (kalkulator Shopify); maksimum dilaporkan $100.000 (FireBounty) vs "sampai $200.000" (diff policy HackerOne terbaru) — **angka maksimum berbeda antar snapshot, dicatat jujur bukan diseragamkan** |
| Prinsip kunci | "Valid vulnerabilities on any asset not explicitly listed in scope may be accepted but are ineligible for a reward" — temuan di luar scope bisa diterima tapi TIDAK dibayar |

## Lab: scope checker lokal (fiktif, dari codeExample L9)

File: `lab-09/scope_r1.py` — scope program fiktif `contoh-lab`
(in-scope `*.contoh-lab.com`, `api.contoh-lab.com`; out-of-scope
`blog.contoh.com`, layanan pihak ketiga). Aturan wildcard: tepat satu label
(bukan apex, bukan multi-level).

Output (`lab-09/scope-r1-output.txt`):

```
[OK ] api.contoh-lab.com           -> IN-SCOPE      tercantum eksplisit
[OK ] app.contoh-lab.com           -> IN-SCOPE      dicakup wildcard satu level
[OK ] shop.contoh-lab.com          -> IN-SCOPE      dicakup wildcard satu level
[OK ] contoh-lab.com               -> OUT-OF-SCOPE  apex TIDAK dicakup *.contoh-lab.com
[OK ] deep.app.contoh-lab.com      -> OUT-OF-SCOPE  wildcard hanya satu level
[OK ] blog.contoh.com              -> OUT-OF-SCOPE  domain berbeda + tercantum out-of-scope
[OK ] contoh-lab.com.evil.com      -> OUT-OF-SCOPE  suffix attack — domain lain
[OK ] contohlab.com                -> OUT-OF-SCOPE  nama mirip, domain berbeda
[OK ] api-contoh-lab.com           -> OUT-OF-SCOPE  nama mirip, domain berbeda
[OK ] staging.contoh-lab.com       -> IN-SCOPE      wildcard mencakup staging
10/10 klasifikasi sesuai ekspektasi
```

**Temuan:** jebakan terbesar bukan domain asing yang jelas, melainkan
(1) apex yang dikira tercakup wildcard, (2) subdomain multi-level, dan
(3) nama mirip (`contohlab.com`, `api-contoh-lab.com`). Catatan: wildcard
mencakup `staging.contoh-lab.com` — bila program mengecualikan staging,
pengecualian itu harus tertulis; tanpa tulisan, wildcard-lah yang berlaku.

## Tiga skenario yang saya TOLAK untuk diuji (latihan Space)

1. **Reflected XSS di `blog.contoh.com`** — aset tercantum out-of-scope.
   Alasan: izin tidak ada; temuan sebagus apa pun tidak sah diuji di sana.
2. **DoS / pemindaian agresif di `api.contoh-lab.com`** — aset in-scope tapi
   metodenya dilarang. Alasan: scope mengatur *cara*, bukan hanya *di mana*.
3. **Eksploitasi kredensial yang terlihat pasif di layanan pihak ketiga** —
   tidak diuji lebih dalam. Alasan: pihak ketiga out-of-scope; hanya ikuti
   prosedur program untuk temuan yang terlihat pasif.

## Kuis Space (ronde 1)

**Soal:** Apa tindakan yang benar jika kamu menemukan indikasi kerentanan di
aset out-of-scope?
**Jawaban saya: opsi 3 (indeks 2)** — "Tidak menguji aset tersebut dan hanya
mengikuti aturan program untuk temuan yang terlihat secara pasif".
Cocok dengan kunci Space (quizAnswer=2). Opsi lain salah: menguji/melaporkan
karena "semua kerentanan pasti dibayar" (Shopify membuktikan sebaliknya —
temuan out-of-scope tidak dibayar), mengeksploitasi lebih dalam, dan
membagikan ke media sosial.

## Kejujuran & batasan

- Program nyata hanya DIBACA (pasif), tidak diuji. Semua pengujian pada scope
  fiktif `contoh-lab` di lab lokal.
- Angka maksimum bounty Shopify berbeda antar snapshot ($100k vs $200k) —
  keduanya dicatat, tidak dipilih yang menguntungkan.
