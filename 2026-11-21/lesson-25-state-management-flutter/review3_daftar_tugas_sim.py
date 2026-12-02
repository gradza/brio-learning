"""L25 Putaran 3 (reviewId 58) — Simulasi Python dari logika review3_daftar_tugas.dart.

Meniru perilaku StatefulWidget + setState:
- `set_state` = ubah state LALU "bangun ulang" tampilan (render).
- Ringkasan "X dari Y tugas selesai" adalah getter yang dihitung dari
  daftar setiap render — tidak ada variabel penghitung terpisah.
- Filter hanya mengubah tampilan (tugas_tampil); data di daftar utuh.
Yang diverifikasi: tambah tugas (kosong ditolak, field dikosongkan),
toggle selesai lewat ketuk/Checkbox, tiga filter (hanya satu aktif,
daftar berubah tanpa menghapus data), ringkasan selalu sinkron,
hapus per item, hapus yang selesai, dan UI selalu sinkron (tiap
setState memicu 1x build).

CATATAN JUJUR: ini simulasi logika, BUKAN eksekusi kode Dart.
Kode Dart di review3_daftar_tugas.dart tidak dikompilasi/dijalankan karena
Flutter/Dart tidak terpasang di VM ini.
"""

from dataclasses import dataclass, field


# --- Model data (cermin class Tugas di Dart) ---
@dataclass
class Tugas:
    judul: str
    selesai: bool = False


@dataclass
class DaftarTugasState:
    tugas: list = field(default_factory=list)  # state aplikasi
    filter: str = "Semua"  # state lokal: 'Semua' | 'Aktif' | 'Selesai'
    field_teks: str = ""  # isi TextField (controller.text)
    build_count: int = 0

    # --- Turunan dari state (dihitung otomatis, bukan disimpan terpisah) ---
    @property
    def jumlah_selesai(self):
        return sum(1 for t in self.tugas if t.selesai)

    @property
    def ringkasan(self):
        return f"{self.jumlah_selesai} dari {len(self.tugas)} tugas selesai"

    @property
    def tugas_tampil(self):
        if self.filter == "Aktif":
            return [t for t in self.tugas if not t.selesai]
        if self.filter == "Selesai":
            return [t for t in self.tugas if t.selesai]
        return list(self.tugas)

    @property
    def tombol_hapus_selesai_aktif(self):
        return self.jumlah_selesai > 0

    # --- setState + render ---
    def render(self):
        self.build_count += 1
        tampil = ", ".join(
            f"{'[x]' if t.selesai else '[ ]'} {t.judul}" for t in self.tugas_tampil
        ) or "(kosong)"
        return (
            f"[build #{self.build_count}] {self.ringkasan} | "
            f"filter={self.filter} | tampil: {tampil}"
        )

    def set_state(self, fn):
        fn()
        return self.render()

    # --- Aksi pengguna (sama seperti method di _HalamanTugasState) ---
    def ketik(self, teks):
        self.field_teks = teks

    def tambah_tugas(self):
        """Tugas kosong ditolak (tanpa setState — tidak ada yang berubah);
        kalau valid: tambah + kosongkan field, semua di dalam setState."""
        teks = self.field_teks.strip()
        if not teks:
            return "(tugas kosong ditolak, tidak ada perubahan)"
        def ubah():
            self.tugas.append(Tugas(teks))
            self.field_teks = ""  # field dikosongkan setelah ditambahkan
        return self.set_state(ubah)

    def toggle_selesai(self, judul):
        def ubah():
            for t in self.tugas:
                if t.judul == judul:
                    t.selesai = not t.selesai
                    return
        return self.set_state(ubah)

    def ganti_filter(self, f):
        assert f in ("Semua", "Aktif", "Selesai"), f"filter '{f}' tidak dikenal"
        return self.set_state(lambda: setattr(self, "filter", f))

    def hapus_tugas(self, judul):
        return self.set_state(
            lambda: self.tugas.__setitem__(
                slice(None), [t for t in self.tugas if t.judul != judul]
            )
        )

    def hapus_yang_selesai(self):
        return self.set_state(
            lambda: self.tugas.__setitem__(
                slice(None), [t for t in self.tugas if not t.selesai]
            )
        )


def main():
    s = DaftarTugasState()
    hasil = []

    # S1: awal — daftar kosong, ringkasan "0 dari 0 tugas selesai"
    print(s.render())
    assert s.tugas == [] and s.ringkasan == "0 dari 0 tugas selesai"
    assert s.tugas_tampil == [] and s.tombol_hapus_selesai_aktif is False
    hasil.append("S1 awal: daftar kosong, ringkasan '0 dari 0 tugas selesai': OK")

    # S2: tambah 5 tugas lewat TextField; field dikosongkan tiap kali
    for judul in ["Belajar Flutter", "Olahraga", "Baca buku", "Masak", "Tidur cukup"]:
        s.ketik(judul)
        print(s.tambah_tugas())
        assert s.field_teks == "", "field harus dikosongkan setelah tambah"
    assert len(s.tugas) == 5 and s.ringkasan == "0 dari 5 tugas selesai"
    hasil.append("S2 tambah 5 tugas, field dikosongkan tiap kali: OK")

    # S3: tugas kosong (dan hanya spasi) ditolak — daftar tetap 5, tanpa build baru
    builds = s.build_count
    s.ketik("")
    assert "ditolak" in s.tambah_tugas()
    s.ketik("   ")
    assert "ditolak" in s.tambah_tugas()
    assert len(s.tugas) == 5 and s.build_count == builds
    hasil.append("S3 tugas kosong / hanya spasi ditolak, daftar tetap 5: OK")

    # S4: tandai 2 tugas selesai (ketuk tugas) -> ringkasan berubah sinkron
    print(s.toggle_selesai("Belajar Flutter"))
    print(s.toggle_selesai("Olahraga"))
    assert s.jumlah_selesai == 2
    assert s.ringkasan == "2 dari 5 tugas selesai"
    assert s.tombol_hapus_selesai_aktif is True
    hasil.append("S4 tandai 2 selesai: ringkasan '2 dari 5 tugas selesai': OK")

    # S5: toggle lagi satu tugas -> kembali belum selesai, ringkasan ikut turun
    print(s.toggle_selesai("Olahraga"))
    assert s.jumlah_selesai == 1 and s.ringkasan == "1 dari 5 tugas selesai"
    hasil.append("S5 toggle ulang: ringkasan turun jadi '1 dari 5 tugas selesai': OK")

    # S6: filter Aktif -> hanya 4 tugas belum selesai; filter Selesai -> 1 tugas
    print(s.ganti_filter("Aktif"))
    assert [t.judul for t in s.tugas_tampil] == [
        "Olahraga", "Baca buku", "Masak", "Tidur cukup"]
    print(s.ganti_filter("Selesai"))
    assert [t.judul for t in s.tugas_tampil] == ["Belajar Flutter"]
    # Data aslinya utuh — filter tidak menghapus apa pun
    assert len(s.tugas) == 5 and s.ringkasan == "1 dari 5 tugas selesai"
    hasil.append("S6 filter Aktif (4) / Selesai (1) benar, data utuh: OK")

    # S7: hanya satu filter aktif — ganti filter tidak menyisakan dua aktif
    print(s.ganti_filter("Semua"))
    assert s.filter == "Semua" and len(s.tugas_tampil) == 5
    print(s.ganti_filter("Aktif"))
    assert s.filter == "Aktif" and len(s.tugas_tampil) == 4
    hasil.append("S7 hanya satu filter aktif dalam satu waktu: OK")

    # S8: hapus satu tugas per item (di filter Aktif) -> ringkasan tetap sinkron
    print(s.hapus_tugas("Masak"))
    assert len(s.tugas) == 4 and s.ringkasan == "1 dari 4 tugas selesai"
    assert "Masak" not in [t.judul for t in s.tugas_tampil]
    hasil.append("S8 hapus per item: daftar 4, ringkasan '1 dari 4 tugas selesai': OK")

    # S9: tandai satu lagi selesai, lalu "Hapus yang Selesai"
    print(s.toggle_selesai("Baca buku"))
    assert s.ringkasan == "2 dari 4 tugas selesai"
    print(s.ganti_filter("Semua"))
    print(s.hapus_yang_selesai())
    assert [t.judul for t in s.tugas] == ["Olahraga", "Tidur cukup"]
    assert s.ringkasan == "0 dari 2 tugas selesai"
    assert s.tombol_hapus_selesai_aktif is False
    hasil.append("S9 hapus yang selesai: sisa 2 tugas aktif, ringkasan '0 dari 2': OK")

    # S10: hapus tugas yang tidak ada -> tidak error, tidak ada perubahan data
    print(s.hapus_tugas("Tidak ada"))
    assert len(s.tugas) == 2 and s.ringkasan == "0 dari 2 tugas selesai"
    hasil.append("S10 hapus tugas tak ada: tidak error, daftar tetap: OK")

    # S11: tiap setState memicu 1x build ulang (UI selalu sinkron)
    builds_sebelum = s.build_count
    print(s.toggle_selesai("Olahraga"))
    assert s.build_count == builds_sebelum + 1
    assert s.ringkasan == "1 dari 2 tugas selesai"
    hasil.append("S11 tiap setState memicu 1x build ulang: OK")

    print()
    print("=== RINGKASAN SIMULASI L25 PUTARAN 3 ===")
    for h in hasil:
        print("PASS:", h)
    print(f"Total build (render ulang): {s.build_count}")
    print(f"Tugas akhir: {[t.judul for t in s.tugas]} — {s.ringkasan}")
    print("SEMUA SIMULASI L25 PUTARAN 3 LULUS.")


if __name__ == "__main__":
    main()
