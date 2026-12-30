"""Review 516 r2: Arsitektur Frontend — pemeriksa batas modul.

Memeriksa struktur src/ nyata di folder ini:
1. tidak ada impor 'internal' fitur lain,
2. formatRupiah hanya satu definisi (di shared/lib),
3. public API tiap fitur <= 3 ekspor.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"


def main():
    berkas = sorted(SRC.rglob("*.ts"))
    assert berkas, "tidak ada berkas .ts di src/"
    print("berkas src/:")
    for b in berkas:
        print(f"  {b.relative_to(HERE)}")

    # 1. Tidak ada impor internal fitur/entitas lain
    pola_impor = re.compile(r"""from\s+['"]([^'"]+)['"]""")
    for b in berkas:
        for tujuan in pola_impor.findall(b.read_text(encoding="utf-8")):
            assert "internal" not in tujuan, f"{b.relative_to(HERE)} mengimpor internal: {tujuan}"
    print("cek 1 OK: tidak ada impor 'internal' fitur lain")

    # 2. formatRupiah satu definisi, di shared/lib
    definisi = [b for b in berkas if re.search(r"export\s+function\s+formatRupiah", b.read_text(encoding="utf-8"))]
    assert len(definisi) == 1, f"definisi formatRupiah harus 1, ketemu {[str(d) for d in definisi]}"
    assert definisi[0].relative_to(HERE).as_posix() == "src/shared/lib/formatRupiah.ts"
    print("cek 2 OK: formatRupiah tepat satu definisi di src/shared/lib/formatRupiah.ts")

    # 3. Public API tiap fitur <= 3 ekspor
    for fitur in sorted((SRC / "features").iterdir()):
        api = fitur / "index.ts"
        assert api.exists(), f"{fitur.name} tanpa public API index.ts"
        teks = api.read_text(encoding="utf-8")
        ekspor = re.findall(r"^export\s", teks, flags=re.MULTILINE)
        assert 1 <= len(ekspor) <= 3, f"{fitur.name}: {len(ekspor)} ekspor (maks 3)"
        print(f"cek 3 OK: features/{fitur.name} public API {len(ekspor)} ekspor (<=3)")

    # Bonus: shared tidak boleh berisi komponen spesifik fitur
    shared = [b.name for b in (SRC / "shared").rglob("*.ts")]
    assert not any("Checkout" in n or "Promo" in n for n in shared), shared
    print(f"cek bonus OK: shared/ hanya generik {shared}, tanpa CheckoutPromoBanner")

    print("PASS 516: batas modul bersih — tanpa impor internal, formatRupiah tunggal, public API <=3 ekspor/fitur")


if __name__ == "__main__":
    main()
