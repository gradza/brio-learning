"""497 — Audit deploy mesin bersih (stdlib-only, assert).

Menguji folder deploy-test/ yang hanya berisi artefak siap jalan:
1. isi folder persis artefak yang diharapkan (tanpa sampah dev),
2. jalan dari direktori berbeda (cwd=/tmp),
3. sembunyikan dependensi lokal (rename helper.py) -> harus error,
   lalu pulihkan dan buktikan jalan lagi,
4. README memuat versi runtime + dependensi + perintah,
5. kesimpulan tepat 3 kalimat.
"""
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
DEPLOY = BASE / "deploy-test"
EXPECTED = {"app.py", "helper.py", "config.json", "README.md"}


def run_app(cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(DEPLOY / "app.py")],
        cwd=cwd, capture_output=True, text=True, timeout=30,
    )


def main() -> None:
    # 1) Folder deploy hanya artefak siap jalan (abaikan __pycache__ hasil run).
    present = {p.name for p in DEPLOY.iterdir() if p.name != "__pycache__"}
    assert present == EXPECTED, f"isi deploy-test tak terduga: {present}"
    print(f"[ok] isi deploy-test persis artefak siap jalan: {sorted(present)}")

    # 2) Jalan dari direktori berbeda.
    ok = run_app(cwd=Path("/tmp"))
    assert ok.returncode == 0, ok.stderr
    assert ok.stdout.strip() == "Halo Brio, mode=offline", ok.stdout
    print(f"[ok] jalan dari cwd=/tmp -> {ok.stdout.strip()!r}")

    # 3) Sembunyikan dependensi lokal: rename helper.py -> harus error.
    helper = DEPLOY / "helper.py"
    hidden = DEPLOY / "helper.py.hidden"
    assert not hidden.exists()
    helper.rename(hidden)
    try:
        # __pycache__ bisa menyembunyikan ketiadaan sumber; bersihkan dulu.
        cache = DEPLOY / "__pycache__"
        if cache.exists():
            for p in cache.iterdir():
                p.unlink()
            cache.rmdir()
        bad = run_app(cwd=Path("/tmp"))
        assert bad.returncode != 0, "seharusnya gagal tanpa helper.py"
        assert "ModuleNotFoundError" in bad.stderr and "helper" in bad.stderr, bad.stderr
        print("[ok] helper.py disembunyikan -> ModuleNotFoundError (terbukti dependensi lokal)")
    finally:
        hidden.rename(helper)
    again = run_app(cwd=Path("/tmp"))
    assert again.returncode == 0 and "Halo Brio" in again.stdout
    print("[ok] helper.py dipulihkan -> jalan lagi")

    # 4) README: versi runtime + dependensi + perintah.
    readme = (DEPLOY / "README.md").read_text(encoding="utf-8")
    for needle in ("Python 3.12", "helper.py", "config.json", "python3", "app.py"):
        assert needle in readme, f"README kehilangan {needle!r}"
    print("[ok] README memuat versi runtime, dependensi, dan perintah jalan")

    # 5) Kesimpulan tepat 3 kalimat (paragraf isi, di luar judul).
    body = (BASE / "KESIMPULAN.md").read_text(encoding="utf-8")
    paragraph = " ".join(
        line for line in body.splitlines() if line and not line.startswith("#")
    )
    sentences = [s for s in paragraph.split(". ") if s.strip()]
    assert len(sentences) == 3, f"kesimpulan {len(sentences)} kalimat, harus 3"
    print("[ok] KESIMPULAN.md tepat 3 kalimat")

    print("PASS 497 audit deploy mesin bersih")


if __name__ == "__main__":
    main()
