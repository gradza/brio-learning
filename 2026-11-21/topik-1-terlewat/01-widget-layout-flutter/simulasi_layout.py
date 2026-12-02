#!/usr/bin/env python3
"""Simulasi logika layout & state dari main.dart (Flutter).

Alasan: Dart/Flutter tidak terpasang di VM ini, jadi kode Dart tidak bisa
dikompilasi. Simulasi ini menjalankan LOGIKA yang sama dan memverifikasinya:
- State: counter + daftar tugas, setState = ubah state lalu render ulang.
- Layout: Column vertikal (teks, tombol Row, daftar Expanded/ListView).
- Aturan constraints: ListView di dalam Column WAJIB dibungkus Expanded,
  kalau tidak -> error unbounded height (disimulasikan sebagai pengecualian).
"""

from dataclasses import dataclass, field


class UnboundedHeightError(Exception):
    pass


@dataclass
class LatihanLayoutPageState:
    count: int = 0
    tugas: list = field(default_factory=lambda: [
        "Belajar Column", "Belajar Row", "Belajar ListView"])

    def set_state(self, fn):
        """Meniru setState(): ubah state, lalu render ulang."""
        fn()
        return self.render()

    def tambah(self):
        def _fn():
            self.count += 1
            self.tugas.append(f"Tugas baru #{self.count}")
        return self.set_state(_fn)

    def reset(self):
        def _fn():
            self.count = 0
            self.tugas.clear()
        return self.set_state(_fn)

    def render(self):
        """Meniru build(): kembalikan representasi widget tree."""
        lines = ["Column("]
        lines.append("  Text('Halo, Brio!')")
        lines.append(f"  Text('Hitungan: {self.count}')")
        lines.append("  Row( ElevatedButton('Tambah'), OutlinedButton('Reset') )")
        lines.append("  Text('Daftar tugas:')")
        lines.append("  Expanded( ListView.builder(")
        for t in self.tugas:
            lines.append(f"    Container( Row( Icon, Text('{t}') ) )")
        lines.append("  ))")
        lines.append(")")
        return "\n".join(lines)


def cek_constraints(listview_dibungkus_expanded: bool):
    """Aturan Flutter: ListView di dalam Column tanpa batas tinggi = error."""
    if not listview_dibungkus_expanded:
        raise UnboundedHeightError(
            "RenderFlex error: Vertical viewport was given unbounded height "
            "(ListView di dalam Column tanpa Expanded/Flexible/tinggi tetap).")
    return "OK: ListView dibungkus Expanded -> punya batas tinggi."


def main():
    print("=== Simulasi LatihanLayoutPage (main.dart) ===")
    page = LatihanLayoutPageState()
    print("\n-- Render awal --")
    print(page.render())
    assert page.count == 0 and len(page.tugas) == 3, "state awal salah"

    print("\n-- Tekan 'Tambah' 2x (setState) --")
    page.tambah()
    out = page.tambah()
    print(out)
    assert page.count == 2, f"count harus 2, dapat {page.count}"
    assert len(page.tugas) == 5, f"tugas harus 5, dapat {len(page.tugas)}"
    assert page.tugas[-1] == "Tugas baru #2"

    print("\n-- Cek constraints layout --")
    print(cek_constraints(listview_dibungkus_expanded=True))
    try:
        cek_constraints(listview_dibungkus_expanded=False)
        raise AssertionError("seharusnya error unbounded height")
    except UnboundedHeightError as e:
        print(f"Tanpa Expanded -> error (sesuai teori): {e}")

    print("\n-- Tekan 'Reset' --")
    out = page.reset()
    print(out)
    assert page.count == 0 and page.tugas == [], "reset gagal"

    print("\n-- Stateless vs Stateful --")
    print("StatelessWidget: Text('Halo, Brio!') tidak berubah -> tidak perlu State.")
    print("StatefulWidget: counter & daftar berubah -> butuh State + setState().")
    print("\nSEMUA ASESI SIMULASI LULUS: state, setState/render ulang, constraints, reset.")


if __name__ == "__main__":
    main()
