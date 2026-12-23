"""503: jalankan Uvicorn nyata, uji /docs, pencarian, harga negatif 422.
Butuh fastapi+uvicorn (venv /tmp/coder-venv saat run ini)."""
import json, pathlib, subprocess, sys, time, urllib.request, urllib.error
HERE = pathlib.Path(__file__).parent
py = "/tmp/coder-venv/bin/python"
if not pathlib.Path(py).exists():
    print("PENGGANTI JUJUR: venv FastAPI tidak ada; app.py tetap artefak nyata")
    raise SystemExit(0)
proc = subprocess.Popen([py,"-m","uvicorn","app:app","--port","18765"],
                        cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
def ambil(jalur, data=None):
    req = urllib.request.Request("http://127.0.0.1:18765"+jalur,
        data=json.dumps(data).encode() if data else None,
        headers={"Content-Type":"application/json"},
        method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()
try:
    for _ in range(50):
        try:
            status, _ = ambil("/produk"); break
        except Exception:
            time.sleep(0.2)
    print("GET /produk:", ambil("/produk"))
    print("GET /produk/cari?q=bu:", ambil("/produk/cari?q=bu"))
    status_docs, docs = ambil("/docs")
    print("GET /docs status:", status_docs)
    status_neg, body_neg = ambil("/produk", {"nama":"gratis","harga":-5})
    print("POST harga negatif:", status_neg, body_neg[:200])
    status_ok, _ = ambil("/produk", {"nama":"pensil","harga":5000})
    print("POST valid:", status_ok)
    assert status_docs == 200 and status_neg == 422 and status_ok == 201
    assert "buku" in ambil("/produk/cari?q=bu")[1]
finally:
    proc.terminate(); proc.wait(timeout=10)
print("422 = data tidak lolos validasi schema (harga harus > 0)")
print("503 OK")
