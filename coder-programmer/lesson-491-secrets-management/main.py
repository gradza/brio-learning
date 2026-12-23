# 491 Secrets management — kunci DUMMY dari env var, bukan di kode.
# .env.example (placeholder) + .gitignore (.env), scan repo latihan,
# rotasi kunci bocor disimulasikan: kunci lama ditolak.
import os
import re
import secrets as modul_secrets
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
NAMA_ENV = "APP_API_KEY_DUMMY"


def buat_kunci_dummy():
    # Dibangkitkan saat runtime; tidak ada nilai kunci tertulis di kode.
    return "dummy-" + modul_secrets.token_hex(16)


class Layanan:
    # Simulasi layanan yang hanya menerima kunci aktif saat ini.
    def __init__(self, kunci_aktif):
        self.kunci_aktif = kunci_aktif
        self.versi = 1

    def autentikasi(self, kunci):
        return kunci is not None and modul_secrets.compare_digest(kunci, self.kunci_aktif)

    def rotasi(self, kunci_baru):
        self.kunci_aktif = kunci_baru
        self.versi += 1


def scan_folder(folder):
    # Pola yang menyerupai secret asli tertulis di kode.
    pola = [
        re.compile(r"sk-[A-Za-z0-9]{20,}"),
        re.compile(r"AKIA[0-9A-Z]{16}"),
        re.compile(r"(?i)(api[_-]?key|password|secret)\s*=\s*['\"][^'\"]{12,}['\"]"),
        re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ]
    temuan = []
    for berkas in sorted(folder.rglob("*")):
        if berkas.is_file() and berkas.name != ".env":
            isi = berkas.read_text(encoding="utf-8", errors="ignore")
            for p in pola:
                if p.search(isi):
                    temuan.append(f"{berkas.name}: pola {p.pattern[:30]}")
    return temuan


def main():
    # 1) Kunci dibaca dari environment; bila belum ada, buat dummy runtime
    #    (di dunia nyata: diisi dari secret manager / .env lokal, bukan kode).
    if not os.environ.get(NAMA_ENV):
        os.environ[NAMA_ENV] = buat_kunci_dummy()
    kunci = os.environ[NAMA_ENV]
    assert kunci.startswith("dummy-") and len(kunci) > 20

    # 2) .env.example hanya placeholder; .gitignore melindungi .env asli.
    contoh = (FOLDER / ".env.example").read_text(encoding="utf-8")
    assert NAMA_ENV + "=" in contoh and "ganti-dengan" in contoh
    assert kunci not in contoh, "kunci asli tidak boleh ada di .env.example"
    gitignore = (FOLDER / ".gitignore").read_text(encoding="utf-8")
    assert ".env" in gitignore.splitlines()

    # 3) Scan seluruh folder latihan: tidak ada secret di kode.
    temuan = scan_folder(FOLDER)
    assert temuan == [], temuan
    assert kunci not in Path(__file__).read_text(encoding="utf-8")

    # 4) Rotasi saat kunci bocor: kunci lama ditolak, kunci baru diterima.
    layanan = Layanan(kunci)
    assert layanan.autentikasi(kunci)
    kunci_baru = buat_kunci_dummy()
    layanan.rotasi(kunci_baru)
    os.environ[NAMA_ENV] = kunci_baru
    assert not layanan.autentikasi(kunci), "kunci lama/bocor harus ditolak"
    assert layanan.autentikasi(os.environ[NAMA_ENV])
    assert layanan.versi == 2
    assert not layanan.autentikasi(None) and not layanan.autentikasi("dummy-salah")

    print("491 Secrets management (kunci DUMMY, tanpa secret asli)")
    print(f"  kunci dibaca dari env {NAMA_ENV} (panjang {len(kunci)}, nilai tidak dicetak)")
    print("  .env.example: placeholder saja; .gitignore: berisi .env")
    print(f"  scan folder latihan: {len(temuan)} temuan secret di kode")
    print(f"  rotasi: versi kunci {layanan.versi}, kunci lama ditolak, kunci baru diterima")
    print("OK 491 secret di env var, repo bersih, rotasi kunci bocor bekerja")


if __name__ == '__main__':
    main()
