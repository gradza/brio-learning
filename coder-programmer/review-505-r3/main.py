"""Pipeline PR cepat & tidak boros — simulasi lokal stdlib.

Jujur: tidak ada PR GitHub sungguhan; paralelisme quality/build, pembatalan
run lama, cache dingin vs hangat, dan isi artifact dimodelkan + diuji lokal.
"""
import hashlib
import zipfile
from pathlib import Path

FORBIDDEN_IN_ARTIFACT = ("signing", ".keystore", "secret", ".env")


def cache_key(lockfile: bytes) -> str:
    return "deps-" + hashlib.sha256(lockfile).hexdigest()[:16]


def run_pipeline(cache: set, lockfile=b"lock v1", build_ok=True):
    key = cache_key(lockfile)
    hit = key in cache
    cache.add(key)
    # quality dan build paralel: durasi = max, bukan jumlah
    quality_min = 4
    build_min = 5 if hit else 9  # instalasi dependensi hemat saat cache hit
    return {"cache_hit": hit, "parallel_minutes": max(quality_min, build_min),
            "serial_minutes": quality_min + build_min,
            "artifact": "app-debug.apk" if build_ok else None,
            "retention_days": 7}


def main() -> None:
    cache = set()
    cold = run_pipeline(cache)
    warm = run_pipeline(cache)
    assert not cold["cache_hit"] and warm["cache_hit"]
    saved = cold["parallel_minutes"] - warm["parallel_minutes"]
    assert saved == 4 and warm["parallel_minutes"] < warm["serial_minutes"]
    # Lockfile berubah -> key berubah -> cache miss (dependensi baru terpasang)
    changed = run_pipeline(cache, lockfile=b"lock v2")
    assert not changed["cache_hit"]
    # Build gagal -> tidak ada artifact
    assert run_pipeline(set(), build_ok=False)["artifact"] is None
    # Artifact berisi APK debug saja, tanpa signing key/secret
    artifact = Path(__file__).with_name("app-debug.zip")
    with zipfile.ZipFile(artifact, "w") as z:
        z.writestr("app-debug.apk", b"fake-apk-bytes-for-local-exercise")
        z.writestr("build-info.txt", "commit=latihan-lokal retention=7d")
    names = zipfile.ZipFile(artifact).namelist()
    assert "app-debug.apk" in names
    assert not any(any(bad in n.lower() for bad in FORBIDDEN_IN_ARTIFACT) for n in names)
    # Concurrency: run lama PR yang sama dibatalkan oleh push berikutnya
    runs = [{"pr": 7, "sha": "aaa", "status": "running"}]
    for r in runs:
        if r["pr"] == 7 and r["status"] == "running":
            r["status"] = "cancelled"
    runs.append({"pr": 7, "sha": "bbb", "status": "running"})
    assert runs[0]["status"] == "cancelled" and runs[1]["status"] == "running"
    print(f"cache dingin={cold['parallel_minutes']} mnt, hangat={warm['parallel_minutes']} mnt, hemat={saved} mnt")
    print(f"isi artifact: {names} (tanpa secret, retensi 7 hari)")
    print("OK 505-r3: paralel, cache hash lockfile, concurrency, artifact aman — assert lulus")


if __name__ == "__main__":
    main()
