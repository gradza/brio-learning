# L10 Putaran 3 (server) — Kasir Toko Buku Pintar
# Kuis baru: total>=100000 and member and umur>=18 -> umur 17 gagal, jadi False (indeks 1).
# Operator and mengharuskan SEMUA syarat benar.

def hitung(nama, jumlah_buku, harga_satuan, is_member):
    subtotal = jumlah_buku * harga_satuan
    if subtotal >= 200000 and is_member:
        persen = 0.25
    elif subtotal >= 200000 or is_member:
        persen = 0.10
    else:
        persen = 0.0
    diskon = subtotal * persen
    setelah_diskon = subtotal - diskon
    ongkir = 0 if (setelah_diskon >= 150000 or is_member) else 15000
    total_bayar = setelah_diskon + ongkir
    if total_bayar >= 250000:
        kategori = "Premium"
    elif total_bayar >= 100000:
        kategori = "Reguler"
    else:
        kategori = "Hemat"
    return subtotal, persen, diskon, ongkir, total_bayar, kategori


def cetak(nama, jumlah_buku, harga_satuan, is_member):
    subtotal, persen, diskon, ongkir, total_bayar, kategori = hitung(nama, jumlah_buku, harga_satuan, is_member)
    print(f"--- Struk: {nama} ---")
    print(f"Subtotal: Rp{subtotal:,.0f}")
    print(f"Diskon: {int(persen*100)}% = Rp{diskon:,.0f}")
    print(f"Ongkir: Rp{ongkir:,}")
    print(f"Total bayar: Rp{total_bayar:,.0f}")
    print(f"Kategori: {kategori}")
    print(f"Tipe data: jumlah_buku={type(jumlah_buku).__name__}, "
          f"harga_satuan={type(harga_satuan).__name__}, is_member={type(is_member).__name__}")
    return subtotal, persen, diskon, ongkir, total_bayar, kategori


def main():
    nama = input("Nama pelanggan: ")
    jumlah_buku = int(input("Jumlah buku: "))
    harga_satuan = float(input("Harga satuan buku: "))
    is_member = input("Member? (ya/tidak): ").strip().lower() == "ya"
    cetak(nama, jumlah_buku, harga_satuan, is_member)


if __name__ == "__main__":
    main()


def _tes():
    # (1) 4 buku @75.000, member: subtotal 300.000, diskon 25% = 75.000,
    #     setelah diskon 225.000, ongkir 0, total 225.000, Reguler
    assert cetak("Alya", 4, 75000.0, True) == (300000.0, 0.25, 75000.0, 0, 225000.0, "Reguler")
    # (2) 1 buku @50.000, bukan member: subtotal 50.000, diskon 0%,
    #     ongkir 15.000, total 65.000, Hemat
    assert cetak("Budi", 1, 50000.0, False) == (50000.0, 0.0, 0.0, 15000, 65000.0, "Hemat")
    # Kuis: and mengharuskan semua syarat benar; umur 17 < 18 -> False
    total_belanja, member, umur = 150000, True, 17
    layak = total_belanja >= 100000 and member and umur >= 18
    assert layak is False
    print("TES L10 R3: (225.000/Reguler) dan (65.000/Hemat), kuis=False — semua lulus.")
