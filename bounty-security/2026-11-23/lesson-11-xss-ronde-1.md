# L11 — XSS Reflected & Stored (Ronde 1) — 23 Nov 2026

**Jalur:** Web — Injeksi & XSS · **Topik #2** · **Lesson ID Space: 11**
**Materi Space:** XSS terjadi saat input dipantulkan tanpa encoding sesuai
konteks. Reflected (parameter URL, butuh klik korban) vs stored (tersimpan di
server, menyerang tiap pengunjung). Konteks menentukan payload: HTML
(`<script>alert(1)</script>`), atribut (`" onmouseover="alert(1)`),
JavaScript (`';alert(1);//`). Pencegahan: output encoding sesuai konteks,
CSP, cookie HttpOnly + SameSite.

## Lab: 3 konteks + varian fixed, eksekusi BENAR-BENAR dibuktikan

File: `lab-11/xss_app.py` (server lokal port 18093) +
`lab-11/verify_xss.js` (verifier **jsdom** — DOM sungguhan di Node, bukan
tebak-tebakan string). Payload memakai marker `window.__x=N` (jsdom tidak
punya `alert`); untuk payload atribut, event didispatch seperti korban
sungguhan (`mouseover`, `focus()`).

Output (`lab-11/verify-output.txt`):

```
== RONDE 1: reflected 3 konteks (vuln) ==
[EXECUTED] HTML <script>window.__x=1</script> -> __x=1
[EXECUTED] ATTR " onmouseover (dispatch mouseover) -> __x=5
[EXECUTED] ATTR " autofocus onfocus (focus()) -> __x=6
[EXECUTED] JS ';window.__x=7;// -> __x=7
== RONDE 1: varian FIXED (harus blocked semua) ==
[blocked  ] FIXED HTML -> __x=undefined
[blocked  ] FIXED ATTR -> __x=undefined
[blocked  ] FIXED JS -> __x=undefined
```

**Pembuktian per konteks:**
- HTML: payload `<script>` dieksekusi langsung saat halaman dimuat.
- Atribut: payload `" onmouseover="...` keluar dari `value="..."` dan
  membentuk atribut event baru; eksekusi terjadi saat event didispatch —
  persis seperti korban menggerakkan mouse / fokus ke input.
- JavaScript: `';...;//` menutup string `var nama='...'`, menyisipkan
  pernyataan, dan mengomentari sisa baris.
- Fixed: `html.escape(quote=True)` untuk HTML/atribut dan escaping `\`/`'`
  untuk konteks JS — ketiga payload menjadi teks inert (`__x=undefined`).

## Temuan

- **Konteks adalah segalanya:** payload yang sama (`<script>...`) hanya
  bekerja di konteks HTML; di konteks atribut ia tidak keluar dari tanda
  kutip dan tidak dieksekusi. Memilih payload tanpa tahu konteks = menembak
  buta (pelajaran materi yang terbukti, bukan dihafal).
- **Encoding harus sesuai konteks:** `html.escape` memperbaiki HTML dan
  atribut, tapi konteks JS butuh escaping JS sendiri — satu fungsi encoding
  tidak cukup untuk semua konteks.

## Kuis Space (ronde 1)

**Soal:** Payload mana yang paling tepat untuk keluar dari konteks atribut
`value="..."`?
**Jawaban saya: opsi 3 (indeks 2)** — `" onmouseover="alert(1)`.
Cocok dengan kunci Space (quizAnswer=2). Opsi 1 (`<script>...`) tidak keluar
dari atribut; opsi 2 (`'-alert(1)-'`) bukan sintaks pemutus atribut;
opsi 4 (`alert(1)`) hanya teks biasa — terbukti juga di kontrol negatif
ronde 3 (teks `alert(1)` tanpa konteks eksekusi = blocked).

## Kejujuran & batasan

- **PortSwigger Academy tidak dipakai** (butuh browser, tidak tersedia bagi
  subagent) — dipakai lab lokal dengan pola yang sama + jsdom sebagai DOM
  sungguhan. Bukan klaim menyelesaikan lab PortSwigger.
- **Keterbatasan jsdom (jujur):** event handler berbasis resource
  (`<img onerror>`, `<svg onload>`) TIDAK terpicu di jsdom (tidak ada loading
  resource) — karena itu pembuktian memakai `<script>` dan dispatch event
  eksplisit pada konteks atribut. Payload `onerror`/`onload` tetap dicatat
  sebagai payload valid di browser sungguhan, tapi TIDAK diklaim terbukti di
  lab ini.
- Semua target lokal (127.0.0.1:18093); tidak ada payload yang dikirim ke
  situs nyata.
