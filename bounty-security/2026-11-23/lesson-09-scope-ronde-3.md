# L9 — Membaca Scope Program (Ronde 3) — 23 Nov 2026

**Jalur:** Fondasi & Aturan Main · **Topik #2** · **Lesson ID Space: 9**
**Sudut baru ronde 3:** keputusan triase berbasis scope + scope yang BERUBAH
di tengah perburuan. Ronde 1–2 membuktikan klasifikasi aset; ronde ini
membuktikan keputusan: kapan LAPOR, kapan TOLAK, kapan PASIF-SAJA — dan apa
yang terjadi bila program mempersempit scope saat pengujian sedang berjalan.

## Lab

File: `lab-09/scope_r3.py` — 5 temuan hipotetis (fiktif) + 3 kasus perubahan
scope. Output (`lab-09/scope-r3-output.txt`):

```
=== Keputusan triase 5 temuan ===
F1 [IN-SCOPE] app.contoh-lab.com — Stored XSS di komentar, dieksekusi di akun korban
    -> LAPOR: in-scope via wildcard; dampak diterima (pengambilalihan akun)
F2 [OUT-OF-SCOPE] blog.contoh.com — Reflected XSS di parameter pencarian
    -> TOLAK: aset tercantum out-of-scope; tidak boleh diuji lebih dalam
F3 [OUT-OF-SCOPE] cdn.pihak-ketiga.net — Kredensial AWS terlihat di respons error publik
    -> PASIF-SAJA: temuan terlihat pasif -> ikuti prosedur program, jangan uji/eksploitasi
F4 [IN-SCOPE] api.contoh-lab.com — Header X-Frame-Options hilang, tanpa dampak terbukti
    -> TOLAK: in-scope tapi dampak tidak memenuhi syarat (header hilang saja)
F5 [IN-SCOPE] shop.contoh-lab.com — IDOR: pesanan user lain bisa dibaca
    -> LAPOR: in-scope via wildcard; dampak diterima (kebocoran data)

=== Perubahan scope tengah jalan ===
Program menghapus api.contoh-lab.com dari scope pada 23 Nov 12:00 WIB
T1 BOLA ditemukan & dilaporkan 11:00 WIB (SEBELUM perubahan)
    -> TETAP VALID: temuan dibuat saat aset masih in-scope; laporan sudah masuk
T2 BOLA baru ditemukan 13:00 WIB (SESUDAH perubahan), pengujian dimulai 12:30 WIB
    -> TOLAK + BERHENTI: pengujian dilakukan setelah aset keluar scope — pelanggaran
T3 Bukti lama (11:00) dipakai untuk klaim temuan baru yang berbeda
    -> TOLAK: temuan baru butuh pengujian baru, dan aset sudah out-of-scope

Konsistensi keputusan vs klasifikasi scope: OK
```

## Temuan

- **Dua sumbu keputusan, bukan satu:** (a) aset in/out-of-scope, (b) dampak
  memenuhi syarat atau tidak. F4 menunjukkan in-scope saja tidak cukup —
  header hilang tanpa dampak tetap ditolak. F2 menunjukkan temuan berdampak
  pun ditolak bila asetnya out-of-scope.
- **F3 adalah kasus paling halus:** kredensial terlihat tanpa request aktif
  (browsing biasa). Itu BUKAN pengujian — tapi langkah selanjutnya (menguji
  apakah kredensial itu hidup) ADALAH pengujian dan dilarang. Garisnya ada di
  antara "melihat" dan "menguji".
- **Scope bisa berubah; waktu adalah bukti.** T1 vs T2 dibedakan hanya oleh
  jam: temuan yang sama, nasib berbeda. Praktik yang benar: catat tanggal/jam
  baca scope dan jam pengujian di setiap laporan (seperti checklist ronde 1).
- **Bukti lama tidak bisa didaur ulang** (T3): setiap temuan baru butuh
  pengujian baru di scope yang berlaku saat itu.

## Kuis ronde 3 (buatan sendiri, segar)

**Soal:** Kamu menemukan BOLA di `api.contoh-lab.com` pada 11:00 WIB saat
aset itu masih in-scope, tapi baru sempat melaporkannya setelah program
menghapus aset itu dari scope pada 12:00 WIB. Apa yang benar?
1. Jangan laporkan — asetnya sudah out-of-scope
2. Laporkan seolah ditemukan setelah perubahan, agar tidak dipertanyakan
3. Laporkan dengan mencatat jam penemuan (11:00 WIB, saat masih in-scope)
4. Uji lebih dalam dulu untuk memperkuat bukti, baru laporkan

**Jawaban saya: opsi 3** — kejujuran waktu adalah buktinya: pengujian
dilakukan saat izin masih berlaku. Opsi 2 memalsukan kronologi, opsi 4
melakukan pengujian baru di luar scope, opsi 1 membuang temuan yang sah.
(Catatan: ini penilaian saya dari prinsip scope; program tertentu bisa
menentukan lain di aturannya — teks program selalu menang.)

## Kejujuran & batasan

- Semua temuan dan skenario fiktif; tidak ada pengujian nyata.
- Keputusan T1–T3 adalah penerapan prinsip umum (izin berlaku pada saat
  pengujian), bukan kutipan aturan program tertentu.
