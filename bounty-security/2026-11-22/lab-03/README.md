# LAB-03 — SQL injection (union / error-based / blind boolean & time)

Bounty-Security Hari-1, Lesson 3 — Ronde 1.
**Hanya localhost. Aplikasi + database milik sendiri. Tidak ada target luar.**

## File

| File | Isi |
|---|---|
| `app.py` | Aplikasi toko rentan (Python stdlib `http.server` + `sqlite3`), port `127.0.0.1:8765`. Sengaja rentan: query pencarian pakai konkatenasi string, error DB dibocorkan verbatim (HTTP 500). Endpoint `/aman` adalah pembanding berparameter. |
| `exploit.py` | Pembuktian lewat HTTP saja (urllib, tanpa akses DB langsung): baseline, union-based, error-based, blind boolean (binary search), time-based (bonus), pembanding `/aman`. Semua assert harus lulus. |
| `lab.db` | Database SQLite lab (dibuat ulang tiap `app.py` start). Tabel: `products`, `users` (dummy), `secrets` (dummy). |

## Cara menjalankan

```bash
python3 app.py        # terminal 1 — http://127.0.0.1:8765/
python3 exploit.py    # terminal 2 — semua pembuktian, exit 0 bila lulus
```

## Hasil run (22 Nov 2026, ~10:20 WIB)

Semua pembuktian lulus — lihat output lengkap di
`../lesson-03-sqli-ronde-1.md` bagian 2, atau jalankan ulang `exploit.py`.

Ringkasan: union mengekstrak `users` + `secrets`; error-based membocorkan
`S3cr3t-L4b-2026` di dalam teks error HTTP 500; blind boolean mengekstrak
secret yang sama karakter-per-karakter (binary search, 15 karakter);
time-based membedakan kondisi benar (0,80 dtk) vs salah (0,00 dtk);
`/aman` (parameterized query) membuat semua payload gagal total.

## Ronde 2 — blind time-based di endpoint buta total (22 Nov 2026, ~10:35 WIB)

Lab PortSwigger "Blind SQL injection with time delays" butuh browser,
jadi dikerjakan versi LOKAL-nya di aplikasi ini (substitusi dicatat jujur
di `../lesson-03-sqli-ronde-2.md`).

| File baru | Isi |
|---|---|
| `app_r2.py` | Sama seperti `app.py` tapi port `127.0.0.1:8766`, plus endpoint baru `/blind` (rentan tapi BUTA TOTAL: respons selalu HTTP 200, body byte-identik 488 byte, error ditelan) dan `/blind-aman` (pembanding berparameter + respons identik). |
| `exploit_r2.py` | Pembuktian ronde 2 lewat HTTP saja (urllib, TANPA sqlmap): baseline identik, konfirmasi delay, UNION gagal, error-based gagal, ekstraksi manual 3 karakter pertama password administrator, pembanding `/blind-aman`. Semua assert lulus (exit 0). |
| `exploit-r2-output.txt` | Output lengkap run `exploit_r2.py` (118 baris, termasuk tiap percobaan + waktunya). |

```bash
python3 app_r2.py     # terminal 1 — http://127.0.0.1:8766/
python3 exploit_r2.py # terminal 2 — semua pembuktian ronde 2, exit 0 bila lulus
```

Ringkasan: baseline `q=Kopi`, `' AND 1=1--`, `' AND 1=2--` ketiganya HTTP 200,
488 byte, body byte-identik; delay kondisional 1=1 → 1,01 dtk vs 1=2 → 0,00 dtk;
UNION dan error-based gagal total (respons tetap 200 + identik, tidak ada data
bocor); ekstraksi manual 52 request, hanya 3 yang lambat (1,00 dtk) —
posisi 1='s', 2='3', 3='c' → **s3c**, cocok dengan `s3cure-admin-99` yang
terbukti lewat UNION di ronde 1; `/blind-aman` instan (0,00 dtk) untuk
payload yang sama.

## Ronde 3 — blind boolean di endpoint conditional-response (22 Nov 2026, ~10:55 WIB)

Lab PortSwigger "Blind SQL injection with conditional responses" butuh browser,
jadi dikerjakan versi LOKAL-nya di aplikasi ini (substitusi dicatat jujur
di `../lesson-03-sqli-ronde-3.md`).

| File baru | Isi |
|---|---|
| `app_r3.py` | Port `127.0.0.1:8767`, plus endpoint baru `/blind-bool` (rentan tapi BLIND BOOLEAN: respons selalu HTTP 200, tanpa data dan tanpa error — satu-satunya sinyal adalah "Welcome back" MUNCUL bila query mengembalikan >= 1 baris, HILANG bila 0 baris), `/blind-bool-aman` (pembanding berparameter), serta `/blind` + `/blind-aman` ronde 2 yang dibawa supaya boolean vs time-based diukur di server/DB yang sama. |
| `exploit_r3.py` | Pembuktian ronde 3 lewat HTTP saja (urllib, TANPA sqlmap): kalibrasi oracle 1=1 vs 1=2, UNION gagal mengekstrak, error-based gagal, panjang password via oracle (15), ekstraksi manual password LENGKAP karakter demi karakter (tiap tebakan benar/salah dicatat), 1 karakter diulang time-based (sleep_ms 1000) untuk perbandingan, pembanding `/blind-bool-aman`. Semua assert lulus (exit 0). |
| `exploit-r3-output.txt` | Output lengkap run `exploit_r3.py` (430 baris, termasuk tiap percobaan + benar/salah). |

```bash
python3 app_r3.py     # terminal 1 — http://127.0.0.1:8767/
python3 exploit_r3.py # terminal 2 — semua pembuktian ronde 3, exit 0 bila lulus
```

Ringkasan: oracle terbukti (`' AND 1=1--` → Welcome back muncul, `' AND 1=2--`
→ hilang, keduanya HTTP 200, tanpa data/error); UNION dieksekusi tapi isinya
tidak tampil; error-based gagal (error ditelan); panjang password 15 via
`length(password)`; ekstraksi manual 283 request dalam 0,23 dtk — 268 salah +
15 benar — password lengkap **s3cure-admin-99** (3 karakter pertama: s3c,
cocok dengan ronde 1–2); 1 karakter diulang time-based: `'a'` → 0,00 dtk
(salah), `'s'` → 1,00 dtk (benar) — 2 tebakan time-based 1,00 dtk vs boolean
0,00 dtk; proyeksi ekstraksi penuh time-based ~15,23 dtk (75 dtk dengan
pg_sleep(5)); `/blind-bool-aman` instan + tanpa oracle kondisional.

## Substitusi yang dipakai (dicatat jujur)

- SQLite tidak punya `SLEEP()`/`pg_sleep()` → lab mendaftarkan fungsi SQL
  `sleep_ms(n)` (Python `time.sleep`) di `app.py` untuk demo time-based.
- SQLite tidak punya error `CAST(... AS int)` / `1/0` (keduanya
  mengembalikan NULL, bukan error) → error-based memakai `json_extract()`
  bawaan SQLite: path yang tidak valid menghasilkan error
  `bad JSON path: '<nilai>'`, sehingga nilai dari subquery muncul di pesan
  error. Ini padanan SQLite dari trik Postgres `CAST` / MySQL
  `extractvalue()` — mekanismenya sama (nilai ikut tercetak di error),
  primitifnya disesuaikan dengan engine.
- Tidak dipakai: sqlmap, Burp Suite. Semua payload manual + `urllib`.
