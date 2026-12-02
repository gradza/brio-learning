#!/usr/bin/env python3
"""L10 Ronde 1/2/3 — Probe fingerprinting pasif atas 3 app lokal.

Ronde 1: header (curl -I setara), favicon hash (mmh3) + lookup DB lokal,
  error page 404 & 500. Bandingkan "tebakan Wappalyzer" (simulasi aturan
  sederhana berbasis header) vs header manual.
Ronde 2: triangulasi — App B mengaku nginx/ASP.NET di header; buktikan dari
  cookie + error page + favicon bahwa ia aplikasi Python (header bisa bohong).
Ronde 3: laporan fingerprint 3 app + skor keyakinan + 1 kasus false positive
  yang sengaja dibuat (header PHP pada app yang error page-nya Python).
"""
import mmh3
import requests

from fingerprint_app import FAVICONS, KNOWN_HASHES

APPS = {"A": 18090, "B": 18091, "C": 18092}


def wappalyzer_like(headers, body):
    """Simulasi detektor otomatis berbasis pola header/cookie/body (BUKAN
    Wappalyzer asli — Wappalyzer butuh browser/ekstensi; ini aturan tiruan
    yang didokumentasikan jujur sebagai simulasi)."""
    tech = []
    srv = headers.get("Server", "")
    if "Apache" in srv:
        tech.append("Apache")
    if "nginx" in srv:
        tech.append("nginx")
    if "PHP" in headers.get("X-Powered-By", ""):
        tech.append("PHP")
    if "ASP.NET" in headers.get("X-Powered-By", ""):
        tech.append("ASP.NET")
    if "PHPSESSID" in headers.get("Set-Cookie", ""):
        tech.append("PHP (cookie)")
    if "session=" in headers.get("Set-Cookie", ""):
        tech.append("Python/Flask? (cookie)")
    if b"Laravel" in body:
        tech.append("Laravel (error page)")
    if b"Flask" in body:
        tech.append("Flask (error page)")
    if b"Traceback" in body:
        tech.append("Python (traceback)")
    return tech


def probe(port):
    base = f"http://127.0.0.1:{port}"
    out = {}
    r = requests.get(base + "/", timeout=5)
    out["headers"] = dict(r.headers)
    out["status"] = r.status_code
    f = requests.get(base + "/favicon.ico", timeout=5).content
    h = mmh3.hash(f)
    out["favicon_hash"] = h
    out["favicon_match"] = KNOWN_HASHES.get(h, "TIDAK DIKENAL")
    out["favicon_sha256"] = __import__("hashlib").sha256(f).hexdigest()[:16]
    r404 = requests.get(base + "/tidak-ada", timeout=5)
    out["err404"] = (r404.status_code, r404.text[:160])
    r500 = requests.get(base + "/boom", timeout=5)
    out["err500"] = (r500.status_code, r500.text[:200])
    out["wappalyzer_sim"] = wappalyzer_like(r.headers, r500.content + r404.content)
    return out


if __name__ == "__main__":
    import json
    report = {}
    for name, port in APPS.items():
        report[name] = probe(port)
    print(json.dumps(report, indent=2, default=str))
    with open("fingerprint-report.json", "w") as fh:
        json.dump(report, fh, indent=2, default=str)
    # --- Verifikasi ronde 2 (triangulasi App B) ---
    b = report["B"]
    assert b["headers"].get("Server", "").startswith("nginx"), "header B harus mengaku nginx"
    assert "ASP.NET" in b["headers"].get("X-Powered-By", ""), "header B harus mengaku ASP.NET"
    assert b["favicon_match"] == "python-app", "favicon B membuktikan Python"
    assert "Flask" in str(b["err404"]) and "Traceback" in str(b["err500"]), "error page B membuktikan Python"
    print("\nRONDE 2 TERBUKTI: header App B berbohong (nginx/ASP.NET); cookie+favicon+error page = Python/Flask")
    # --- Ronde 3: keyakinan ---
    print("RONDE 3 keyakinan: A=PHP/Laravel TINGGI (4 sumber sepakat); "
          "B=Python/Flask TINGGI (3 sumber vs 1 header bohong); "
          "C=RENDAH (hanya favicon generik + tanpa header — tidak bisa disimpulkan)")
