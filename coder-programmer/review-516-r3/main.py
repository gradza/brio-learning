"""Review 516 r3 (reviewId 398): putus circular auth/keranjang/checkout.

Periksa struktur src/ secara nyata:
- fitur hanya mengimpor kontrak publik entities.* (bukan internal fitur lain,
  bahkan bukan fitur lain sama sekali);
- graf dependensi (app/fitur/entity) tidak punya siklus;
- alur belanja lewat app berjalan (orkestrasi di app).
Stdlib only, assert.
"""
import ast
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
sys.path.insert(0, str(SRC))

FITUR = {"auth", "keranjang", "checkout"}
ENTITY = {"session", "cart"}


def modul_dari_path(path: Path) -> str:
    rel = path.relative_to(SRC)
    if rel.name == "__init__.py":
        return ".".join(rel.parent.parts)
    return ".".join(rel.with_suffix("").parts)


def impor_dari(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    hasil = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            hasil += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            hasil.append(node.module)
            hasil += [f"{node.module}.{a.name}" for a in node.names]
    return hasil


def bangun_graf() -> dict[str, set[str]]:
    graf: dict[str, set[str]] = {}
    for path in sorted(SRC.rglob("*.py")):
        modul = modul_dari_path(path)
        tujuan = set()
        for imp in impor_dari(path):
            bagian = imp.split(".")
            if bagian[0] in ("entities", "features") and len(bagian) >= 2:
                tujuan.add(".".join(bagian[:2]))
            elif bagian[0] == "app":
                tujuan.add("app")
        graf[modul] = {t for t in tujuan if t != modul}
    return graf


def ada_siklus(graf: dict[str, set[str]]) -> list[str] | None:
    status: dict[str, int] = {}  # 0=belum, 1=di stack, 2=selesai
    stack: list[str] = []

    def dfs(node: str) -> list[str] | None:
        status[node] = 1
        stack.append(node)
        for nxt in graf.get(node, ()):
            if status.get(nxt, 0) == 1:
                return stack[stack.index(nxt):] + [nxt]
            if status.get(nxt, 0) == 0:
                siklus = dfs(nxt)
                if siklus:
                    return siklus
        stack.pop()
        status[node] = 2
        return None

    for node in graf:
        if status.get(node, 0) == 0:
            siklus = dfs(node)
            if siklus:
                return siklus
    return None


def main():
    for wajib in ("entities/session/__init__.py", "entities/cart/__init__.py",
                  "features/auth/__init__.py", "features/keranjang/__init__.py",
                  "features/checkout/__init__.py", "app.py"):
        assert (SRC / wajib).is_file(), f"hilang: src/{wajib}"
    print("struktur OK: entities/session, entities/cart, features/auth|keranjang|checkout, app")

    graf = bangun_graf()
    for modul in sorted(graf):
        print(f"  {modul} -> {sorted(graf[modul]) or '[]'}")

    # Fitur tidak boleh mengimpor fitur lain (internal maupun publiknya).
    for fitur in FITUR:
        tujuan = graf[f"features.{fitur}"]
        melanggar = {t for t in tujuan if t.startswith("features.")}
        assert not melanggar, f"features.{fitur} mengimpor fitur lain: {melanggar}"
        asing = {t for t in tujuan
                 if not (t.startswith("entities.") and t.split('.')[1] in ENTITY)}
        assert not asing, f"features.{fitur} mengimpor di luar kontrak entity: {asing}"
    print("impor fitur OK: hanya kontrak publik entities.*, nol impor antar-fitur")

    # Entity tidak mengimpor fitur/app (arah dependensi satu arah ke bawah).
    for entity in ENTITY:
        assert not graf[f"entities.{entity}"], graf[f"entities.{entity}"]
    print("entity OK: tidak bergantung ke fitur/app")

    siklus = ada_siklus(graf)
    assert siklus is None, f"siklus dependensi: {siklus}"
    print("graf OK: tidak ada siklus (circular dependency putus)")

    from app import alur_belanja
    hasil = alur_belanja()
    assert hasil["ringkasan"] == "2 item, subtotal 35000", hasil
    assert hasil["checkout"] == {"boleh": True, "total": 31500}, hasil
    print(f"alur app OK: {hasil}")

    print("PASS 516: circular putus via entity bersama + orkestrasi app, graf asiklik")


if __name__ == "__main__":
    main()
