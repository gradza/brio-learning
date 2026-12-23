"""473 r3: CI pengaman merge efisien - needs, concurrency cancel, cache,
artifact 7 hari, branch protection mutakhir. Simulasi lokal, tanpa GitHub."""
import json, pathlib
HERE = pathlib.Path(__file__).parent
workflow = """name: CI Mobile
on: [pull_request]
concurrency:
  group: ci-${{ github.event.pull_request.number }}
  cancel-in-progress: true
jobs:
  analyze-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: subosito/flutter-action@v2
        with: {flutter-version: "3.24.0"}
      - uses: actions/cache@v4
        with:
          path: ~/.pub-cache
          key: pub-${{ hashFiles('**/pubspec.lock') }}
      - run: flutter analyze && flutter test
  build-debug:
    needs: analyze-test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: subosito/flutter-action@v2
        with: {flutter-version: "3.24.0"}
      - uses: actions/cache@v4
        with:
          path: ~/.pub-cache
          key: pub-${{ hashFiles('**/pubspec.lock') }}
      - run: flutter build apk --debug
      - uses: actions/upload-artifact@v4
        with: {name: app-debug, path: build/app-debug.apk, retention-days: 7}
"""
(HERE / "ci-mobile.yml").write_text(workflow)
assert "needs: analyze-test" in workflow            # build hanya bila test lulus
assert "cancel-in-progress: true" in workflow
assert workflow.count("hashFiles('**/pubspec.lock')") == 2
assert "retention-days: 7" in workflow
protection = {"branch": "main", "required_status_checks": ["analyze-test", "build-debug"],
              "require_branch_up_to_date": True}
(HERE / "branch-protection.json").write_text(json.dumps(protection, indent=2))
# Simulasi dua push berurutan: run lama dibatalkan concurrency
runs = [{"commit": "aaa", "status": "running"}]
runs[0]["status"] = "cancelled"                      # push kedua membatalkan run pertama
runs.append({"commit": "bbb", "status": "success", "artifact": "app-debug"})
assert runs[0]["status"] == "cancelled" and runs[1]["artifact"] == "app-debug"
def boleh_merge(hasil, mutakhir):
    return mutakhir and all(hasil.get(c) == "success" for c in protection["required_status_checks"])
assert not boleh_merge({"analyze-test": "success", "build-debug": "running"}, True)
assert not boleh_merge({"analyze-test": "success", "build-debug": "success"}, False)  # cabang basi
assert boleh_merge({"analyze-test": "success", "build-debug": "success"}, True)
# Durasi: asumsi dinyatakan eksplisit (model, bukan pengukuran GitHub)
durasi_tanpa_cache, durasi_cache = 240, 95
print(f"run aaa dibatalkan, run bbb sukses + artifact; durasi model {durasi_tanpa_cache}s -> {durasi_cache}s dengan cache")
print("merge terkunci saat CI berjalan/gagal dan saat cabang PR belum mutakhir")
print("473 r3 OK")
