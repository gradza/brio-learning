"""Review 521 r2: pipeline CI mobile dua jalur + simulasi gerbang needs.

Simulasi lokal jujur: tidak ada push GitHub/run eksternal; yang dibuktikan
adalah struktur workflow dan logika gerbangnya.
"""
WORKFLOW = """
name: Mobile CI
on:
  pull_request:
  push:
    tags: ['v*.*.*']
jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/cache@v4
        with:
          path: ~/.pub-cache
          key: pub-${{ hashFiles('pubspec.lock') }}
      - run: flutter analyze
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: flutter test
  build-debug:
    if: github.event_name == 'pull_request'
    needs: [analyze, test]
    runs-on: ubuntu-latest
    steps:
      - run: flutter build apk --debug
  build-release:
    if: startsWith(github.ref, 'refs/tags/v')
    needs: [analyze, test]
    runs-on: ubuntu-latest
    env:
      SIGNING_KEY: ${{ secrets.ANDROID_SIGNING_KEY }}
    steps:
      - run: flutter build apk --release
      - uses: actions/upload-artifact@v4
        with:
          name: aplikasi-${{ github.ref_name }}-${{ github.sha }}
          retention-days: 7
"""

def simulate(event, analyze_ok, test_ok, tag="v1.2.3", sha="abc1234"):
    jobs = {"analyze": analyze_ok, "test": test_ok}
    gate = analyze_ok and test_ok  # needs: [analyze, test]
    if event == "pull_request":
        jobs["build-debug"] = gate
        jobs["distribusi"] = False  # jalur PR tidak pernah distribusi
        artifact = None
    else:
        jobs["build-release"] = gate
        jobs["distribusi"] = gate
        artifact = f"aplikasi-{tag}-{sha}" if gate else None
    return jobs, artifact

def main():
    # Struktur: secret hanya di job rilis, cache memakai hash lockfile.
    assert WORKFLOW.count("secrets.") == 1
    assert WORKFLOW.index("secrets.") > WORKFLOW.index("build-release:")
    assert "hashFiles('pubspec.lock')" in WORKFLOW
    assert "retention-days: 7" in WORKFLOW and "needs: [analyze, test]" in WORKFLOW
    # Uji negatif: test gagal -> build/distribusi tidak jalan di kedua jalur.
    for event in ("pull_request", "tag"):
        jobs, art = simulate(event, analyze_ok=True, test_ok=False)
        assert not any(v for k, v in jobs.items() if k.startswith(("build", "distribusi")))
        assert art is None
        print(f"{event} test-gagal -> {jobs} artefak={art}")
    # Run hijau.
    jobs, art = simulate("pull_request", True, True)
    assert jobs["build-debug"] and not jobs["distribusi"]
    print(f"pull_request hijau -> {jobs}")
    jobs, art = simulate("tag", True, True)
    assert jobs["distribusi"] and art == "aplikasi-v1.2.3-abc1234"
    print(f"tag hijau -> {jobs} artefak={art} retensi=7 hari")
    print("PASS 521-r2: needs memblokir build/distribusi saat test gagal; secret hanya job rilis")

if __name__ == "__main__":
    main()
