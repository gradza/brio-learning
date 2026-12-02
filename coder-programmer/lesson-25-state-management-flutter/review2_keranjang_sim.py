"""L25 Putaran 2 (reviewId 48) — Simulasi Python dari logika review2_keranjang.dart.

Meniru perilaku StatefulWidget + setState:
- `set_state` = ubah state LALU "bangun ulang" tampilan (render).
- Yang diverifikasi: tambah produk (tanpa duplikat, qty naik), subtotal/total
  selalu benar, tombol +/- dan hapus, qty 0 -> item terhapus, filter kategori,
  kosongkan keranjang, pesan + tombol nonaktif saat keranjang kosong, dan
  UI selalu sinkron (tiap setState memicu 1x build).

CATATAN JUJUR: ini simulasi logika, BUKAN eksekusi kode Dart.
Kode Dart di review2_keranjang.dart tidak dikompilasi/dijalankan karena
Flutter/Dart tidak terpasang di VM ini.
"""

from dataclasses import dataclass, field


# --- Model data (cermin class Produk / ItemKeranjang di Dart) ---
@dataclass(frozen=True)
class Produk:
    nama: str
    kategori: str  # "Makanan" / "Minuman"
    harga: int


SEMUA_PRODUK = [
    Produk("Kopi", "Minuman", 15000),
    Produk("Teh", "Minuman", 10000),
    Produk("Roti", "Makanan", 12000),
    Produk("Nasi Goreng", "Makanan", 20000),
]
PRODUK = {p.nama: p for p in SEMUA_PRODUK}


@dataclass
class ItemKeranjang:
    produk: Produk
    qty: int = 1

    @property
    def subtotal(self):
        return self.produk.harga * self.qty


@dataclass
class KeranjangState:
    filter: str = "Semua"  # state lokal
    keranjang: list = field(default_factory=list)  # state aplikasi
    build_count: int = 0

    # --- Turunan dari state (dihitung otomatis) ---
    @property
    def produk_tampil(self):
        if self.filter == "Semua":
            return list(SEMUA_PRODUK)
        return [p for p in SEMUA_PRODUK if p.kategori == self.filter]

    @property
    def total_item(self):
        return sum(i.qty for i in self.keranjang)

    @property
    def total_harga(self):
        return sum(i.subtotal for i in self.keranjang)

    @property
    def tombol_kosongkan_aktif(self):
        return len(self.keranjang) > 0

    @property
    def pesan_kosong(self):
        return "Keranjang masih kosong" if not self.keranjang else ""

    # --- setState + render ---
    def render(self):
        self.build_count += 1
        isi = ", ".join(
            f"{i.produk.nama} x{i.qty} = Rp{i.subtotal}" for i in self.keranjang
        ) or "(kosong)"
        return (
            f"[build #{self.build_count}] filter={self.filter} | "
            f"produk tampil={[p.nama for p in self.produk_tampil]} | "
            f"keranjang: {isi} | total {self.total_item} item Rp{self.total_harga}"
        )

    def set_state(self, fn):
        fn()
        return self.render()

    # --- Aksi pengguna (sama seperti method di _HalamanKeranjangState) ---
    def ganti_filter(self, f):
        return self.set_state(lambda: setattr(self, "filter", f))

    def tambah_ke_keranjang(self, produk):
        def ubah():
            for item in self.keranjang:
                if item.produk.nama == produk.nama:
                    item.qty += 1
                    return
            self.keranjang.append(ItemKeranjang(produk, 1))

        return self.set_state(ubah)

    def ubah_qty(self, nama, delta):
        def ubah():
            for item in self.keranjang:
                if item.produk.nama == nama:
                    item.qty += delta
                    if item.qty <= 0:
                        self.keranjang.remove(item)
                    return

        return self.set_state(ubah)

    def hapus_item(self, nama):
        return self.set_state(
            lambda: self.keranjang.__setitem__(
                slice(None),
                [i for i in self.keranjang if i.produk.nama != nama],
            )
        )

    def kosongkan_keranjang(self):
        return self.set_state(lambda: self.keranjang.clear())


def main():
    s = KeranjangState()
    hasil = []

    # S1: awal — keranjang kosong, pesan tampil, tombol kosongkan nonaktif
    print(s.render())
    assert s.keranjang == [] and s.total_item == 0 and s.total_harga == 0
    assert s.pesan_kosong == "Keranjang masih kosong"
    assert s.tombol_kosongkan_aktif is False
    assert len(s.produk_tampil) == 4
    hasil.append("S1 awal: keranjang kosong, pesan tampil, tombol nonaktif: OK")

    # S2: tambah Kopi 2x + Teh 1x -> tanpa duplikat, qty Kopi = 2
    print(s.tambah_ke_keranjang(PRODUK["Kopi"]))
    print(s.tambah_ke_keranjang(PRODUK["Kopi"]))
    print(s.tambah_ke_keranjang(PRODUK["Teh"]))
    assert len(s.keranjang) == 2, s.keranjang
    kopi = next(i for i in s.keranjang if i.produk.nama == "Kopi")
    assert kopi.qty == 2 and kopi.subtotal == 30000, kopi
    assert s.total_item == 3 and s.total_harga == 40000, (s.total_item, s.total_harga)
    hasil.append("S2 Kopi x2 + Teh x1: tanpa duplikat, total 3 item Rp40.000: OK")

    # S3: tombol '+' pada Kopi -> qty 3, subtotal 45.000, total 50.000
    print(s.ubah_qty("Kopi", +1))
    assert kopi.qty == 3 and kopi.subtotal == 45000
    assert s.total_harga == 55000, s.total_harga
    hasil.append("S3 '+' Kopi: qty 3, subtotal Rp45.000, total Rp55.000: OK")

    # S4: tombol '-' pada Teh (qty 1 -> 0) -> Teh otomatis terhapus
    print(s.ubah_qty("Teh", -1))
    assert [i.produk.nama for i in s.keranjang] == ["Kopi"], s.keranjang
    assert s.total_item == 3 and s.total_harga == 45000
    hasil.append("S4 '-' Teh sampai 0: Teh terhapus otomatis, total Rp45.000: OK")

    # S5: tambah Roti, lalu hapus dengan ikon hapus
    print(s.tambah_ke_keranjang(PRODUK["Roti"]))
    assert s.total_harga == 57000, s.total_harga
    print(s.hapus_item("Roti"))
    assert [i.produk.nama for i in s.keranjang] == ["Kopi"]
    assert s.total_harga == 45000
    hasil.append("S5 tambah Roti lalu hapus: kembali Rp45.000: OK")

    # S6: filter kategori — Minuman hanya Kopi & Teh; Makanan hanya Roti & Nasi Goreng
    print(s.ganti_filter("Minuman"))
    assert [p.nama for p in s.produk_tampil] == ["Kopi", "Teh"]
    print(s.ganti_filter("Makanan"))
    assert [p.nama for p in s.produk_tampil] == ["Roti", "Nasi Goreng"]
    print(s.ganti_filter("Semua"))
    assert len(s.produk_tampil) == 4
    # filter tidak mengubah isi keranjang
    assert s.total_harga == 45000 and len(s.keranjang) == 1
    hasil.append("S6 filter Minuman/Makanan/Semua benar, keranjang tidak berubah: OK")

    # S7: kosongkan keranjang -> pesan tampil lagi, tombol nonaktif, total 0
    print(s.kosongkan_keranjang())
    assert s.keranjang == [] and s.total_item == 0 and s.total_harga == 0
    assert s.pesan_kosong == "Keranjang masih kosong"
    assert s.tombol_kosongkan_aktif is False
    hasil.append("S7 kosongkan: keranjang kosong, pesan tampil, tombol nonaktif: OK")

    # S8: tiap setState memicu 1x build ulang (UI selalu sinkron)
    builds_sebelum = s.build_count
    print(s.tambah_ke_keranjang(PRODUK["Nasi Goreng"]))
    assert s.build_count == builds_sebelum + 1
    assert s.total_harga == 20000
    hasil.append("S8 tiap setState memicu 1x build ulang: OK")

    print()
    print("=== RINGKASAN SIMULASI L25 PUTARAN 2 ===")
    for h in hasil:
        print("PASS:", h)
    print(f"Total build (render ulang): {s.build_count}")
    print("SEMUA SIMULASI L25 PUTARAN 2 LULUS.")


if __name__ == "__main__":
    main()
