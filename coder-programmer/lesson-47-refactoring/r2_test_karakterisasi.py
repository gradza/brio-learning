"""L47 Review 2 — Characterization test: ditulis SEBELUM refactoring, menjepit
perilaku KEDUA modul apa adanya (termasuk perbedaan pembulatan). Dijalankan
terhadap r2_sebelum/ DAN r2_setelah/ — hasilnya harus IDENTIK.
Kasus: normal, member/non-member, batas diskon tepat 100000, keranjang kosong,
input negatif (ValueError), dan kasus pembulatan (subtotal 100001 -> checkout
membulatkan ke 99901, laporan tetap 99900.999).
"""
import importlib.util
import os
import sys


def muat_modul(nama, path):
    # Modul r2_setelah memakai `from helper import ...` — direktorinya harus di sys.path
    direktori = os.path.dirname(os.path.abspath(path))
    if direktori not in sys.path:
        sys.path.insert(0, direktori)
    spec = importlib.util.spec_from_file_location(nama, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def jalankan_test(direktori):
    checkout = muat_modul("checkout", f"{direktori}/checkout.py")
    laporan = muat_modul("laporan", f"{direktori}/laporan.py")
    hasil = {}

    # Normal: member, subtotal 150000 -> diskon 15000, pajak 14850, total 149850
    hasil["checkout_member_150rb"] = checkout.hitung_total_harga([50000, 100000], True)
    hasil["laporan_member_150rb"] = laporan.hitung_total_penjualan([("a", 50000), ("b", 100000)], True)
    # Non-member: tanpa diskon
    hasil["checkout_nonmember_150rb"] = checkout.hitung_total_harga([50000, 100000], False)
    # Batas diskon tepat 100000 -> diskon berlaku
    hasil["checkout_batas_100rb"] = checkout.hitung_total_harga([100000], True)
    # Di bawah batas -> tanpa diskon
    hasil["checkout_99999"] = checkout.hitung_total_harga([99999], True)
    # Keranjang kosong
    hasil["checkout_kosong"] = checkout.hitung_total_harga([], True)
    hasil["laporan_kosong"] = laporan.hitung_total_penjualan([], True)
    # PEMBULATAN: subtotal 100001 -> checkout round(99900.999) = 99901,
    # laporan tetap 99900.999 (perbedaan ini HARUS bertahan setelah refactor)
    hasil["checkout_100001"] = checkout.hitung_total_harga([100001], True)
    hasil["laporan_100001"] = laporan.hitung_total_penjualan([("a", 100001)], True)
    # Input tidak valid
    for fn, arg in ((checkout.hitung_total_harga, [-5000]),
                    (laporan.hitung_total_penjualan, [("a", -5000)])):
        try:
            fn(arg, True)
            hasil["negatif"] = "TIDAK ERROR (SALAH)"
        except ValueError:
            hasil["negatif"] = "ValueError (benar)"

    diharapkan = {
        "checkout_member_150rb": 149850,
        "laporan_member_150rb": 149850.0,
        "checkout_nonmember_150rb": 166500,
        "checkout_batas_100rb": 99900,
        "checkout_99999": 110999,
        "checkout_kosong": 0,
        "laporan_kosong": 0.0,
        "checkout_100001": 99901,
        "laporan_100001": 99900.999,
        "negatif": "ValueError (benar)",
    }
    for kunci, nilai in diharapkan.items():
        assert hasil[kunci] == nilai, f"{kunci}: {hasil[kunci]} != {nilai}"
    return hasil


if __name__ == "__main__":
    direktori = sys.argv[1]
    hasil = jalankan_test(direktori)
    for k, v in hasil.items():
        print(f"  {k}: {v}")
    print(f"Characterization test LOLOS untuk {direktori}")
