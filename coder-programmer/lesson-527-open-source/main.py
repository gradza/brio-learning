"""Reproduksi masalah open-source lokal + validasi rencana kontribusi.

Repo yang dikenal dari workspace lokal: ~/workspace/brio-belajar
(brio-learning). Membaca README lokal saja — tanpa jaringan/GitHub,
tanpa membuat PR. Membuktikan rujukan `coder-programmer/` dan `LICENSE`
di README tidak ada di disk, dan rencana kontribusi berisi 5 baris
rencana + checklist PR.
"""
import re
import sys
from pathlib import Path

REPO = Path.home() / "workspace" / "brio-belajar"
HERE = Path(__file__).parent


def main() -> int:
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert (REPO / "README.en.md").exists(), "README.en.md harus ada (bilingual)"
    has_contributing = (REPO / "CONTRIBUTING.md").exists()
    print(f"CONTRIBUTING.md lokal: {'ada' if has_contributing else 'tidak ada'}"
          " -> konvensi diambil dari README")

    # Reproduksi: rujukan di README vs kenyataan di disk.
    dead_refs = []
    for ref in ("coder-programmer", "LICENSE"):
        mentioned = ref in readme
        exists = (REPO / ref).exists()
        print(f"README menyebut '{ref}': {mentioned}; ada di disk: {exists}")
        if mentioned and not exists:
            dead_refs.append(ref)
    assert dead_refs == ["coder-programmer", "LICENSE"], dead_refs
    print(f"masalah ter-reproduksi: rujukan mati {dead_refs}")

    plan = (HERE / "rencana-kontribusi.md").read_text(encoding="utf-8")
    numbered = re.findall(r"^\d+\.\s", plan, re.M)
    assert len(numbered) == 5, f"rencana harus 5 baris, dapat {len(numbered)}"
    assert "Reproduksi" in plan and "Perubahan kecil" in plan
    checklist = re.findall(r"^- \[ \]", plan, re.M)
    assert len(checklist) >= 5, checklist
    print(f"rencana: {len(numbered)} baris (reproduksi+perubahan), "
          f"checklist PR: {len(checklist)} butir")
    print("tidak ada PR dibuat; tidak ada akses jaringan (sesuai tugas)")
    print("PASS lesson-527-open-source")
    return 0


if __name__ == "__main__":
    sys.exit(main())
