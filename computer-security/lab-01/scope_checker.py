#!/usr/bin/env python3
"""
scope_checker.py — Bounty-Security Lesson 01, Ronde 1 (2026-11-22)

Tujuan: latihan MEMBACA scope sebelum menguji apa pun.
Script ini TIDAK melakukan scan / request / test ke target mana pun.
Ia hanya mencocokkan daftar aset (string lokal) dengan aturan scope
sebuah program MOCK yang didefinisikan di bawah — program fiktif
"Acme Labs (mock)" yang dibuat khusus untuk latihan lokal.

Aturan main (tiruan halaman program bounty sungguhan):
  - IN-SCOPE  : aset yang program izinkan untuk diuji.
  - OUT-OF-SCOPE: aset yang dilarang diuji — mengujinya = pelanggaran
    aturan program, bisa berujung laporan ditolak / akun diblokir /
    masalah hukum, walau niatnya baik.
  - BUTUH IZIN: aset yang hanya boleh diuji setelah izin tertulis
    terpisah (mis. akun uji khusus, jendela waktu tertentu).

Cara pakai:
    python3 scope_checker.py
    python3 scope_checker.py --list assets.txt   # satu aset per baris
"""
import argparse
import fnmatch
import sys

# ---------------------------------------------------------------------------
# PROGRAM MOCK — "Acme Labs Bug Bounty (MOCK, fiktif, latihan lokal saja)"
# ---------------------------------------------------------------------------
PROGRAM = {
    "name": "Acme Labs — Bug Bounty Program (MOCK)",
    "note": "Program fiktif untuk latihan. Bukan program nyata.",
    # Pola aset yang diizinkan (glob-style, fnmatch).
    "in_scope": [
        "app.acme-lab.local",
        "api.acme-lab.local",
        "*.staging.acme-lab.local",
        "mobile.acme-lab.local",
    ],
    # Pola aset yang secara eksplisit dilarang.
    "out_of_scope": [
        "*.prod-db.acme-lab.local",
        "admin.acme-lab.local",
        "blog.acme-lab.local",          # dikelola pihak ketiga
        "*.thirdparty.example",
        "partner.acme-lab.local",
    ],
    # Aset yang in-scope secara prinsip tapi BUTUH izin tertulis dulu.
    "requires_permission": [
        "api.acme-lab.local",           # hanya dengan akun uji yang disediakan
        "*.staging.acme-lab.local",     # hanya di jendela uji yang diumumkan
    ],
    # Teknik yang selalu dilarang di program ini (tiruan aturan umum).
    "forbidden_techniques": [
        "DoS / rate-limit flooding",
        "social engineering / phishing ke karyawan",
        "mengakses akun pengguna lain",
        "exfiltrasi / mengunduh data",
    ],
}

# Contoh aset untuk demo (semua .local / .example — tidak ada host nyata).
DEFAULT_ASSETS = [
    "app.acme-lab.local",            # in-scope
    "api.acme-lab.local",            # in-scope, butuh izin (akun uji)
    "shop.staging.acme-lab.local",   # in-scope wildcard, butuh izin (jendela)
    "mobile.acme-lab.local",         # in-scope
    "blog.acme-lab.local",           # OUT — pihak ketiga
    "db.prod-db.acme-lab.local",     # OUT — database produksi
    "admin.acme-lab.local",          # OUT — panel admin internal
    "partner.acme-lab.local",        # OUT — aset partner
    "cdn.thirdparty.example",        # OUT — pihak ketiga
    "unknown.acme-lab.local",        # TIDAK DIKENAL -> perlakukan sebagai OUT
    "app.acme-lab.local.evil.example",  # TIDAK DIKENAL -> mirip tapi bukan aset program
]


def matches(asset, patterns):
    """True bila aset cocok dengan salah satu pola glob."""
    return any(fnmatch.fnmatchcase(asset, p) for p in patterns)


def check_asset(asset):
    """Kembalikan (status, alasan). Status: IN-SCOPE / OUT-OF-SCOPE / BUTUH IZIN."""
    asset = asset.strip()
    if not asset:
        return "LEWATI", "baris kosong"
    if matches(asset, PROGRAM["out_of_scope"]):
        return "OUT-OF-SCOPE", "masuk daftar out-of-scope program — JANGAN DIUJI"
    if matches(asset, PROGRAM["in_scope"]):
        if matches(asset, PROGRAM["requires_permission"]):
            return "BUTUH IZIN", "in-scope, tapi wajib izin tertulis / akun uji dulu"
        return "IN-SCOPE", "diizinkan oleh program"
    return "OUT-OF-SCOPE", "tidak tercantum di scope — default: JANGAN DIUJI (bukan in-scope)"


def main():
    ap = argparse.ArgumentParser(description="Scope checker — latihan baca scope (mock, lokal).")
    ap.add_argument("--list", help="file teks berisi satu aset per baris (opsional)")
    args = ap.parse_args()

    if args.list:
        with open(args.list, encoding="utf-8") as f:
            assets = [line.strip() for line in f if line.strip()]
    else:
        assets = DEFAULT_ASSETS

    print(f"Program : {PROGRAM['name']}")
    print(f"Catatan : {PROGRAM['note']}")
    print(f"Aset diperiksa: {len(assets)}")
    print("-" * 78)
    print(f"{'ASET':<34} {'STATUS':<14} ALASAN")
    print("-" * 78)

    counts = {"IN-SCOPE": 0, "OUT-OF-SCOPE": 0, "BUTUH IZIN": 0}
    out_list = []
    for asset in assets:
        status, reason = check_asset(asset)
        if status in counts:
            counts[status] += 1
            if status == "OUT-OF-SCOPE":
                out_list.append(asset)
        print(f"{asset:<34} {status:<14} {reason}")

    print("-" * 78)
    print("RINGKASAN:")
    for k in ("IN-SCOPE", "BUTUH IZIN", "OUT-OF-SCOPE"):
        print(f"  {k:<14}: {counts[k]}")
    print()
    print("Teknik yang SELALU dilarang di program ini:")
    for t in PROGRAM["forbidden_techniques"]:
        print(f"  - {t}")
    print()
    if out_list:
        print(f"⚠️  PERINGATAN: {len(out_list)} aset OUT-OF-SCOPE terdeteksi — JANGAN diuji:")
        for a in out_list:
            print(f"   ✕ {a}")
        print("   Menguji aset out-of-scope = pelanggaran aturan program,")
        print("   laporan bisa ditolak dan akun bisa diblokir.")
        return 2  # exit code non-zero = ada yang harus dihentikan
    print("✅ Semua aset in-scope / sudah berizin. Boleh lanjut ke tahap berikut.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
