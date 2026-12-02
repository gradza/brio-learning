"""L25 — Simulasi Python dari logika r1_penghitung.dart.

Meniru perilaku StatefulWidget + setState secara sederhana:
- `setState` di sini = ubah state LALU "bangun ulang" tampilan (render).
- Yang diverifikasi: penghitung naik/turun/reset, tambah favorit (tanpa
  duplikat), hapus favorit, dan tampilan selalu sinkron dengan state.

CATATAN JUJUR: ini simulasi logika, BUKAN eksekusi kode Dart.
Kode Dart di r1_penghitung.dart tidak dikompilasi/dijalankan karena
Flutter/Dart tidak terpasang di VM ini.
"""

from dataclasses import dataclass, field


@dataclass
class PenghitungState:
    hitung: int = 0
    favorit: list = field(default_factory=list)
    build_count: int = 0  # berapa kali "build" dipanggil (tampilan dibangun ulang)

    def render(self):
        """Meniru build(): tampilkan UI dari state saat ini."""
        self.build_count += 1
        return f"[build #{self.build_count}] Hitung: {self.hitung} | Favorit: {self.favorit}"

    def set_state(self, fn):
        """Meniru setState(() {...}): ubah state, lalu build ulang."""
        fn()
        return self.render()

    # --- Aksi pengguna (sama seperti method di _PenghitungState) ---
    def tambah(self):
        return self.set_state(lambda: setattr(self, "hitung", self.hitung + 1))

    def kurang(self):
        def ubah():
            if self.hitung > 0:
                self.hitung -= 1
        return self.set_state(ubah)

    def reset(self):
        return self.set_state(lambda: setattr(self, "hitung", 0))

    def tambah_ke_favorit(self):
        def ubah():
            if self.hitung not in self.favorit:
                self.favorit.append(self.hitung)
        return self.set_state(ubah)

    def hapus_favorit(self, nilai):
        return self.set_state(lambda: self.favorit.remove(nilai) if nilai in self.favorit else None)


def main():
    s = PenghitungState()
    hasil = []

    # Skenario 1: tambah 3x -> hitung 3
    print(s.tambah())
    print(s.tambah())
    print(s.tambah())
    assert s.hitung == 3, s.hitung
    hasil.append("S1 tambah 3x -> hitung 3: OK")

    # Skenario 2: simpan 3 ke favorit, tambah 1x, simpan 4
    print(s.tambah_ke_favorit())
    assert s.favorit == [3], s.favorit
    print(s.tambah())
    print(s.tambah_ke_favorit())
    assert s.favorit == [3, 4], s.favorit
    hasil.append("S2 favorit [3, 4]: OK")

    # Skenario 3: duplikat ditolak — simpan 4 lagi, daftar tetap [3, 4]
    print(s.tambah_ke_favorit())
    assert s.favorit == [3, 4], s.favorit
    hasil.append("S3 duplikat 4 ditolak, favorit tetap [3, 4]: OK")

    # Skenario 4: kurang 2x -> hitung 2; kurang sampai 0 lalu tetap 0 (tidak negatif)
    print(s.kurang())
    print(s.kurang())
    assert s.hitung == 2, s.hitung
    print(s.kurang())
    print(s.kurang())
    print(s.kurang())  # sudah 0, tidak boleh jadi -1
    assert s.hitung == 0, s.hitung
    hasil.append("S4 kurang ke 0, tidak negatif: OK")

    # Skenario 5: reset dari 0 tetap 0; tambah 2x, reset -> 0, favorit tidak berubah
    print(s.tambah())
    print(s.tambah())
    print(s.reset())
    assert s.hitung == 0 and s.favorit == [3, 4], (s.hitung, s.favorit)
    hasil.append("S5 reset -> 0, favorit [3, 4] tetap: OK")

    # Skenario 6: hapus favorit 3 -> tinggal [4]; hapus yang tidak ada -> tidak error
    print(s.hapus_favorit(3))
    assert s.favorit == [4], s.favorit
    print(s.hapus_favorit(99))
    assert s.favorit == [4], s.favorit
    hasil.append("S6 hapus 3 -> [4]; hapus 99 (tak ada) aman: OK")

    # Skenario 7: setiap perubahan state memicu build ulang (sinkron UI <-> data)
    builds_sebelum = s.build_count
    print(s.tambah())
    assert s.build_count == builds_sebelum + 1
    hasil.append("S7 tiap setState memicu 1x build ulang: OK")

    print()
    print("=== RINGKASAN SIMULASI L25 ===")
    for h in hasil:
        print("PASS:", h)
    print(f"Total build (render ulang): {s.build_count}")
    print("SEMUA SIMULASI L25 LULUS.")


if __name__ == "__main__":
    main()
