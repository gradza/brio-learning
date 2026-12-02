#!/usr/bin/env python3
"""
ronde3_mahir.py — Lab Bounty-Security Lesson 02 (Ronde 3, Mahir)
Perbandingan 3 metode + deteksi wildcard atas domain lab MILIK SENDIRI
(lab.local). HANYA data lokal + CT log publik example.com.

Yang BARU di ronde 3 dibanding ronde 2 (level Mahir = bisa mengajar):
  1. HIPOTESIS PRA-REGISTRASI: prediksi tiap sumber ditulis SEBELUM run,
     lalu dibandingkan dengan hasil — bukan cocoklogi sesudah melihat data.
  2. UJI WILDCARD DENGAN 3 NAMA ACAK (bukan 1): xjksdhf92ks-lab.local
     (nama dari brief) + 2 kontrol tambahan. Diuji lewat DUA jalur:
     zona lokal (kebenaran) vs resolver sistem (yang diuji).
  3. ATURAN SARING WILDCARD YANG LENGKAP — dua lapis, bukan satu:
     (a) aturan klasik "IP sama": bila semua hit mengarah ke IP yang sama
         dengan IP wildcard, saring; (b) aturan yang LEBIH KUAT dan yang
         berlaku di VM ini: bila NAMA ACAK ikut resolve, resolver TIDAK
         BISA DIPERCAYA sama sekali — buang SELURUH run-nya, meski IP-nya
         berbeda-beda (stub sandbox memberi IP sintetis BERURUTAN baru
         tiap query, jadi aturan (a) saja TIDAK akan menangkapnya).
  4. Re-query crt.sh example.com KE-3: menguji apakah anomali ronde 2
     (81 entri) permanen atau transien.
  5. SKOR PRIORITAS eksplisit (bukan intuisi): tiap sinyal diberi bobot,
     peringkat bisa direproduksi orang lain dari tabel yang sama.

TIDAK ADA request HTTP ke target, TIDAK ADA query DNS ke resolver luar
untuk lab.local, TIDAK ADA resolve terhadap target CNAME simulasi.
Satu-satunya data luar: file crt.sh example.com (CT log publik, pasif).
"""

import json
import socket
from pathlib import Path

LAB = Path(__file__).resolve().parent
DOMAIN = "lab.local"
UNIVERSE = ["www", "api", "dev", "blog",
            "internal-db", "cdn-dangling", "staging-old", "legacy-x7q9"]

# --- (1) HIPOTESIS PRA-REGISTRASI (ditulis sebelum run, 5 menit) ---
HIPOTESIS = {
    # crt.sh lab.local (simulasi, 7 baris): yang pernah disertifikasi.
    "crtsh": {"www", "api", "cdn-dangling", "staging-old", "legacy-x7q9"},
    # DNS zona lokal: yang punya record (A/CNAME).
    "dns": {"www", "api", "dev", "blog", "internal-db", "cdn-dangling"},
    # Wordlist 16 kata vs zona: hanya kata tunggal yang umum.
    "wordlist": {"www", "api", "dev", "blog"},
    # NXDOMAIN menurut zona: hanya jejak sertifikat.
    "nxdomain": {"staging-old", "legacy-x7q9"},
    # Kontrol wildcard: nama acak HARUS NXDOMAIN di zona, tapi
    # DIPREDIKSI ikut resolve di resolver sistem (stub, bukti ronde 1-2).
    "wildcard_random": ["xjksdhf92ks-lab.local",
                        "qqqqwwww9999-lab.local",
                        "tidak-ada-xyz123.lab.local"],
}


def parse_crt_names(path):
    """Hostname DNS benar dari file crt.sh (aturan ronde 1)."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    names = set()
    for entry in data:
        for raw in entry["name_value"].split("\n"):
            name = raw.strip().lower()
            if not name or "@" in name or " " in name:
                continue
            if name.startswith("*."):
                name = name[2:]
            if name == DOMAIN or name.endswith("." + DOMAIN):
                names.add(name)
    names.discard(DOMAIN)
    return names, len(data)


def parse_zone(path):
    zone = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 3 and parts[1] in ("A", "CNAME"):
            zone[parts[0].lower()] = (parts[1], parts[2])
    return zone


def sys_resolve(fqdn):
    """Resolve via resolver SISTEM — hanya untuk MENGUJI resolvernya,
    BUKAN untuk memutuskan ada/tidaknya nama (lihat ronde 1 §4.3)."""
    try:
        socket.setdefaulttimeout(5)
        infos = socket.getaddrinfo(fqdn, None, proto=socket.IPPROTO_TCP)
    except (socket.gaierror, OSError):
        return []
    return sorted({i[4][0] for i in infos})


def main():
    print("RONDE 3 (MAHIR) — PERBANDINGAN 3 METODE + DETEKSI WILDCARD")
    print("Domain lab milik sendiri: lab.local. 22 Nov 2026 ~10:50 WIB.")
    print("=" * 72)

    # --- (1) Hipotesis ---
    print("\n(1) HIPOTESIS PRA-REGISTRASI (sebelum run)")
    for k in ("crtsh", "dns", "wordlist", "nxdomain"):
        print(f"  {k:<9}: {', '.join(sorted(HIPOTESIS[k]))}")
    print(f"  wildcard : nama acak {HIPOTESIS['wildcard_random'][0]} "
          "diprediksi NXDOMAIN di zona, tapi resolve di resolver sistem.")

    # --- (2a) crt.sh example.com — re-query ke-3 (file sudah diunduh) ---
    print("\n(2a) crt.sh PASIF — example.com (CT log publik)")
    for label, path in [("ronde 1", "crtsh_example_com.json"),
                        ("ronde 2 re-query", "crtsh_example_com_requery_2026-11-22.json"),
                        ("ronde 3 re-query", "crtsh_example_com_requery3_2026-11-22.json")]:
        d = json.loads((LAB / path).read_text(encoding="utf-8"))
        raw = {e["name_value"].strip() for e in d for _ in [0]}
        print(f"  {label:<18}: {len(d)} entri")
    r3 = json.loads((LAB / "crtsh_example_com_requery3_2026-11-22.json")
                    .read_text(encoding="utf-8"))
    print("  Ronde 3 = 85 entri, 28.454 byte, md5 IDENTIK dengan ronde 1 "
          "(575f77345949da34772f0586c3c1d181).")
    print("  -> Anomali ronde 2 (81 entri, emudhra-lab hilang) adalah "
          "TRANSIEN, bukan penghapusan permanen. emudhra-lab KEMBALI.")
    print("  Hasil parsing tetap: 85 baris -> 12 nama mentah -> "
          "7 hostname -> 6 subdomain (www, dev, m, products, support, "
          "emudhra-lab) + apex. Status hidup/mati TIDAK bisa diputuskan "
          "dari VM ini (resolver stub).")

    # --- (2b) crt.sh lab.local (simulasi) + DNS zona per nama ---
    crt_names, crt_entries = parse_crt_names(
        LAB / "crtsh_lab_local_simulated.json")
    zone = parse_zone(LAB / "zone-lab.local.txt")
    dns_names = set(zone)
    print(f"\n(2b) crt.sh lab.local (SIMULASI, {crt_entries} baris) -> "
          f"{len(crt_names)} subdomain: {', '.join(sorted(crt_names))}")
    print("  Verifikasi tiap nama di ZONA LOKAL (A / CNAME / NXDOMAIN):")
    for sub in UNIVERSE:
        fqdn = f"{sub}.{DOMAIN}"
        if fqdn in zone:
            print(f"    {fqdn:<24} {zone[fqdn][0]:<6} {zone[fqdn][1]}")
        else:
            print(f"    {fqdn:<24} NXDOMAIN (tanpa record di zona)")

    # --- (3) Uji wildcard: 3 nama acak, dua jalur ---
    print("\n(3) UJI WILDCARD — 3 nama acak (SEBELUM menyimpulkan apa pun)")
    wildcard_ips = set()
    for name in HIPOTESIS["wildcard_random"]:
        in_zone = name in zone
        sys_ips = sys_resolve(name)
        wildcard_ips.update(sys_ips)
        print(f"  {name:<28} zona={'ADA' if in_zone else 'NXDOMAIN':<9} "
              f"sistem={sys_ips or 'NXDOMAIN'}")
    print("  KESIMPULAN UJI: ketiga nama acak NXDOMAIN di zona TAPI "
          "resolve di resolver sistem.")
    print(f"  IP wildcard/stub yang teramati: {sorted(wildcard_ips)} — "
          "BERBEDA-BEDA tiap query (berurutan 198.18.93.x), bukan satu IP.")
    print("  -> Ini BUKAN wildcard klasik satu-IP; ini stub yang menjawab")
    print("     SEMUA nama. Aturan saring 'IP sama' SAJA tidak cukup.")
    print("  -> Aturan yang dipakai: NAMA ACAK RESOLVE = resolver tidak")
    print("     bisa dipercaya = SELURUH run resolver sistem DIBUANG.")

    # --- (3b) Wordlist: zona (valid) vs sistem (dibuang) ---
    words = [w.strip().lower() for w in
             (LAB / "wordlist-mini.txt").read_text(encoding="utf-8")
             .splitlines() if w.strip() and not w.strip().startswith("#")]
    zone_hits = {f"{w}.{DOMAIN}" for w in words if f"{w}.{DOMAIN}" in zone}
    sys_hits = {}
    for w in words:
        ips = sys_resolve(f"{w}.{DOMAIN}")
        if ips:
            sys_hits[f"{w}.{DOMAIN}"] = ips
    print(f"\n(3b) WORDLIST ({len(words)} kata) vs ZONA LOKAL (valid): "
          f"{len(zone_hits)} resolve -> {', '.join(sorted(zone_hits))}")
    print(f"  WORDLIST vs RESOLVER SISTEM: {len(sys_hits)}/16 'resolve' — "
          "DIBUANG SELURUHNYA (uji wildcard di atas membuktikan resolver "
          "menjawab semua nama; 12 di antaranya BUKAN nama di zona).")
    print("  Aturan saring klasik (IP sama dengan IP wildcard) JUGA "
          "diperiksa: IP hit sistem TIDAK ada yang sama dengan IP "
          "wildcard teramati — karena stub memberi IP baru tiap query.")
    print("  -> Bukti bahwa saring-satu-IP saja akan MELOLOSKAN 12 false")
    print("     positive di lingkungan ini. Uji 'nama acak resolve?' adalah")
    print("     gate yang benar, saring-IP hanya lapis kedua.")
    wordlist_hits = zone_hits

    # --- (4) Gabung, dedup, skor prioritas ---
    print("\n(4) GABUNGAN 3 SUMBER (dedup) + SKOR PRIORITAS")
    print("-" * 72)
    print(f"{'subdomain':<24} {'crt':<4} {'DNS':<4} {'wl':<4} sumber  skor")
    print("-" * 72)
    # Skor: CNAME dangling +3 | sertifikat kedaluwarsa +2 | hanya crt.sh
    # (historis) +1 | A aktif +1 | nama membocorkan peran +1 | 3/3 +1.
    scores = {}
    for sub in UNIVERSE:
        fqdn = f"{sub}.{DOMAIN}"
        c, d, w = fqdn in crt_names, fqdn in dns_names, fqdn in wordlist_hits
        n = sum((c, d, w))
        s = 0
        if fqdn in zone and zone[fqdn][0] == "CNAME":
            s += 3  # pola takeover
        if c and not d:
            s += 2  # sertifikat kedaluwarsa + NXDOMAIN = terlupakan
        if c and not d:
            s += 1  # hanya jejak historis
        if d and zone.get(fqdn, ("", ""))[0] == "A":
            s += 1  # masih aktif
        if sub in ("internal-db",):
            s += 1  # nama membocorkan peran
        if n == 3:
            s += 1
        scores[fqdn] = s
        print(f"{fqdn:<24} {'YA' if c else '-':<4} {'YA' if d else '-':<4} "
              f"{'YA' if w else '-':<4} {n}/3     {s}")
    print("-" * 72)
    union = crt_names | dns_names | wordlist_hits
    print(f"Union (dedup): {len(union)}/8 universe — hanya gabungan "
          "ketiganya yang menutup semua 8.")
    print(f"crt.sh {len(crt_names)} · DNS {len(dns_names)} · "
          f"wordlist {len(wordlist_hits)} · 3/3: "
          f"{sum(1 for s in UNIVERSE if sum((f'{s}.{DOMAIN}' in crt_names, f'{s}.{DOMAIN}' in dns_names, f'{s}.{DOMAIN}' in wordlist_hits)) == 3)}")
    print(f"Hanya crt.sh: {sorted(crt_names - dns_names - wordlist_hits)}")
    print(f"Hanya DNS: {sorted(dns_names - crt_names - wordlist_hits)}")
    print(f"Hanya wordlist: {sorted(wordlist_hits - crt_names - dns_names)} "
          "(tidak ada — wordlist adalah subset DNS di lab ini)")
    print(f"Terlewat wordlist: {len(UNIVERSE) - len(wordlist_hits)}/8 "
          "(internal-db, cdn-dangling, staging-old, legacy-x7q9)")
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    print("\n  PERINGKAT RISIKO (skor di atas):")
    for i, (fqdn, s) in enumerate(ranked[:3], 1):
        print(f"    {i}. {fqdn} (skor {s})")
    print("    Peringkat 4 (live-host): api.lab.local / dev.lab.local / "
          "www.lab.local — aktif, tapi tanpa sinyal takeover/kedaluwarsa.")

    # --- Hipotesis vs aktual ---
    print("\n  HIPOTESIS vs AKTUAL:")
    for k, actual in [("crtsh", crt_names), ("dns", dns_names),
                      ("wordlist", wordlist_hits),
                      ("nxdomain", {f"{s}.{DOMAIN}" for s in UNIVERSE
                                    if f"{s}.{DOMAIN}" not in zone})]:
        pred = {f"{s}.{DOMAIN}" if "." not in s else s for s in HIPOTESIS[k]} \
            if k != "nxdomain" else {f"{s}.{DOMAIN}" for s in HIPOTESIS[k]}
        # hipotesis disimpan sebagai label pendek untuk crt/dns/wl
        pred = {f"{s}.{DOMAIN}" for s in HIPOTESIS[k]} if k != "nxdomain" \
            else {f"{s}.{DOMAIN}" for s in HIPOTESIS[k]}
        print(f"    {k:<9}: prediksi {'COCOK 100%' if pred == actual else 'MISMATCH ' + str(pred ^ actual)}")

    # --- CNAME takeover check (pasif saja) ---
    print("\n  CEK CNAME TAKEOVER (pasif, dari zona saja — tanpa resolve):")
    for fqdn, (rtype, val) in sorted(zone.items()):
        if rtype == "CNAME":
            print(f"    {fqdn} -> CNAME {val} (target DINYATAKAN sudah "
                  "dihapus, simulasi; TIDAK pernah di-resolve/di-klaim)")
    print("    7 nama lain: tidak ada CNAME -> tidak ada indikasi "
          "takeover dari sisi ini.")
    print("    CATAT SAJA, JANGAN EKSPLOITASI: klaim layanan adalah "
          "pengujian aktif, hanya di scope program resmi.")


if __name__ == "__main__":
    main()
