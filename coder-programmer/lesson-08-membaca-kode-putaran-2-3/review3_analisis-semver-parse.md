# Putaran 3 — Menelusuri Validasi Input `Version.parse` di python-semver (Tanpa Menjalankan Kode)

**Pelajaran:** L8 System Design & Karier — Membaca Dokumentasi dan Source Code Orang Lain secara Sistematis
**Review ID:** 16 | **Putaran:** 3 dari 3 | **Tanggal:** 2026-11-20
**Repositori:** `python-semver/python-semver` (belum pernah dipakai; berbeda dari `dateutil` di putaran 2 dan `requests` di putaran 1)
**Sumber asli (diunduh dengan curl dari GitHub, bukan karangan):**
- Tarball master: `https://codeload.github.com/python-semver/python-semver/tar.gz/refs/heads/master` (tersimpan lokal di `review3_semver/src/`)
- File kunci: `src/src/semver/version.py` (900 baris), `src/src/semver/__init__.py`, `src/README.rst`
- Ukuran paket: **1.635 baris kode Python** (`version.py` 900 + `_deprecated.py` 411 + `cli.py` 174 + sisanya) — di bawah batas 2.000 baris.
- **Sesuai instruksi latihan, pelacakan ini dilakukan murni dengan membaca kode (grep/sed/wc), tanpa menjalankan kode repo sama sekali.** Semua kesimpulan di bawah diturunkan dari baris kode yang dikutip.

**Fitur yang dilacak:** validasi input pada `Version.parse()` — jalur yang dipakai README Quickstart (`semver.Version.parse('1.2.3-pre.2+build.4')`). README hanya menjelaskan instalasi dan contoh pemakaian, bukan cara kerja internal validasinya.

## Pelacakan 3+ Level (file & fungsi, data yang berubah)

| Level | File & Fungsi (baris) | Input → Output | Validasi / error di sini |
|---|---|---|---|
| 0 — Titik panggilan (contoh/dok) | `README.rst` Quickstart: `semver.Version.parse('1.2.3-pre.2+build.4')` | string versi → objek `Version` | Tidak ada — hanya contoh pemakaian |
| 1 — API publik | `version.py:758` `Version.parse(cls, version, optional_minor_and_patch=False)` (classmethod) | `str`/`bytes` → `Version` | **Koersi tipe:** `bytes` di-decode UTF-8 (baris 788-789); tipe lain → `TypeError("not expecting type ...")`. Lalu **jalan pintas backend native**: bila modul opsional `fast_semver_rs_backend` terpasang, `parse` didelegasikan ke fungsi Rust `_native_parse_parts` (baris 789-794); bila Rust melempar `ValueError`, kode jatuh kembali ke jalur Python (komentar: backend Rust memakai integer terbatas, fallback menjaga integer Python yang tak terbatas + kontrak error yang eksak) |
| 2 — Pencocokan pola | `version.py:152` `_REGEX_OPTIONAL_MINOR_AND_PATCH` / `_REGEX`, dibangun dari `_REGEX_TEMPLATE` (baris 120-151) dengan `re.VERBOSE \| re.ASCII` dan jangkar `^...\\Z` | string → `match.groupdict()` berisi `major/minor/patch/prerelease/build` | Bila `optional_minor_and_patch=False` dipakai `_REGEX` (ketat, wajib 3 angka); bila `True` dipakai `_REGEX_OPTIONAL_MINOR_AND_PATCH` (minor/patch boleh hilang, diisi 0 di baris 803-807). **Tidak cocok → `ValueError(f"{version} is not valid SemVer string")`** (baris 802). Aturan identifier prerelease (`0\|[1-9]\d*\|\d*[a-zA-Z-][0-9a-zA-Z-]*`, baris 115-117) dan build (`[0-9a-zA-Z-]+`, baris 119-121) ditegakkan DI SINI, di dalam regex — bukan di konstruktor |
| 3 — Konstruksi objek | `version.py:157` `Version.__init__(major, minor=0, patch=0, prerelease=None, build=None)` — dipanggil lewat `cls(**matched_version_parts)` (baris 809) | dict hasil regex → `Version` | **Hanya dua hal:** `int()` pada major/minor/patch (baris 167) lalu cek negatif → `ValueError("... is negative...")` (baris 170-173). `prerelease`/`build` hanya di-`str()` tanpa validasi apa pun (baris 177-178). `_validate_identifiers` (baris 181) **tidak pernah dipanggil dari sini** |

**Impor antar file yang dilewati:** `version.py` mengimpor tipe dari `._types` (baris 26) dan mencoba impor opsional `fast_semver_rs_backend.parse_parts` (baris 34-37, `ImportError` → `_native_parse_parts = None`); `__init__.py` mengekspor `Version` ke API publik `semver.Version`.

## Diagram Alur (teks)

```
README: Version.parse('1.2.3-pre.2+build.4')
   │
   ▼
Version.parse (version.py:758) ── bytes? ──► decode UTF-8
   │                                └─ tipe lain? ──► TypeError
   ├─ fast_semver_rs_backend terpasang? ──► Rust _native_parse_parts
   │        └─ ValueError? ──► jatuh kembali ke jalur Python
   ▼
_REGEX / _REGEX_OPTIONAL_MINOR_AND_PATCH (re.VERBOSE|re.ASCII, ^..\Z)
   │  tidak cocok ──► ValueError: "... is not valid SemVer string"
   ▼
match.groupdict() → {major, minor, patch, prerelease, build}
   │  minor/patch kosong ──► diisi 0 (hanya bila optional_minor_and_patch)
   ▼
Version.__init__ → int() + cek negatif saja → objek Version
```

## (1) Satu Perilaku Penting yang TIDAK Dijelaskan Dokumentasi

**Konstruktor `Version(...)` tidak memvalidasi identifier prerelease/build — validasi hanya hidup di `parse()`.**

- Spesifikasi SemVer melarang identifier prerelease numerik dengan nol di depan (mis. `01`). Regex `parse()` menegakkannya: `parse("1.2.3-01")` gagal cocok → `ValueError`. Tetapi `__init__` (baris 157-178) tidak memanggil `_validate_identifiers` sama sekali — ia hanya mengubah `prerelease` menjadi `str()` dan menyimpannya. Akibatnya, `Version(1, 2, 3, prerelease="01")` **diterima dan menghasilkan objek yang `str()`-nya (`"1.2.3-01"`) adalah string SemVer yang tidak valid** — pustaka ini sendiri bisa memproduksi versi yang `parse()`-nya sendiri tolak.
- Bukti dari kode: `_validate_identifiers` hanya dipanggil dari `bump_prerelease` (baris 436), `bump_build` (baris 468), dan `next_version` (baris 575) — tidak pernah dari `__init__` maupun `parse` (yang mengandalkan regex).
- Dua temuan sekunder dari bacaan yang sama: (a) `__init__` memakai `int()` sehingga `Version(1.9, 0, 0)` diam-diam terpotong menjadi major `1` tanpa error; (b) `parse()` menerima `bytes` (di-decode UTF-8) dan parameter `optional_minor_and_patch=True` yang membuat `"1"` dan `"1.2"` diterima — tidak satu pun disebut di README.

## (2) Satu Asumsi Awalku yang Terbukti Salah

**Asumsi awal:** "Karena `Version` adalah kelas inti pustaka ini, konstruktornya pasti menjamin setiap objek `Version` adalah SemVer yang valid — jadi validasi pasti terpusat di `__init__`."

**Kenyataan dari kode:** validasi tersebar dan tidak simetris — ketat di `parse()` (regex), ada di `bump_*`/`next_version` (`_validate_identifiers`), tetapi **kosong di `__init__`**. Objek `Version` yang dibangun langsung dari konstruktor, dari `replace()`, atau dari backend Rust (yang lalu masuk ke `__init__` yang sama) tidak pernah melewati pemeriksaan identifier. Jadi "objek `Version` ada" ≠ "string versinya valid".

## (3) Usulan Perbaikan Dokumentasi (2–3 kalimat)

> **Catatan — validasi hanya terjadi saat parsing:** `Version.parse()` adalah satu-satunya jalur yang menjamin string versi sepenuhnya sesuai spesifikasi SemVer; konstruktor `Version(...)` hanya memeriksa bahwa major/minor/patch tidak negatif dan tidak memvalidasi identifier prerelease atau build (misalnya `Version(1, 2, 3, prerelease="01")` diterima meski `01` dilarang spesifikasi). Selalu bangun objek versi dari `Version.parse()` — atau panggil `Version.is_valid(str(ver))` — bila Anda menerima bagian versi dari input pengguna atau sumber luar.
