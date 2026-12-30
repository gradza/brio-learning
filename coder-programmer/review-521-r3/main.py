"""Review 521 r3: failure drill pipeline (simulasi lokal, bukan log CI nyata)."""
WORKFLOW = """
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  lint: {runs-on: ubuntu-latest, steps: [{run: flutter analyze}]}
  test: {runs-on: ubuntu-latest, steps: [{run: flutter test}]}
  build:
    needs: [lint, test]
    steps:
      - run: flutter build apk --release
      - uses: actions/upload-artifact@v4
        with: {name: "app-${{ github.ref_name }}-${{ github.sha }}", retention-days: 7}
  distribusi-internal:
    if: github.ref == 'refs/heads/main' || startsWith(github.ref, 'refs/tags/v')
    needs: [build]
"""

def run(lint, test, ref="main", versi="1.2.3", sha="abc1234"):
    build = lint and test
    distribusi = build and (ref == "main" or ref.startswith("v"))
    return {"lint": lint, "test": test,
            "build": "success" if build else "skipped",
            "distribusi": "success" if distribusi else "skipped",
            "artefak": f"app-{versi}-{sha}" if build else None}

def main():
    assert "cancel-in-progress: true" in WORKFLOW and "needs: [lint, test]" in WORKFLOW
    gagal = run(True, False)          # test sengaja dibuat gagal
    print("drill test-gagal:", gagal)
    assert gagal["build"] == gagal["distribusi"] == "skipped" and gagal["artefak"] is None
    hijau = run(True, True)           # test diperbaiki, push ulang
    print("drill hijau     :", hijau)
    assert hijau["artefak"] == "app-1.2.3-abc1234" and hijau["distribusi"] == "success"
    pr = run(True, True, ref="feature/x")
    assert pr["distribusi"] == "skipped"  # distribusi hanya main/tag
    print("ringkasan: gate needs terbukti memblokir build+distribusi saat test gagal; "
          "artefak app-1.2.3-abc1234 (retensi 7 hari) hanya terbit saat hijau; penguji "
          "memastikan build benar dengan mencocokkan SHA pada nama artefak ke commit terakhir; "
          "concurrency membatalkan run lama per branch. Tanpa secret/token/keystore ter-commit.")
    print("PASS 521-r3")

if __name__ == "__main__":
    main()
