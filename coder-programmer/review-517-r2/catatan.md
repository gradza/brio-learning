# Review 517 ronde 2 — OWASP API: serang-dan-perbaiki endpoint pencarian/login

ReviewId 386. Latihan: `main.py` (stdlib + SQLite in-memory), endpoint tiruan
pencarian user dan update profil dalam dua versi — rentan (demo lokal saja)
vs aman. Dijalankan sampai PASS.

## Tabel payload / sebelum / sesudah / status

| # | Payload | Sebelum (rentan) | Sesudah (aman) | Status aman |
|---|---|---|---|---|
| 1 | `' OR '1'='1` (SQL injection) | Query gabung string menjadi `... WHERE nama = '' OR '1'='1'` → **3 baris bocor** (semua user) | Parameterized query `WHERE nama = ?` memperlakukan payload sebagai teks biasa → **0 baris** | 200 |
| 2 | `<script>alert(1)</script>` (XSS reflected) | Dipantulkan mentah ke HTML: `<p>Hasil untuk: <script>alert(1)</script></p>` | Di-escape `html.escape`: `&lt;script&gt;alert(1)&lt;/script&gt;` | 200 |
| 3 | Tipe salah: `{"$ne": null}`, `["andi"]`, `123`, `null` | (tidak divalidasi — di API NoSQL pola `{"$ne": null}` klasik untuk bypass login) | Validasi tipe di server: bukan string → ditolak | **400** |
| 4 | Field ekstra `{"nama": "andi", "isAdmin": true, "is_admin": 1}` (mass assignment) | Semua field ditulis → `is_admin` user 1 berubah 0 → **1** (naik hak) | Allowlist field `{nama, email}` saja; `isAdmin`/`is_admin` diabaikan dan dilaporkan di `field_diabaikan`, `is_admin` tetap 0 | 200 |
| — | Request normal `q="andi"` | 1 baris | 1 baris (`[EMAIL-REDACTED]`) | 200 |

## Penjelasan

- **Parameterized query / prepared statement** memisahkan kode SQL dari data:
  driver mengirim nilai sebagai parameter, jadi tanda kutip di payload tidak
  pernah bisa mengubah struktur query. Ini pertahanan utama SQL injection —
  bukan menyaring kata kunci seperti `OR` (mudah diakali) dan bukan escape
  manual.
- **Validasi tipe di server** menutup kelas serangan "tipe tak terduga":
  klien bisa mengirim objek/array di tempat string, dan di stack NoSQL itu
  berubah jadi operator query. Server tidak boleh percaya tipe dari JSON.
- **Allowlist field** (bukan denylist) untuk update: hanya field yang memang
  boleh diubah klien yang ditulis. Field sensitif seperti `is_admin` tidak
  perlu "dilarang satu-satu" — ia cukup tidak masuk daftar boleh, sehingga
  field sensitif baru di masa depan otomatis aman.
- **Escape output** sesuai konteks (HTML) mencegah XSS reflected; data yang
  dipantulkan tidak boleh ditafsirkan browser sebagai markup.
- Versi rentan di `main.py` hanya untuk demonstrasi lokal terhadap database
  in-memory sekali pakai; pola gabung-string seperti itu tidak boleh ada di
  kode produksi.

## Kuis

Soal: query SQL yang digabung dengan teks dari pengguna — apa perbaikan yang benar?
**Jawaban: indeks 2 — parameterized/prepared statement + validasi di server.**
Alasan: akar masalahnya adalah data pengguna ditafsirkan sebagai kode SQL;
parameterized query membuat data tetap data. Validasi server (tipe, panjang,
format) adalah lapisan tambahan, sedangkan menyaring/meng-escape manual atau
mengandalkan validasi di klien saja tidak menutup celahnya, karena penyerang
mengirim request langsung ke API tanpa lewat UI.
