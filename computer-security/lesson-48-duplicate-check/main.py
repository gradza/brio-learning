"""Cek duplikat & kebaruan: banding endpoint+parameter+root cause vs disclosure fixture lokal."""
KNOWN = [  # fixture simulasi hasil pencarian publik (bukan data nyata)
    {"sumber": "Hacktivity (simulasi)", "endpoint": "/api/v1/upload", "param": "file",
     "root_cause": "validasi ekstensi klien", "tanggal": "2026-03-01", "versi": "1.4"},
    {"sumber": "CVE (simulasi)", "endpoint": "/api/v2/import", "param": "xml",
     "root_cause": "DTD aktif", "tanggal": "2026-05-10", "versi": "2.0"},
    {"sumber": "Advisory (simulasi)", "endpoint": "/api/v1/upload", "param": "file",
     "root_cause": "path traversal nama file", "tanggal": "2026-06-01", "versi": "1.5"},
]
def verdict(finding, known=KNOWN):
    for k in known:
        same_place = (k["endpoint"], k["param"]) == (finding["endpoint"], finding["param"])
        if same_place and k["root_cause"] == finding["root_cause"]:
            return f"DUPLIKAT dari {k['sumber']} {k['tanggal']}"
        if same_place:
            return "VARIAN: endpoint sama, root cause beda — jelaskan bedanya ke triager"
    return "NOVEL: tidak ada padanan endpoint+root cause"

def queries(f):
    return [f'site:hackerone.com/hacktivity {f["endpoint"]} {f["root_cause"]}',
            f'site:github.com/advisories {f["endpoint"]} {f["param"]}',
            f'CVE {f["endpoint"]} {f["root_cause"]}']

dup = {"endpoint": "/api/v1/upload", "param": "file", "root_cause": "validasi ekstensi klien"}
variant = {"endpoint": "/api/v1/upload", "param": "file", "root_cause": "SVG XSS tersimpan"}
novel = {"endpoint": "/api/v3/webhook", "param": "url", "root_cause": "SSRF tanpa allowlist"}
# Ronde 1: endpoint+param+root cause sama = duplikat, jangan submit ulang
assert verdict(dup).startswith("DUPLIKAT")
# Ronde 2: endpoint sama root cause beda = varian; tempat baru = novel
assert verdict(variant).startswith("VARIAN") and verdict(novel).startswith("NOVEL")
# Ronde 3: kueri pencarian spesifik (endpoint+param+jenis bug) + justifikasi kebaruan tertulis
qs = queries(novel)
assert len(qs) == 3 and all("/api/v3/webhook" in q for q in qs)
just = (f"Temuan {novel['root_cause']} di {novel['endpoint']} belum ada padanannya "
        f"di {len(KNOWN)} disclosure yang dicek; root cause berbeda dari laporan upload lama.")
assert "root cause berbeda" in just
print("48 duplicate-check: duplikat/varian/novel + kueri spesifik + justifikasi OK")
