"""500 ronde 3 — Validator arsitektur + model bundel (stdlib, assert).

JUJUR soal bundel: tanpa bundler. Ukuran dimodelkan eksplisit sebagai
jumlah byte berkas yang terjangkau dari entry via impor statis (bundel
awal) vs dynamic import (chunk lazy terpisah). Bukan output bundler asli;
tree-shaking/minify tidak dimodelkan.
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
STATIS = re.compile(r"""(?:from\s+|import\s+)['"]([^'"]+)['"]""")
DINAMIS = re.compile(r"""import\s*\(\s*['"]([^'"]+)['"]\s*\)""")


def graf(root: Path):
    """file -> (impor statis teresolusi, impor dinamis teresolusi, spec mentah)."""
    hasil = {}
    for f in sorted(root.rglob("*.js")):
        teks = f.read_text(encoding="utf-8")
        dinamis = DINAMIS.findall(teks)
        statis = [s for s in STATIS.findall(teks) if s not in dinamis]
        def resolusi(spec):
            return (f.parent / spec).resolve()
        hasil[f.resolve()] = ([resolusi(s) for s in statis],
                              [resolusi(s) for s in dinamis], statis + dinamis)
    return hasil


def fitur_dari(path: Path, root: Path):
    rel = path.relative_to(root.resolve()).parts
    return rel[1] if len(rel) > 2 and rel[0] == "features" else None


def deep_imports(root: Path, g) -> list:
    """Impor ke dalam fitur lain yang bukan index.js = deep import."""
    pelanggaran = []
    for f, (statis, dinamis, specs) in g.items():
        asal = fitur_dari(f, root)
        for tujuan, spec in zip(statis + dinamis, specs):
            tujuan_fitur = fitur_dari(tujuan, root)
            if tujuan_fitur and tujuan_fitur != asal and tujuan.name != "index.js":
                pelanggaran.append(f"{f.name} -> {spec}")
    return pelanggaran


def ada_siklus(g) -> list:
    """DFS; kembalikan satu siklus (daftar file) atau []."""
    warna, tumpukan = {}, []
    def dfs(u):
        warna[u] = 1; tumpukan.append(u)
        for v in g.get(u, ([], [], []))[0]:
            if v not in g:
                continue
            if warna.get(v) == 1:
                return tumpukan[tumpukan.index(v):] + [v]
            if warna.get(v, 0) == 0:
                s = dfs(v)
                if s:
                    return s
        tumpukan.pop(); warna[u] = 2
        return []
    for u in g:
        if warna.get(u, 0) == 0:
            s = dfs(u)
            if s:
                return s
    return []


def terjangkau(g, mulai: Path, ikut_dinamis: bool) -> set:
    lihat, antre = set(), [mulai.resolve()]
    while antre:
        u = antre.pop()
        if u in lihat or u not in g:
            continue
        lihat.add(u)
        statis, dinamis, _ = g[u]
        antre += statis + (dinamis if ikut_dinamis else [])
    return lihat


def main() -> None:
    before, after = BASE / "before/src", BASE / "after/src"
    gb, ga = graf(before), graf(after)
    deep_b, deep_a = deep_imports(before, gb), deep_imports(after, ga)
    siklus_b, siklus_a = ada_siklus(gb), ada_siklus(ga)
    assert len(deep_b) >= 3, deep_b
    assert siklus_b, "before harus punya siklus checkout<->promosi"
    assert deep_a == [], f"after masih deep import: {deep_a}"
    assert siklus_a == [], f"after masih siklus: {siklus_a}"
    # Shared util dipakai kedua fitur; data server bukan store global.
    teks_after = "\n".join(f.read_text(encoding="utf-8") for f in after.rglob("*.js"))
    assert teks_after.count("shared/validasiKupon.js") >= 2
    assert teks_after.count("shared/formatRupiah.js") >= 2
    assert "storeGlobal" not in teks_after and "createStore" not in teks_after
    hook = (after / "features/promosi/hooks/usePromosi.js").read_text(encoding="utf-8")
    assert "queryKey" in hook and "promosiApi" in hook
    for fitur in ["checkout", "promosi", "laporan"]:
        assert (after / f"features/{fitur}/index.js").exists(), fitur
    # Model bundel: statis dari entry vs chunk lazy dynamic import.
    entry = after / "app/main.js"
    awal = terjangkau(ga, entry, ikut_dinamis=False)
    semua = terjangkau(ga, entry, ikut_dinamis=True)
    lazy = semua - awal
    byte_awal = sum(f.stat().st_size for f in awal)
    byte_lazy = sum(f.stat().st_size for f in lazy)
    assert lazy and all("laporan" in str(f) for f in lazy), lazy
    assert byte_lazy > byte_awal, (byte_awal, byte_lazy)
    keputusan = (BASE / "KEPUTUSAN.md").read_text(encoding="utf-8").strip().splitlines()
    assert 3 <= len(keputusan) <= 5, keputusan
    baris = ["# 500 — Bukti validator + model bundel", "",
             f"Before: deep import {len(deep_b)}x {deep_b}",
             "Before: siklus " + " -> ".join(f.name for f in siklus_b),
             f"After: deep import {len(deep_a)}x, siklus: tidak ada",
             f"Bundel awal (model byte statis dari app/main.js): {byte_awal} byte, "
             f"{len(awal)} berkas",
             f"Chunk lazy laporan (dynamic import): {byte_lazy} byte, {len(lazy)} berkas "
             f"{sorted(f.name for f in lazy)}",
             "", "Jujur: model byte eksplisit tanpa bundler — jumlah byte berkas "
             "terjangkau impor statis vs dinamis; bukan output bundler asli, "
             "tree-shaking/minify tidak dimodelkan."]
    (BASE / "HASIL.md").write_text("\n".join(baris) + "\n", encoding="utf-8")
    for b in baris[2:7]:
        print(b)
    print("500 PASS")


if __name__ == "__main__":
    main()
