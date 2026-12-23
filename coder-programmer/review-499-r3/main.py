"""499 ronde 3 — SW fallback: harness Node + cek statis (stdlib, assert).

JUJUR: tanpa DevTools/browser. harness.js menjalankan service-worker.js
asli di vm Node dengan mock caches/fetch; perilaku browser asli (siklus
hidup SW, update, header) tidak dibuktikan di sini.
"""
import json
import shutil
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent


def main() -> None:
    sw = (BASE / "service-worker.js").read_text(encoding="utf-8")
    offline = (BASE / "offline.html").read_text(encoding="utf-8")
    assert 'id="coba-lagi"' in offline and "Coba lagi" in offline and "reload" in offline
    # Precache inti saja: tanpa route lain, tanpa API.
    shell = sw.split("APP_SHELL = [")[1].split("]")[0]
    for wajib in ["/index.html", "/offline.html", "/styles.css", "/app.js"]:
        assert wajib in shell, wajib
    assert "tentang" not in shell and "/api/" not in shell
    # Aturan handler tertulis eksplisit.
    assert 'req.method !== "GET"' in sw, "non-GET harus lolos tanpa cache"
    assert 'req.mode === "navigate"' in sw and 'caches.match("/offline.html")' in sw
    assert sw.count("res.ok") >= 2, "navigasi + statis: non-ok jangan cache"
    assert "STATIC_EXT" in sw and "url.origin === self.location.origin" in sw
    node = shutil.which("node")
    assert node, "node tidak ditemukan untuk harness"
    r = subprocess.run([node, str(BASE / "harness.js")], capture_output=True,
                       text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert out["precache"] == ["/", "/app.js", "/index.html", "/offline.html", "/styles.css"], out
    assert out["online_utama"] and out["s1_reload_offline"], out
    assert out["s2_route_baru_offline"], out
    assert out["s3_online_lagi"], "route normal tidak boleh terjebak offline"
    assert out["post_status"] == 200 and out["get_api_status"] == 200
    assert out["statis_404_status"] == 404
    assert out["ada_api_di_cache"] is False, "POST/API tidak boleh masuk cache"
    assert out["ada_404_di_cache"] is False, "respons non-ok tidak boleh di-cache"
    baris = ["# 499 — Bukti harness simulasi SW", "",
             f"Precache: {out['precache']}",
             f"S1 reload utama offline -> cache beranda: {out['s1_reload_offline']}",
             f"S2 /tentang.html belum dikunjungi, offline -> offline.html + tombol coba lagi: {out['s2_route_baru_offline']}",
             f"S3 online lagi /tentang.html -> halaman asli (tak terjebak): {out['s3_online_lagi']}",
             f"POST /api/kupon status {out['post_status']}, GET /api/data status {out['get_api_status']}, "
             f"ada API di cache: {out['ada_api_di_cache']}",
             f"Statis 404 /hilang.css status {out['statis_404_status']}, masuk cache: {out['ada_404_di_cache']}",
             f"Kunci cache akhir: {out['kunci_cache']}", "",
             "Jujur: ini harness vm Node dengan mock caches/fetch yang menjalankan "
             "service-worker.js asli, BUKAN DevTools/browser — siklus hidup SW, "
             "update versi, dan perilaku cache browser asli belum dibuktikan."]
    (BASE / "HASIL.md").write_text("\n".join(baris) + "\n", encoding="utf-8")
    for b in baris[2:8]:
        print(b)
    print("499 PASS")


if __name__ == "__main__":
    main()
