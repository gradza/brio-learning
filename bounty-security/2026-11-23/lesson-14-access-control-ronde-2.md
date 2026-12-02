# L14 — Access Control & Incomplete Path (Ronde 2) — 23 Nov 2026

**Jalur:** Smart Contract & Web3 · **Topik #2** · **Lesson ID Space: 14**
**Sudut baru ronde 2:** (a) Token dengan TIGA fungsi saudara — `mint()`
terbuka, `burn()` terlindungi, `setOwner()` terbuka; (b) sudut proxy —
`initialize()` implementation contract bisa dipanggil langsung penyerang;
(c) artefak urutan pengujian yang ditemukan dan diperbaiki.

## Lab

File yang sama: `lab-14/simulate.py`. Output (`lab-14/simulate-output.txt`):

```
== RONDE 2: Token + proxy initialize ==
  mint oleh attacker: OK — totalSupply 11000 (inflasi tanpa batas)
  burn oleh attacker (instance segar): REVERT (bukan owner) — satu-satunya fungsi yang dilindungi
  setOwner oleh attacker: OK — owner kini 0xAttacker (pengambilalihan)
  burn oleh attacker SETELAH merebut owner: OK — benar, karena ia kini owner (dampak lanjutan setOwner)
  initialize implementation oleh attacker: OK — owner implementation = 0xAttacker
```

## Temuan

- **Tiga fungsi, tiga nasib — dalam SATU kontrak.** `mint()` terbuka →
  attacker mencetak 10.000 token (totalSupply 1.000 → 11.000, inflasi tanpa
  batas). `burn()` terlindungi → revert. `setOwner()` terbuka → attacker
  menjadi owner. Satu kontrak bisa sekaligus "aman di satu fungsi, bobol di
  dua fungsi" — audit yang hanya memeriksa fungsi yang jelas-jelas sensitif
  (`withdraw`, `burn`) akan melewatkan fungsi administratif (`setOwner`).
- **Rantai dampak (chaining):** `setOwner` yang terbuka membuat `burn` yang
  tadinya aman menjadi bisa dipanggil attacker — karena setelah merebut
  owner, SEMUA fungsi `onlyOwner` terbuka untuknya. Satu celah incomplete
  path mengalahkan semua modifier lain. Inilah mengapa temuan ini dinilai
  High: dampaknya bukan satu fungsi, melainkan seluruh kontrol akses.
- **Proxy: `initialize()` adalah `setOwner` yang tersamar.** Implementation
  contract di belakang proxy bisa dipanggil LANGSUNG (bukan lewat proxy) —
  attacker menginisialisasi implementation dengan dirinya sebagai owner.
  Pola ini nyata di audit (fungsi init yang lupa dilindungi / dipanggil dua
  kali).
- **Artefak urutan pengujian (kesalahan saya, ditemukan oleh run):** run
  pertama menguji `burn` oleh attacker SETELAH `setOwner` — hasilnya OK dan
  saya hampir mencatat "burn rentan". Itu SALAH: burn lolos karena attacker
  sudah menjadi owner, bukan karena burn tidak terlindungi. Perbaikan: uji
  `burn` pada instance SEGAR sebelum `setOwner` → REVERT (benar). Pelajaran:
  state yang bermutasi antar-pengujian bisa membalik kesimpulan; uji fungsi
  sensitif pada state segar atau urutkan pengujian dengan sadar.

## Kuis ronde 2 (buatan sendiri, segar)

**Soal:** Dalam satu kontrak, `mint()` tanpa modifier, `burn()` dengan
`onlyOwner`, `setOwner()` tanpa modifier. Apa dampaknya?
1. Hanya `mint()` berbahaya; `burn()` dan `setOwner()` aman karena jarang dipakai
2. Siapa pun bisa mencetak token tanpa batas DAN merebut kepemilikan — lalu semua fungsi onlyOwner terbuka untuknya
3. Tidak ada dampak — `mint()` tanpa modifier hanya bisa dipanggil owner secara default
4. Hanya `burn()` berbahaya karena mengurangi supply

**Jawaban saya: opsi 2** — terbukti di lab: mint 10.000 oleh attacker,
setOwner merebut owner, lalu burn (yang tadinya revert) menjadi OK.
Opsi 3 salah total: tanpa modifier berarti siapa pun bisa memanggil.

## Kejujuran & batasan

- Simulasi Python (forge/solc tidak tersedia) — lihat ronde 1. Tidak ada
  transaksi mainnet; semua angka fiktif.
- Artefak urutan pengujian dicatat jujur di atas (run pertama sempat
  mencatat kesimpulan yang salah; diperbaiki dengan instance segar).
