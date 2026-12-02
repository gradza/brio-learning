# L11 — XSS Reflected & Stored (Ronde 3) — 23 Nov 2026

**Jalur:** Web — Injeksi & XSS · **Topik #2** · **Lesson ID Space: 11**
**Sudut baru ronde 3:** filter bypass — ketika server memfilter kata
`script`, payload naive gagal dan payload yang memahami filter lolos.
Plus kontrol negatif (teks `alert(1)` tanpa konteks eksekusi).

## Lab

File yang sama: `lab-11/verify_xss.js` (bagian filter-bypass).

Output (`lab-11/verify-output.txt`):

```
== RONDE 3: filter-bypass — payload gagal vs berhasil ==
  filter naive: <sscriptcript>window.__x=11</sscriptcript>  ->  <script>window.__x=11</script>
[EXECUTED] FILTER-BYPASS hasil filter naive (harus EXECUTED) -> __x=11
[blocked  ] NEGATIF: teks biasa 'alert(1)' tanpa konteks eksekusi -> __x=undefined
```

## Koreksi atas draf awal (kesalahan saya sendiri, ditemukan oleh run)

Draf pertama memakai payload "klasik" `<scr<script>ipt>` — dan run
MEMBUKTIKAN payload itu salah: setelah filter menghapus substring `script`
sekali, hasilnya `<scr<>ipt>` (blocked, `__x=undefined`), BUKAN `<script>`.
Saya salah mengingat bentuk klasiknya. Bentuk yang benar adalah
`<sscriptcript>`: `<s` + `script` + `cript>` → setelah strip `script` →
`<script>`. Setelah koreksi, filter naive menghasilkan
`<script>window.__x=11</script>` dan `[EXECUTED] __x=11`.
Pelajaran: **jangan percaya payload dari ingatan — jalankan dan lihat
hasilnya.** Filter yang menghapus substring justru menciptakan tag yang
diinginkan penyerang; filter daftar-hitam (blacklist) rapuh secara
struktural — pertahanan yang benar adalah encoding sesuai konteks (ronde 1),
bukan memblokir kata.

**Kontrol negatif:** teks biasa `alert(1)` (tanpa tag/event) yang direfleksikan
di konteks HTML tetap `blocked` — membuktikan verifier membedakan "teks yang
mengandung kata alert" dari "kode yang dieksekusi". Tanpa kontrol ini,
klaim EXECUTED di atas tidak berarti.

## Temuan

- Filter blacklist bisa DIBALIK: semakin agresif filter menghapus, semakin
  banyak celah kombinatorial yang terbuka (`<sscriptcript>`,
  variasi huruf besar, encoding ganda). Setiap perilaku filter butuh strategi
  bypass berbeda (sesuai materi: kenali dulu perilaku filternya).
- **Tiga payload gagal vs berhasil di ronde ini:** `<scr<script>ipt>` (gagal,
  draf salah), `<sscriptcript>` pasca-filter (berhasil), `alert(1)` polos
  (gagal — bukan payload). Membedakan ketiganya adalah inti pengujian XSS.

## Kuis ronde 3 (buatan sendiri, segar)

**Soal:** Server menghapus substring `script` dari input (sekali, global).
Payload mana yang lolos menjadi tag `<script>` utuh?
1. `<scr<script>ipt>alert(1)</script>` — setelah strip menjadi `<scr<>ipt>...`
2. `<sscriptcript>alert(1)</sscriptcript>` — setelah strip menjadi `<script>alert(1)</script>`
3. `<script>alert(1)</script>` — langsung diblokir total oleh filter
4. `alert(1)` — teks biasa tanpa tag

**Jawaban saya: opsi 2** — terbukti di lab: `<sscriptcript>` → strip →
`<script>`, `[EXECUTED] __x=11`. Opsi 1 terbukti GAGAL di run pertama
(`<scr<>ipt>`).

## Kejujuran & batasan

- Filter disimulasikan di verifier (string replace), bukan di server lab —
  karena lab ini menguji LOGIKA bypass, bukan implementasi filter server.
  Dicatat jujur: server `/search` tidak punya filter; yang diuji adalah
  hasil pasca-filter di DOM.
- Batasan jsdom (ronde 1) tetap berlaku; tidak ada pengujian ke situs nyata.
