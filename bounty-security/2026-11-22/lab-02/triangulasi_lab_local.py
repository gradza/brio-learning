#!/usr/bin/env python3
"""
triangulasi_lab_local.py — Lab Bounty-Security Lesson 02 (Ronde 2)
Triangulasi 3 sumber atas domain lab MILIK SENDIRI (lab.local):
  1. crt.sh (CT log) — di sini SIMULASI (crtsh_lab_local_simulated.json),
     karena lab.local bukan domain publik dan tidak punya CT log nyata.
     Datanya dimodelkan dari pola crt.sh example.com ronde 1 (struktur
     field, issuer, rentang tanggal yang sama).
  2. DNS (A / CNAME / NXDOMAIN) — dari zone-lab.local.txt, BUKAN dari
     resolver sistem. Alasan: resolver sistem VM menjawab SEMUA nama
     dengan IP sintetis 198.18.93.x (bukti ronde 1); getaddrinfo/dig
     sistem TIDAK BOLEH dipakai untuk memutuskan ada/tidaknya nama.
     /etc/hosts juga read-only di VM ini (squashfs ro), jadi
     hosts-lab.local dibaca sebagai pengganti /etc/hosts (NSS `files`
     didahulukan atas `dns` — konsistensinya dicek di bawah).
  3. Wordlist — wordlist-mini.txt ronde 1 (16 kata), dijalankan HANYA
     terhadap zona lokal di atas, tanpa satu pun paket ke luar.

TIDAK ADA request HTTP ke target, TIDAK ADA query DNS ke resolver luar
untuk lab.local. Satu-satunya data luar yang dipakai adalah file crt.sh
example.com ronde 1 + hasil re-query-nya (CT log publik, pasif).

Cara pakai:
    python3 triangulasi_lab_local.py
Keluaran: tabel perbandingan 3 sumber + subdomain yang terlewat wordlist
+ 3 prioritas risiko. Jalankan dengan `| tee hasil-triangulasi-lab-local.txt`
agar buktinya tersimpan.
"""

import json
import socket
from pathlib import Path

LAB = Path(__file__).resolve().parent
DOMAIN = "lab.local"

# Universe lab: 8 subdomain dummy (6-8 sesuai brief; dipilih 8).
UNIVERSE = [
    "www", "api", "dev", "blog",
    "internal-db", "cdn-dangling", "staging-old", "legacy-x7q9",
]


def parse_crt(path):
    """Himpunan hostname DNS benar dari file crt.sh (simulasi lab.local).

    Aturan yang sama seperti ronde 1: strip wildcard '*.', buang SAN email
    dan teks CN, buang nama dari domain lain (akhiran mirip != subdomain).
    """
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    names = set()
    for entry in data:
        for raw in entry["name_value"].split("\n"):
            name = raw.strip().lower()
            if not name or "@" in name or " " in name:
                continue  # SAN email / teks Common Name, bukan hostname
            if name.startswith("*."):
                name = name[2:]
            if name == DOMAIN or name.endswith("." + DOMAIN):
                names.add(name)
    names.discard(DOMAIN)  # apex bukan subdomain
    return names, len(data)


def parse_zone(path):
    """Zona lokal -> {fqdn: (tipe, nilai)}; nama tanpa record = NXDOMAIN."""
    zone = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 3 and parts[1] in ("A", "CNAME"):
            zone[parts[0].lower()] = (parts[1], parts[2])
    return zone


def parse_hosts(path):
    """hosts-lab.local -> {fqdn: ip}; pengganti /etc/hosts (read-only)."""
    hosts = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2:
            for name in parts[1:]:
                hosts[name.lower()] = parts[0]
    return hosts


def main():
    print("TRIANGULASI 3 SUMBER — lab.local (Ronde 2, 22 Nov 2026)")
    print("Domain lab milik sendiri; TIDAK ADA trafik ke target mana pun.")
    print("=" * 70)

    # --- Sumber 1: crt.sh (simulasi) ---
    crt_names, crt_entries = parse_crt(LAB / "crtsh_lab_local_simulated.json")
    print(f"[crt.sh SIMULASI] {crt_entries} baris sertifikat "
          f"-> {len(crt_names)} subdomain: {', '.join(sorted(crt_names))}")

    # --- Sumber 2: DNS lokal (zona + hosts) ---
    zone = parse_zone(LAB / "zone-lab.local.txt")
    hosts = parse_hosts(LAB / "hosts-lab.local")
    print(f"[DNS lokal] zona: {len(zone)} record; "
          f"hosts-lab.local: {len(hosts)} entri A")
    # Cek konsistensi: tiap A di hosts harus sama dengan A di zona.
    mismatch = [n for n, ip in hosts.items()
                if zone.get(n, (None, None)) != ("A", ip)]
    print("[DNS lokal] hosts vs zona konsisten: "
          + ("YA" if not mismatch else f"TIDAK: {mismatch}"))
    dns_names = set(zone)  # nama yang punya record A ATAU CNAME

    # --- Kontrol: resolver sistem (BUKTI, bukan sumber kebenaran) ---
    try:
        socket.setdefaulttimeout(5)
        ctrl = socket.getaddrinfo("tidak-ada-xyz123.lab.local", None,
                                  proto=socket.IPPROTO_TCP)
        ctrl_ip = sorted({i[4][0] for i in ctrl})
    except (socket.gaierror, OSError):
        ctrl_ip = []
    print(f"[KONTROL] getaddrinfo sistem atas nama ngawur "
          f"tidak-ada-xyz123.lab.local -> {ctrl_ip or 'NXDOMAIN'}")
    print("          (IP sintetis = stub sandbox menjawab semua nama; "
          "hasil ini DIABAIKAN — lihat ronde 1 §4.3)")

    # --- Sumber 3: wordlist, HANYA terhadap zona lokal ---
    words = [w.strip().lower() for w in
             (LAB / "wordlist-mini.txt").read_text(encoding="utf-8")
             .splitlines() if w.strip() and not w.strip().startswith("#")]
    wordlist_hits = {f"{w}.{DOMAIN}" for w in words
                     if f"{w}.{DOMAIN}" in dns_names}
    print(f"[wordlist] {len(words)} kata dicoba (lokal saja) "
          f"-> {len(wordlist_hits)} resolve: {', '.join(sorted(wordlist_hits))}")

    # --- Tabel perbandingan 3 sumber ---
    print()
    print("TABEL PERBANDINGAN 3 SUMBER (8 subdomain lab)")
    print("-" * 70)
    print(f"{'subdomain':<24} {'crt.sh':<7} {'DNS':<6} {'wordlist':<9} sumber")
    print("-" * 70)
    only_crt, only_dns, all_three, missed = [], [], [], []
    for sub in UNIVERSE:
        fqdn = f"{sub}.{DOMAIN}"
        c = fqdn in crt_names
        d = fqdn in dns_names
        w = fqdn in wordlist_hits
        n = sum((c, d, w))
        if c and not d and not w:
            only_crt.append(fqdn)
        if d and not c and not w:
            only_dns.append(fqdn)
        if c and d and w:
            all_three.append(fqdn)
        if not w:
            missed.append(fqdn)
        print(f"{fqdn:<24} {'YA' if c else '-':<7} {'YA' if d else '-':<6} "
              f"{'YA' if w else '-':<9} {n}/3")
    print("-" * 70)
    print(f"Total universe : {len(UNIVERSE)} subdomain")
    print(f"crt.sh         : {len(crt_names)} "
          f"({len(crt_names) / len(UNIVERSE):.0%})")
    print(f"DNS (A/CNAME)  : {len(dns_names)} "
          f"({len(dns_names) / len(UNIVERSE):.0%})")
    print(f"wordlist       : {len(wordlist_hits)} "
          f"({len(wordlist_hits) / len(UNIVERSE):.0%})")
    print(f"Ketiga sumber  : {len(all_three)} -> {', '.join(all_three)}")
    print(f"Hanya crt.sh   : {len(only_crt)} -> {', '.join(only_crt)}")
    print(f"Hanya DNS      : {len(only_dns)} -> {', '.join(only_dns)}")
    print()
    print("SUBDOMAIN YANG TERLEWAT WORDLIST "
          f"({len(missed)}/{len(UNIVERSE)} = {len(missed) / len(UNIVERSE):.0%}):")
    reasons = {
        "internal-db.lab.local": "tidak ada di wordlist — kata majemuk "
            "'internal-db' bukan kata umum; wordlist 16 kata hanya punya "
            "kata tunggal (dev, api, blog, ...).",
        "cdn-dangling.lab.local": "tidak ada di wordlist — kata majemuk "
            "ber-hyphen 'cdn-dangling'; penebak kata tunggal tidak akan "
            "pernah menebaknya.",
        "staging-old.lab.local": "tidak ada di wordlist — 'staging' ADA, "
            "tapi 'staging-old' (ber-hyphen) tidak; wordlist tidak mengenal "
            "varian sufiks.",
        "legacy-x7q9.lab.local": "tidak ada di wordlist — pola acak "
            "'x7q9'; TIDAK ADA wordlist yang berisi nama acak. Hanya CT "
            "log (atau kebocoran lain) yang bisa menemukannya.",
    }
    for fqdn in missed:
        print(f"  - {fqdn}: {reasons[fqdn]}")
    print()
    print("DETAIL DNS PER NAMA (A / CNAME / NXDOMAIN):")
    for sub in UNIVERSE:
        fqdn = f"{sub}.{DOMAIN}"
        if fqdn in zone:
            rtype, val = zone[fqdn]
            extra = ""
            if rtype == "CNAME":
                extra = " -> target DINYATAKAN mati (simulasi, " \
                    "tidak pernah di-resolve ke internet)"
            print(f"  - {fqdn}: {rtype} {val}{extra}")
        else:
            print(f"  - {fqdn}: NXDOMAIN (tidak ada record di zona lokal)")
    print()
    print("3 PRIORITAS PALING BERISIKO (di dunia nyata — di lab ini hanya")
    print("dicatat, TIDAK diuji aktif karena ini lab lokal simulasi):")
    print("  1. cdn-dangling.lab.local — CNAME dangling ke layanan pihak")
    print("     ketiga yang sudah dihapus (brio-lab-deleted-9f3a2.github.io)")
    print("     + sertifikat kedaluwarsa 2025-06-01: pola klasik subdomain")
    print("     takeover; verifikasi pasif dulu apakah layanan itu masih")
    print("     bisa diklaim, dan hanya di dalam scope program resmi.")
    print("  2. staging-old.lab.local — hanya ada di crt.sh (sertifikat")
    print("     2016-2018, kedaluwarsa), kini NXDOMAIN, tidak ada di")
    print("     wordlist: staging yang terlupakan; pernah aktif, bisa hidup")
    print("     lagi bila DNS dihidupkan ulang; butuh verifikasi pasif")
    print("     (riwayat sertifikat, CNAME lama, jejak arsip).")
    print("  3. legacy-x7q9.lab.local — hanya ada di crt.sh (sertifikat")
    print("     2018-2019, kedaluwarsa), kini NXDOMAIN, pola acak yang")
    print("     TIDAK MUNGKIN ditemukan wordlist: bukti buta wordlist;")
    print("     verifikasi pasif yang sama seperti #2 sebelum apa pun.")
    print("  (Peringkat 4: internal-db.lab.local — A aktif, namanya")
    print("   membocorkan peran 'db', tidak ada di crt.sh maupun wordlist;")
    print("   kalah prioritas dari ketiganya karena tidak ada sinyal")
    print("   takeover/kedaluwarsa — tapi tetap dicatat sebagai paparan.)")


if __name__ == "__main__":
    main()
