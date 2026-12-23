"""Wayback/arsip: analisis PASIF fixture CDX lokal — tanpa request ke target mana pun."""
import json, re
CDX = json.dumps([["original"],  # format CDX API: baris pertama header
    ["https://lab.example/"], ["https://lab.example/api/v2/profil"],
    ["https://lab.example/api/v1/profil?id=1"], ["https://lab.example/admin-old/"],
    ["https://lab.example/backup.zip"], ["https://lab.example/static/app.js"],
    ["https://lab.example/api/v1/profil?id=2"], ["https://lab.example/.env.bak"],
    ["https://lab.example/login"], ["https://lab.example/api/v2/transfer"]])
CURRENT = {"/", "/api/v2/profil", "/api/v2/transfer", "/login", "/static/app.js"}

def parse_cdx(raw):
    rows = json.loads(raw)[1:]
    return sorted({re.sub(r"\?.*", "", r[0].replace("https://lab.example", "")) for r in rows})

def classify(path):
    if path.endswith((".zip", ".bak", ".env")): return "berkas cadangan"
    if path.endswith(".js"): return "JavaScript"
    if "/api/" in path: return "API"
    return "halaman"

def risk(path):
    score = 0
    if path not in CURRENT: score += 2          # lama/terlupakan: kontrol baru mungkin tak ada
    if classify(path) == "berkas cadangan": score += 3
    if "admin" in path or "/v1/" in path: score += 2
    return score

paths = parse_cdx(CDX)
# Ronde 1: parse + dedup parameter -> endpoint unik terkelompok
assert len(paths) == 9 and classify("/backup.zip") == "berkas cadangan"
assert classify("/api/v1/profil") == "API" and classify("/static/app.js") == "JavaScript"
# Ronde 2: endpoint lama berisiko teratas; yang masih current rendah
ranked = sorted(paths, key=risk, reverse=True)
assert ranked[0] in ("/backup.zip", "/.env.bak") and risk("/api/v1/profil") > risk("/api/v2/profil")
assert risk("/login") == 0
# Ronde 3: verifikasi HANYA pasif/in-scope — rencana tak boleh berisi eksploitasi/data orang
plan = [(p, "cek status pasif bila in-scope, jangan ambil isi data") for p in ranked[:5]]
assert len(plan) == 5 and all("jangan ambil" in a for _, a in plan)
print("42 wayback: parse CDX pasif, klasifikasi, ranking endpoint lama OK")
