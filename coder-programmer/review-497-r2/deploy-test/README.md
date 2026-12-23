# Deploy-test — audit mesin bersih

## Runtime
- Python 3.12 (diuji dengan Python 3.12.3; hanya memakai fitur >=3.9)
- Interpreter saja, tanpa kompilasi terpisah: `app.py` dijalankan langsung.

## Dependensi
- Stdlib saja: `json`, `pathlib`. Tidak ada paket pihak ketiga.
- Dependensi lokal yang WAJIB ikut: `helper.py` (diimpor `app.py`)
  dan `config.json` (dibaca saat runtime). Keduanya ada di folder ini.

## Perintah jalan
Dari direktori mana pun:

    python3 /path/ke/deploy-test/app.py

Output yang diharapkan:

    Halo Brio, mode=offline

## Isi folder (hanya artefak siap jalan)
- `app.py` — entry point
- `helper.py` — modul lokal
- `config.json` — konfigurasi runtime
- `README.md` — berkas ini
