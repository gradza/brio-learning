"""473 r2: pipeline CI dua job paralel + cache + artifact + branch protection.
Jujur: tanpa GitHub di lingkungan ini; workflow YAML nyata ditulis dan
divalidasi, cache/merge-gate disimulasikan lokal dengan hash lockfile nyata."""
import hashlib, json, pathlib
HERE = pathlib.Path(__file__).parent
workflow = """name: CI Mobile
on: [pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: {distribution: temurin, java-version: "17"}
      - uses: subosito/flutter-action@v2
        with: {flutter-version: "3.24.0"}
      - uses: actions/cache@v4
        with:
          path: ~/.pub-cache
          key: pub-${{ hashFiles('pubspec.lock') }}
      - run: flutter analyze
      - run: flutter test
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: {distribution: temurin, java-version: "17"}
      - uses: subosito/flutter-action@v2
        with: {flutter-version: "3.24.0"}
      - uses: actions/cache@v4
        with:
          path: ~/.pub-cache
          key: pub-${{ hashFiles('pubspec.lock') }}
      - run: flutter build apk --debug
      - uses: actions/upload-artifact@v4
        with: {name: app-debug, path: build/app/outputs/flutter-apk/app-debug.apk, retention-days: 7}
"""
(HERE / "ci-mobile.yml").write_text(workflow)
# Validasi struktur: dua job sejajar (build TIDAK needs quality -> paralel)
assert "\n  quality:" in workflow and "\n  build:" in workflow
assert "needs:" not in workflow, "job harus paralel"
assert workflow.count("flutter-version: \"3.24.0\"") == 2  # toolchain dipin sama
assert workflow.count("hashFiles('pubspec.lock')") == 2     # kunci cache lockfile
assert "retention-days: 7" in workflow
# Branch protection: kedua job required status checks
protection = {"branch": "main", "required_status_checks": ["quality", "build"],
              "require_pull_request": True, "allow_force_push": False}
(HERE / "branch-protection.json").write_text(json.dumps(protection, indent=2))
def boleh_merge(hasil):  # tombol merge mati sebelum semua required hijau
    return all(hasil.get(c) == "success" for c in protection["required_status_checks"])
assert not boleh_merge({"quality": "failure", "build": "success"})
assert not boleh_merge({"quality": "success"})            # build belum selesai
assert boleh_merge({"quality": "success", "build": "success"})
# Simulasi cache: run1 miss -> simpan; run2 lockfile sama -> hit; lock berubah -> miss
cache = {}
def run_ci(lock_isi):
    kunci = "pub-" + hashlib.sha256(lock_isi.encode()).hexdigest()[:12]
    hit = kunci in cache
    cache[kunci] = "dependencies"
    return kunci, hit
k1, h1 = run_ci("paketA 1.0\npaketB 2.0\n")
k2, h2 = run_ci("paketA 1.0\npaketB 2.0\n")   # PR kecil, lockfile tak berubah
k3, h3 = run_ci("paketA 1.1\npaketB 2.0\n")   # dependensi berubah
assert (h1, h2, h3) == (False, True, False) and k1 == k2 != k3
# Artifact: berkas hasil build dibuat dan diverifikasi dapat dibuka (zip header)
artifact = HERE / "app-debug.apk"
artifact.write_bytes(b"PK\x03\x04" + b"isi-apk-simulasi")
assert artifact.read_bytes()[:2] == b"PK" and artifact.stat().st_size > 4
print(f"cache run1 miss ({k1}), run2 hit, lock berubah miss ({k3})")
print("merge diblokir saat quality gagal / build belum hijau; lolos saat keduanya success")
print("473 r2 OK")
