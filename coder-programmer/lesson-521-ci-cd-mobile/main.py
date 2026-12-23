"""Validator workflow CI/CD mobile (stdlib-only).

Memeriksa ci.yml di folder ini:
1. Tahap analyze, test, build ada dan berurutan (test needs analyze,
   build needs test).
2. Secret hanya dirujuk lewat ${{ secrets.* }} — tidak ada nilai secret
   tertanam (password=..., token literal, private key, AWS key id).
"""
import re
import sys
from pathlib import Path

STAGES = ["analyze", "test", "build"]
SECRET_REF = re.compile(r"\$\{\{\s*secrets\.[A-Z0-9_]+\s*\}\}")
EMBEDDED = [
    re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*['\"]?[^\s'\"]{4,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
]


def validate(text: str) -> list[str]:
    errors = []
    # 1. Tahap ada dan berurutan kemunculannya sebagai job.
    positions = {}
    for stage in STAGES:
        m = re.search(rf"^  {stage}:\s*$", text, re.M)
        if not m:
            errors.append(f"job '{stage}' tidak ditemukan")
        else:
            positions[stage] = m.start()
    if len(positions) == len(STAGES):
        order = [positions[s] for s in STAGES]
        if order != sorted(order):
            errors.append("urutan job bukan analyze -> test -> build")
    # Rantai needs: test menunggu analyze, build menunggu test.
    if "needs: analyze" not in text:
        errors.append("test tidak menyatakan 'needs: analyze'")
    if "needs: test" not in text:
        errors.append("build tidak menyatakan 'needs: test'")

    # 2. Secret: setiap baris yang menyebut password/secret/token harus
    #    berupa rujukan ${{ secrets.* }}, bukan nilai literal.
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.split("#", 1)[0]
        for pat in EMBEDDED:
            m = pat.search(stripped)
            if m and not SECRET_REF.search(stripped):
                errors.append(f"baris {lineno}: kemungkinan secret tertanam: {line.strip()}")
    if not SECRET_REF.search(text):
        errors.append("tidak ada rujukan ${{ secrets.* }} sama sekali")
    return errors


def main() -> int:
    path = Path(__file__).with_name("ci.yml")
    errors = validate(path.read_text(encoding="utf-8"))
    assert not errors, f"ci.yml tidak valid: {errors}"

    # Uji negatif: workflow dengan secret tertanam HARUS ditolak.
    bad = path.read_text(encoding="utf-8").replace(
        "${{ secrets.ANDROID_KEYSTORE_PASSWORD }}", "hunter2literal"
    )
    bad_errors = validate(bad)
    assert any("secret tertanam" in e for e in bad_errors), bad_errors

    # Uji negatif: tahap hilang HARUS ditolak.
    missing = validate("jobs:\n  analyze:\n    runs-on: ubuntu-latest\n")
    assert missing, "workflow tanpa test/build seharusnya gagal"

    refs = SECRET_REF.findall(path.read_text(encoding="utf-8"))
    print("tahap: analyze -> test -> build (needs berantai) OK")
    print(f"rujukan secret (tanpa nilai): {len(refs)} -> {refs}")
    print("uji negatif secret tertanam: ditolak OK")
    print("uji negatif tahap hilang: ditolak OK")
    print("PASS lesson-521-ci-cd-mobile")
    return 0


if __name__ == "__main__":
    sys.exit(main())
