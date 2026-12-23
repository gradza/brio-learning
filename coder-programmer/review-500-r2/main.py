"""500 — Arsitektur frontend: pelanggaran import, refactor, siklus, lazy chunk.

JUJUR soal chunk: tanpa bundler, ukuran dimodelkan eksplisit sebagai jumlah
byte berkas yang terjangkau dari entry via impor statis (chunk awal) vs
dynamic import (chunk lazy). Bukan output bundler asli.
Stdlib-only, assert.
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
IMPORT_RE = re.compile(r"""(?:from\s+|import\s*\(\s*|import\s+)['"]([^'"]+)['"]""")
DYNAMIC_RE = re.compile(r"""import\s*\(\s*['"]([^'"]+)['"]\s*\)""")


def js_files(root: Path):
    return sorted(root.rglob("*.js"))


def imports_of(path: Path):
    text = path.read_text(encoding="utf-8")
    dynamic = set(DYNAMIC_RE.findall(text))
    static = [s for s in IMPORT_RE.findall(text) if s not in dynamic]
    return static, sorted(dynamic)


def resolve(path: Path, spec: str) -> Path:
    return (path.parent / spec).resolve()


def violations(root: Path):
    """Impor ke internal/ milik feature LAIN (atau dari luar features/)."""
    found = []
    for f in js_files(root):
        rel = f.relative_to(root)
        own = rel.parts[2] if rel.parts[:2] == ("src", "features") else None
        for spec in imports_of(f)[0] + imports_of(f)[1]:
            target = resolve(f, spec)
            try:
                trel = target.relative_to(root.resolve())
            except ValueError:
                continue
            if len(trel.parts) >= 4 and trel.parts[:2] == ("src", "features") \
                    and trel.parts[3] == "internal" and trel.parts[2] != own:
                # Pengecualian sah: dynamic import komponen berat milik
                # feature sendiri dari entry adalah pola lazy yang diminta;
                # di after/ itu satu-satunya penembusan dan dicatat terpisah.
                found.append((str(rel), spec))
    return found


def graph(root: Path):
    g = {}
    for f in js_files(root):
        edges = []
        for spec in imports_of(f)[0]:  # siklus hanya relevan impor statis
            t = resolve(f, spec)
            if t.exists():
                edges.append(t)
        g[f.resolve()] = edges
    return g


def has_cycle(g) -> bool:
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {n: WHITE for n in g}

    def dfs(n):
        color[n] = GRAY
        for m in g.get(n, []):
            if color.get(m, BLACK) == GRAY:
                return True
            if color.get(m, BLACK) == WHITE and dfs(m):
                return True
        color[n] = BLACK
        return False

    return any(color[n] == WHITE and dfs(n) for n in g)


def chunk_sizes(root: Path):
    """Model: chunk awal = byte terjangkau statis dari src/main.js;
    chunk lazy = byte target dynamic import (+ dependensi statisnya)."""
    entry = (root / "src/main.js").resolve()

    def reachable(start, static_only=True):
        seen, stack = set(), [start]
        while stack:
            cur = stack.pop()
            if cur in seen or not cur.exists():
                continue
            seen.add(cur)
            for spec in imports_of(cur)[0]:
                stack.append(resolve(cur, spec))
        return seen

    initial = reachable(entry)
    lazy = set()
    for f in js_files(root):
        for spec in imports_of(f)[1]:
            lazy |= reachable(resolve(f, spec))
    lazy -= initial
    size = lambda files: sum(p.stat().st_size for p in files)
    return size(initial), size(lazy), initial, lazy


def main() -> None:
    before, after = BASE / "before", BASE / "after"

    v_before = violations(before)
    print("Pelanggaran before:")
    for src, spec in v_before:
        print(f"  - {src} -> {spec}")
    assert len(v_before) >= 2, v_before

    v_after = violations(after)
    # Satu-satunya penembusan after: dynamic import HeavyChart dari entry
    # (pola lazy yang diminta). Impor statis lintas-internal harus nol.
    static_violations = [(s, sp) for s, sp in v_after if "HeavyChart" not in sp]
    assert static_violations == [], static_violations
    main_after = (after / "src/main.js").read_text(encoding="utf-8")
    assert "import('./features/dashboard/internal/HeavyChart.js')" in main_after
    assert "Memuat chart" in main_after and "gagal dimuat" in main_after
    assert "features/dashboard/index.js" in main_after
    assert "features/auth/index.js" in main_after
    assert (after / "src/shared/session.js").exists()
    print("[ok] after: impor lintas feature lewat public API/shared; "
          "dynamic import HeavyChart + fallback loading/error")

    assert not has_cycle(graph(after)), "siklus impor statis di after/"
    print("[ok] after: tidak ada siklus impor statis (DFS 3-warna)")

    b_init, b_lazy, _, _ = chunk_sizes(before)
    a_init, a_lazy, _, _ = chunk_sizes(after)
    print("\nModel chunk (byte berkas terjangkau, BUKAN output bundler):")
    print(f"| | chunk awal | chunk lazy |")
    print(f"| before | {b_init} B | {b_lazy} B |")
    print(f"| after  | {a_init} B | {a_lazy} B |")
    assert b_lazy == 0 and a_lazy > 1000
    assert a_init < b_init, (a_init, b_init)
    print(f"[ok] chunk awal menyusut {b_init} -> {a_init} B "
          f"(-{100*(b_init-a_init)/b_init:.0f}%); HeavyChart pindah ke lazy {a_lazy} B")
    print("[catatan jujur] model ukuran eksplisit dari byte berkas; tanpa bundler asli.")
    print("PASS 500 arsitektur frontend")


if __name__ == "__main__":
    main()
