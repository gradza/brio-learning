#!/usr/bin/env python3
"""
repeater.py — PENGGANTI Burp Repeater (BUKAN Burp Suite).

Burp Repeater: ambil satu request dari HTTP history (Send to Repeater),
kir im ulang apa adanya sebagai BASELINE, lalu ubah satu hal, kirim lagi,
dan bandingkan responsnya. Ubah SATU input dalam satu waktu supaya jelas
perubahan mana yang menyebabkan perbedaan respons.

File ini melakukan hal yang sama terhadap app lab LOKAL (127.0.0.1:18007):
  1. Kirim request baseline.
  2. Kirim request yang dimodifikasi (satu perubahan per pasangan).
  3. Tampilkan status, panjang respons, dan apakah payload termodifikasi
     muncul kembali di respons (refleksi) — bukti yang dicari hunter.

Cara pakai (app.py harus jalan):
  python3 repeater.py                                   # demo bawaan
  python3 repeater.py --path "/search?q=jaket" --modify q=tas
  python3 repeater.py --path "/product?id=1" --modify id=2

Tidak ada request yang dikirim ke host mana pun selain 127.0.0.1:18007.
"""
import argparse
import urllib.request
import urllib.error
import urllib.parse

BASE = "http://127.0.0.1:18007"

# Penting: JANGAN pakai proxy dari environment (http_proxy/no_proxy).
# Lab ini harus selalu langsung ke 127.0.0.1 — kalau tidak, urllib bisa
# melempar request ke proxy egress VM dan gagal (RemoteDisconnected).
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def send(path, headers=None):
    """Kirim satu GET, kembalikan (status, body_teks)."""
    req = urllib.request.Request(BASE + path, headers=headers or {})
    try:
        with _OPENER.open(req, timeout=10) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def show(label, path, status, body):
    print(f"--- {label} ---")
    print(f"GET {path}")
    print(f"-> {status} | panjang respons: {len(body)} byte")
    snippet = body.replace("\n", " ")[:220]
    print(f"   cuplikan: {snippet}")
    print()


def apply_modify(path, modify):
    """modify berbentuk 'kunci=nilai-baru'; ganti nilai kunci itu di query."""
    key, _, value = modify.partition("=")
    parts = urllib.parse.urlparse(path)
    qs = urllib.parse.parse_qs(parts.query)
    qs[key] = [value]
    new_q = urllib.parse.urlencode(qs, doseq=True)
    return parts.path + ("?" + new_q if new_q else "")


def demo():
    cases = [
        # (baseline, modify) — satu perubahan per pasangan, seperti di Repeater.
        ("/search?q=jaket", "q=tas"),                       # kata kunci lain
        ("/search?q=jaket", "q=<script>alert(1)</script>"),  # payload XSS direfleksikan?
        ("/product?id=1", "id=2"),                          # IDOR-style: id lain
        ("/product?id=1", "id=999"),                        # ID tidak ada -> 404?
        ("/product?id=1", "id=abc"),                        # tipe salah -> 400?
    ]
    for base_path, modify in cases:
        mod_path = apply_modify(base_path, modify)
        b_status, b_body = send(base_path)
        m_status, m_body = send(mod_path)
        show("BASELINE", base_path, b_status, b_body)
        show(f"MODIFIKASI ({modify})", mod_path, m_status, m_body)
        changed = "BERBEDA" if (b_status, b_body) != (m_status, m_body) else "SAMA"
        reflected = urllib.parse.parse_qs(
            urllib.parse.urlparse(mod_path).query).get(
            modify.split("=")[0], [""])[0] in m_body
        print(f"   Kesimpulan: respons {changed}; "
              f"nilai baru {'TERREFLEKSI' if reflected else 'tidak terrefleksi'} di respons.")
        print("=" * 70)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Pengganti Burp Repeater (lab lokal saja)")
    ap.add_argument("--path", help="path baseline, mis. /search?q=jaket")
    ap.add_argument("--modify", help="satu perubahan, mis. q=tas")
    ap.add_argument("--cookie", help="Cookie yang dikirim, mis. 'session=wiener' "
                    "(Ronde 2: mensimulasikan login saat menguji /my-account)")
    args = ap.parse_args()
    headers = {"Cookie": args.cookie} if args.cookie else None
    if args.path and args.modify:
        mod_path = apply_modify(args.path, args.modify)
        b_status, b_body = send(args.path, headers)
        m_status, m_body = send(mod_path, headers)
        show("BASELINE", args.path, b_status, b_body)
        show(f"MODIFIKASI ({args.modify})", mod_path, m_status, m_body)
        print(f"Kesimpulan: respons {'BERBEDA' if (b_status, b_body) != (m_status, m_body) else 'SAMA'}")
    else:
        demo()
