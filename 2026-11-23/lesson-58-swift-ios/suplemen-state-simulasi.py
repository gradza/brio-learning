"""SUPLEMEN KOORDINATOR — L58 SwiftUI @State.
Simulasi semantik @State: perubahan state memicu gambar-ulang tampilan;
perubahan var biasa TIDAK memicu gambar-ulang.
Dijalankan: python3 suplemen-state-simulasi.py (stdlib saja).
"""
import io
from contextlib import redirect_stdout


class State:
    """Meniru @State: menyimpan nilai + daftar view yang memantaunya."""

    def __init__(self, value, on_change):
        self._value = value
        self._on_change = on_change

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, v):
        self._value = v
        self._on_change()  # <- gambar ulang otomatis, seperti @State


class ContentView:
    def __init__(self):
        self.render_count = 0
        self.last_render = ""
        self.nama = State("", self.render)
        self.hitung = State(0, self.render)
        self.nama_biasa = ""  # var biasa: tanpa pemantau
        self.render()

    def render(self):
        self.render_count += 1
        nama = self.nama.value if self.nama.value else "teman"
        self.last_render = f"Halo, {nama}! Hitungan: {self.hitung.value}"

    def tambah(self):
        self.hitung.value += 1

    def kurang(self):
        self.hitung.value -= 1


def main():
    out = io.StringIO()
    with redirect_stdout(out):
        v = ContentView()
        assert v.last_render == "Halo, teman! Hitungan: 0", v.last_render
        assert v.render_count == 1
        print("PASS render awal:", v.last_render)

        v.nama.value = "Ayu"
        assert v.render_count == 2, "ubah @State nama harus gambar ulang"
        assert v.last_render == "Halo, Ayu! Hitungan: 0", v.last_render
        print("PASS @State nama -> gambar ulang:", v.last_render)

        v.tambah()
        v.tambah()
        assert v.render_count == 4
        assert v.last_render == "Halo, Ayu! Hitungan: 2", v.last_render
        print("PASS @State hitung 2x Tambah -> gambar ulang:", v.last_render)

        v.kurang()
        assert v.last_render == "Halo, Ayu! Hitungan: 1"
        print("PASS @State Kurang -> gambar ulang:", v.last_render)

        # Kontrol: var biasa berubah tapi TIDAK memicu gambar ulang.
        sebelum = v.render_count
        v.nama_biasa = "Budi"
        assert v.render_count == sebelum, "var biasa tidak boleh gambar ulang"
        assert "Budi" not in v.last_render
        print("PASS var biasa berubah -> TIDAK gambar ulang (render_count tetap", sebelum, ")")

        print("SEMUA SUPLEMEN L58 PASS")
    print(out.getvalue(), end="")


if __name__ == "__main__":
    main()
