# Putaran 2 — Menelusuri `dateutil.parser.parse` dari API Publik ke Implementasi Internal

**Pelajaran:** L8 System Design & Karier — Membaca Dokumentasi dan Source Code Orang Lain secara Sistematis
**Review ID:** 11 | **Putaran:** 2 dari 3 | **Tanggal:** 2026-11-20
**Pustaka:** `python-dateutil` 2.8.2 (dipakai untuk parsing tanggal; berbeda dari `requests` di putaran 1)
**Sumber asli (diunduh dengan curl, bukan karangan):**
- `https://github.com/dateutil/dateutil` — `src/dateutil/parser/_parser.py` (58 KB, tersimpan lokal sebagai `_parser.py`)
- `README.rst`, `docs/parser.rst` (dokumentasi parser memakai `automethod`, jadi dok resmi = docstring di kode)
- Verifikasi dijalankan: `review2_verifikasi_dateutil.py` → `review2_hasil-verifikasi.txt`

**Fungsi yang dilacak:** `dateutil.parser.parse(timestr, ...)` — fungsi publik yang paling sering dipakai.

## Pelacakan 3+ Level Pemanggilan

| Level | File & Fungsi | Input → Output | Validasi / Error di sini |
|---|---|---|---|
| 0 — API publik | `_parser.py:1264` `parse(timestr, parserinfo=None, **kwargs)` | `str` + kwargs → `datetime` (atau tuple jika `fuzzy_with_tokens`) | Tidak ada validasi sendiri; hanya delegasi: `parser(parserinfo).parse(...)` atau `DEFAULTPARSER.parse(...)` (parser default dibuat di baris 1261) |
| 1 — Method parser | `_parser.py:566` `parser.parse(self, timestr, default=None, ignoretz=False, tzinfos=None, **kwargs)` | `str` → `datetime` | Jika `default is None`, isi dengan `datetime.now()` jam 00:00:00 (baris 622-624). Jika `_parse` mengembalikan `None` → `ParserError("Unknown string format: ...")`. Jika hasil kosong → `ParserError("String does not contain a date: ...")`. `ValueError` dari `_build_naive` dibungkus jadi `ParserError` |
| 2 — Mesin parsing | `_parser.py:660` `parser._parse(self, timestr, dayfirst, yearfirst, fuzzy, fuzzy_with_tokens)` | `str` → `(res, skipped_tokens)`; `res` berisi year/month/day/hour/dst | Tokenisasi lewat `_timelex.split(timestr)` (kelas `_timelex`, baris 54). Token tak dikenal: dilewati hanya bila `fuzzy=True`, kalau tidak memicu `ParserError` di akhir. Token angka ditangani `_parse_numeric_token` (baris 869), jam oleh `_parse_hms` (1105), milidetik `_parsems` (1127) |
| 3a — Bangun datetime naif | `_parser.py:1211` `parser._build_naive(self, res, default)` | `res` + `default` → `datetime` naif | Field yang ada di `res` menimpa `default` lewat `default.replace(**repl)`. Celah aman: bila `day` tidak ada dan hari default melewati akhir bulan, dipakai hari terakhir bulan itu (`monthrange`). Bila `weekday` ada tanpa `day`, digeser dengan `relativedelta(weekday=...)`. `ValueError` (mis. 30 Feb) dilempar ke level 1 |
| 3b — Pasang zona waktu | `_parser.py:1171` `parser._build_tzaware(self, naive, res, tzinfos)` | `datetime` naif + `res` → `datetime` aware/naif | Cabang berurutan: `tzinfos` (callable/dict) → `tzlocal()` bila nama ada di `time.tzname` → `tz.UTC` bila offset 0 → `tzoffset` bila ada offset → naif bila tak ada info zona waktu → **cabang terakhir: nama zona waktu dikenali tapi tak dipahami → hanya `warnings.warn(UnknownTimezoneWarning)` lalu kembalikan naif** (lihat celah di bawah) |

## (1) Diagram Alur (7 langkah)

1. `parse("2026-11-20 10:00 WIB")` → delegasi ke `DEFAULTPARSER.parse()` (level 0→1).
2. `parser.parse` menetapkan `default` = hari ini jam 00:00 (karena `default=None`).
3. `parser._parse` memecah string jadi token lewat `_timelex.split`, lalu tiap token angka/nama bulan/nama hari diproses (`_parse_numeric_token`, `_parse_hms`) menjadi objek `res`.
4. `res` dicek: bukan `None` dan tidak kosong, kalau tidak `ParserError`.
5. `_build_naive(res, default)` menggabungkan field hasil parsing ke `default` → `2026-11-20 10:00:00` (naif).
6. `_build_tzaware` melihat `res.tzname = "WIB"`: tidak ada di `tzinfos`, tidak ada di `time.tzname`, offset tidak ada → masuk cabang terakhir: beri `UnknownTimezoneWarning`, kembalikan datetime **naif**.
7. Hasil akhir `datetime(2026, 11, 20, 10, 0)` tanpa `tzinfo` — pemanggil yang tidak memeriksa warning akan mengira parsing berhasil penuh.

## (2) Satu Perilaku Tersembunyi yang Tidak Dijelaskan Dokumentasi

**Nama zona waktu yang tidak dikenal tidak menimbulkan error — hanya warning, dan hasilnya diam-diam naif.**

- Dokumentasi `parse()` (docstring) hanya menyatakan `:raises ParserError:` untuk "format string yang tidak valid/tidak dikenal, tzinfo yang tidak valid, atau tanggal yang tidak valid dibuat". Tidak ada satu kalimat pun bahwa nama zona waktu seperti `WIB`, `WITA`, atau `CET` yang tidak ada di `tzinfos` dan bukan zona lokal akan **ditelan**: fungsi tetap mengembalikan datetime, hanya saja `tzinfo=None`.
- Bukti nyata (dijalankan, bukan dugaan):
  - `parse("2026-11-20 10:00 WIB")` → `2026-11-20 10:00:00`, `tzinfo=None`, plus `UnknownTimezoneWarning: tzname WIB identified but not understood. Pass 'tzinfos' argument ... In a future version, this will raise an exception.`
  - Pembanding: `parse("2026-11-20 10:00 UTC")` → `2026-11-20 10:00:00+00:00` (aware, benar).
  - Pembanding: dengan `tzinfos={"WIB": tzoffset("WIB", 7*3600)}` → `2026-11-20 10:00:00+07:00` (aware, benar).
- **Bahayanya:** warning mudah terlewat (terutama bila `warnings` difilter atau log tidak dibaca), sehingga kode yang mengira hasilnya aware akan menghitung selisih waktu 7 jam salah tanpa pernah error. Komentar di kode sendiri mengakui ini sementara: *"In a future version, this will raise an exception."*
- Perilaku lain yang terverifikasi dan sesuai dokumentasi (bukan celah): `parse("15:30")` memakai tanggal hari ini; `parse("2026-02-30")` → `ParserError: day is out of range for month`; `parse("hello world")` → `ParserError: Unknown string format`; `fuzzy_with_tokens=True` mengembalikan tuple (datetime, token yang diabaikan).

## (3) Draf Perbaikan Dokumentasi (2–3 kalimat + contoh kode yang benar)

> **Perhatian — nama zona waktu yang tidak dikenal:** jika string berisi singkatan zona waktu yang tidak dapat dikenali (bukan zona lokal sistem dan tidak diberikan lewat `tzinfos`), `parse()` saat ini hanya mengeluarkan `UnknownTimezoneWarning` dan mengembalikan datetime **naif** (tanpa `tzinfo`), bukan memunculkan error. Perilaku ini akan berubah menjadi `ParserError` di versi mendatang. Selalu teruskan pemetaan zona waktu lewat `tzinfos` atau periksa `result.tzinfo is not None` bila Anda membutuhkan hasil yang aware.

```python
from dateutil.parser import parse
from dateutil.tz import tzoffset

# SALAH (diam-diam naif, hanya warning): jangan andalkan nama "WIB" begitu saja
hasil = parse("2026-11-20 10:00 WIB")
assert hasil.tzinfo is None  # True — zona waktu hilang tanpa error!

# BENAR: daftarkan singkatan zona waktu lewat tzinfos
hasil = parse("2026-11-20 10:00 WIB",
              tzinfos={"WIB": tzoffset("WIB", 7 * 3600)})
assert str(hasil) == "2026-11-20 10:00:00+07:00"  # aware, benar
```
