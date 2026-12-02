#!/usr/bin/env python3
"""
intruder.py — PENGGANTI Burp Intruder, mode Sniper (BUKAN Burp Suite).

Burp Intruder: tandai satu posisi payload (§...§) di request, beri daftar
payload, lalu kirim satu request per payload dan sortir hasilnya berdasarkan
status / panjang respons — anomali (status atau panjang yang berbeda dari
mayoritas) adalah kandidat temuan.

File ini meniru serangan Sniper paling sederhana terhadap app lab LOKAL:
  posisi = nilai parameter 'id' di /product?id=§
  payload = daftar kecil [1, 2, 3, 4, 5, 0, abc]
  hasil   = tabel status + panjang; anomali ditandai.

Di Burp asli ada 4 attack type (Sniper, Battering ram, Pitchfork,
Cluster bomb) dan payload list bawaan (mis. "Fuzzing - full" di Pro);
di sini hanya Sniper + list buatan sendiri, cukup untuk memahami idenya.

Cara pakai (app.py harus jalan):
  python3 intruder.py
  python3 intruder.py --path "/product" --param id --payloads 1,2,3,4,5

HANYA ke 127.0.0.1:18007. Jangan arahkan ke host lain.
"""
import argparse
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:18007"

# Penting: JANGAN pakai proxy dari environment (http_proxy/no_proxy).
# Lab ini harus selalu langsung ke 127.0.0.1.
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def send(path):
    try:
        with _OPENER.open(BASE + path, timeout=10) as r:
            return r.status, len(r.read())
    except urllib.error.HTTPError as e:
        return e.code, len(e.read())


def sniper(path, param, payloads):
    print(f"[intruder] Sniper — posisi: {param}=§ di {path} | {len(payloads)} payload")
    print(f"{'payload':<12} {'status':<8} {'panjang':<10} catatan")
    print("-" * 55)
    results = []
    for p in payloads:
        status, length = send(f"{path}?{param}={p}")
        results.append((p, status, length))
        note = ""
        if status != 200:
            note = "<-- ANOMALI (bukan 200)"
        print(f"{p:<12} {status:<8} {length:<10} {note}")
    print("-" * 55)
    ok = [r for r in results if r[1] == 200]
    anom = [r for r in results if r[1] != 200]
    print(f"Ringkasan: {len(ok)} payload mengembalikan 200 "
          f"(id valid: {[r[0] for r in ok]}), "
          f"{len(anom)} anomali (status != 200: {[(r[0], r[1]) for r in anom]}).")
    print("Di Burp, langkah berikut: sortir tabel Intruder berdasarkan Length/Status,")
    print("klik anomali, kirim ke Repeater untuk diperiksa manual satu per satu.")
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Pengganti Burp Intruder Sniper (lab lokal saja)")
    ap.add_argument("--path", default="/product")
    ap.add_argument("--param", default="id")
    ap.add_argument("--payloads", default="1,2,3,4,5,0,abc",
                    help="daftar payload dipisah koma")
    args = ap.parse_args()
    sniper(args.path, args.param, args.payloads.split(","))
