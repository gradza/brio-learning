#!/usr/bin/env python3
"""
subdomain_enum.py — Lab Bounty-Security Lesson 02 (Ronde 1)
Enumerasi subdomain via DNS wordlist — HANYA DNS lookup, TANPA HTTP.

Aturan lab (wajib):
- Domain target di lab ini: example.com (domain publik milik IANA, khusus
  untuk dokumentasi/contoh — RFC 2606). BUKAN target bounty, BUKAN target
  milik orang lain.
- Script ini HANYA melakukan resolusi DNS (socket.getaddrinfo = query A/AAAA
  ke resolver sistem). Tidak ada request HTTP/HTTPS ke target, tidak ada
  port scan, tidak ada percobaan login, tidak ada zone transfer (AXFR).
- Wordlist kecil (16 kata) + jeda antar query: ini demonstrasi konsep,
  bukan brute-force skala besar. Untuk target nyata, teknik ini HANYA boleh
  dipakai pada aset yang secara eksplisit in-scope pada program bounty
  yang mengizinkan — lihat lesson-02-recon-ronde-1.md bagian Aturan Scope.
- Substitusi yang jujur: tool standar seperti subfinder/amass/gobuster dns
  TIDAK diinstal di lab ini; script ini adalah pengganti minimal dengan
  stdlib Python saja (socket), agar cara kerjanya transparan dan bisa
  dijelaskan ulang baris per baris.

Cara pakai:
    python3 subdomain_enum.py [domain] [wordlist.txt]
    Default: domain=example.com, wordlist bawaan di bawah.
    File wordlist opsional: satu kata per baris, baris '#' dan kosong diabaikan.

Keluaran: daftar subdomain yang RESOLVE (ada jawaban A/AAAA) + yang TIDAK
resolve, lalu ringkasan. "Resolve" != "rentan" — hanya berarti nama itu
ada di DNS publik.
"""

import socket
import sys
import time

DEFAULT_DOMAIN = "example.com"

# Wordlist kecil (16 kata umum). Sumber konsep: HackTricks "53 - DNS"
# (subdomain brute-force) + SecLists/Discovery/DNS (nama-nama umum).
# Sengaja kecil: lab demonstrasi, bukan enumerasi produksi.
DEFAULT_WORDLIST = [
    "www", "mail", "api", "dev", "staging",
    "test", "blog", "shop", "support", "admin",
    "ftp", "m", "products", "ns1", "ns2", "vpn",
]

TIMEOUT_SECONDS = 5   # batas tiap lookup agar tidak menggantung
DELAY_SECONDS = 0.2   # jeda antar query — sopan terhadap resolver


def load_wordlist(path):
    """Baca wordlist dari file: satu kata per baris."""
    words = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            word = line.strip().lower()
            if not word or word.startswith("#"):
                continue
            words.append(word)
    return words


def resolves(fqdn):
    """True bila fqdn punya jawaban DNS A/AAAA. Hanya DNS lookup.

    socket.getaddrinfo() memakai resolver sistem (/etc/resolv.conf) dan
    TIDAK membuka koneksi TCP/HTTP ke host target — ia hanya bertanya ke
    DNS resolver: 'alamat IP apa untuk nama ini?' Bila nama tidak ada,
    resolver menjawab NXDOMAIN -> socket.gaierror.
    """
    try:
        infos = socket.getaddrinfo(fqdn, None, proto=socket.IPPROTO_TCP)
    except socket.gaierror:
        return None  # NXDOMAIN / tidak ada jawaban
    except (socket.timeout, OSError):
        return None
    # Ambil IP unik dari jawaban (kolom sockaddr[0]).
    ips = sorted({info[4][0] for info in infos})
    return ips


def main():
    domain = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DOMAIN
    if len(sys.argv) > 2:
        wordlist = load_wordlist(sys.argv[2])
        source = f"file {sys.argv[2]}"
    else:
        wordlist = DEFAULT_WORDLIST
        source = "bawaan (16 kata)"

    socket.setdefaulttimeout(TIMEOUT_SECONDS)

    print(f"Domain   : {domain}")
    print(f"Wordlist : {source} ({len(wordlist)} kata)")
    print("Metode   : socket.getaddrinfo — DNS lookup saja, tanpa HTTP")
    print("-" * 60)

    found = {}
    not_found = []
    for word in wordlist:
        fqdn = f"{word}.{domain}"
        ips = resolves(fqdn)
        if ips:
            found[fqdn] = ips
            print(f"[RESOLVE] {fqdn} -> {', '.join(ips)}")
        else:
            not_found.append(fqdn)
            print(f"[NXDOMAIN] {fqdn}")
        time.sleep(DELAY_SECONDS)

    print("-" * 60)
    print(f"Dicoba   : {len(wordlist)} kandidat")
    print(f"Resolve  : {len(found)}")
    for fqdn, ips in found.items():
        print(f"  - {fqdn} -> {', '.join(ips)}")
    print(f"Tidak ada: {len(not_found)}")
    print("Catatan  : 'resolve' hanya berarti nama ada di DNS publik,")
    print("           bukan berarti ada celah. Validasi lanjutan (apakah")
    print("           host masih hidup, layanan apa, takeover?) hanya")
    print("           boleh dilakukan di dalam scope yang mengizinkan.")


if __name__ == "__main__":
    main()
