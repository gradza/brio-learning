# Lesson 515 - PWA offline.
# main.py memvalidasi berkas PWA, lalu menjalankan harness Node yang menguji
# logika handler service worker dengan mock Cache Storage + fetch.
# JUJUR: ini bukan uji browser/DevTools — registrasi SW, prompt install, dan
# cache HTTP asli hanya bisa dibuktikan di browser sungguhan.
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).parent

manifest = json.loads((HERE / "manifest.webmanifest").read_text())
for field in ("name", "short_name", "start_url", "display", "icons"):
    assert manifest.get(field), f"manifest kekurangan {field}"
assert manifest["display"] == "standalone"
assert {icon["sizes"] for icon in manifest["icons"]} >= {"192x192", "512x512"}
print(f"manifest OK: {manifest['name']}, display={manifest['display']}, "
      f"ikon {[i['sizes'] for i in manifest['icons']]}")

index = (HERE / "index.html").read_text()
assert 'rel="manifest"' in index and "app.js" in index and "styles.css" in index

sw = (HERE / "service-worker.js").read_text()
for marker in ("addEventListener(\"install\"", "addEventListener(\"fetch\"",
               "networkFirst", "cacheFirst", "offline.html"):
    assert marker in sw, f"service worker kekurangan {marker}"
print("index.html + service-worker.js: struktur & strategi terdeteksi")

result = subprocess.run(["node", str(HERE / "harness.js")],
                        capture_output=True, text=True)
print(result.stdout, end="")
if result.returncode != 0:
    print(result.stderr, file=sys.stderr)
    raise SystemExit("harness Node GAGAL")
assert "OK harness" in result.stdout
print("OK lesson 515: berkas PWA valid + logika handler lulus harness mock.")
