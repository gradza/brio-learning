# L15 Putaran 3 — Kasir Diskon Bertingkat
# Kuis baru: i=1 -> +5, i=2 -> +10, i=3 -> +5, total = 20 (indeks 1).

def hitung_diskon(total):
    if total >= 500000:
        return 0.20
    elif total >= 200000:
        return 0.10
    elif total >= 100000:
        return 0.05
    return 0.0


def proses(nama, harga_list):
    total = 0
    for harga in harga_list:
        if harga <= 0:
            print(f"  Peringatan: harga {harga} dilewati (harus > 0).")
            continue
        total += harga
    persen = hitung_diskon(total)
    diskon = total * persen
    bayar = total - diskon
    return total, persen, diskon, bayar


def cetak_struk(nama, harga_list):
    total, persen, diskon, bayar = proses(nama, harga_list)
    print(f"--- Struk: {nama} ---")
    print(f"Total belanja: Rp{total:,}")
    print(f"Diskon: {int(persen*100)}% = Rp{diskon:,.0f}")
    print(f"Total bayar: Rp{bayar:,.0f}")
    return total, persen, diskon, bayar


def main():
    nama = input("Nama pelanggan: ")
    jumlah = int(input("Jumlah barang: "))
    harga_list = []
    for i in range(1, jumlah + 1):
        harga_list.append(int(input(f"Harga barang ke-{i}: ")))
    cetak_struk(nama, harga_list)


if __name__ == "__main__":
    main()


def _tes():
    # (1) 60.000 + 50.000 = 110.000, diskon 5% = 5.500, bayar 104.500
    assert cetak_struk("Sari", [60000, 50000]) == (110000, 0.05, 5500.0, 104500.0)
    # (2) 200.000+200.000+150.000 = 550.000, diskon 20% = 110.000, bayar 440.000
    assert cetak_struk("Budi", [200000, 200000, 150000]) == (550000, 0.20, 110000.0, 440000.0)
    # (3) 50.000, tanpa diskon
    assert cetak_struk("Citra", [50000]) == (50000, 0.0, 0.0, 50000.0)
    # (4) harga 0 dan -10 dilewati: [0, -10, 120000] -> total 120.000, diskon 5%
    assert cetak_struk("Dedi", [0, -10, 120000]) == (120000, 0.05, 6000.0, 114000.0)
    # Batas tier: 200.000 -> 10%, 99.999 -> 0%
    assert hitung_diskon(200000) == 0.10
    assert hitung_diskon(99999) == 0.0
    # Kuis: total = 20
    total = 0
    for i in range(1, 4):
        total += 10 if i % 2 == 0 else 5
    assert total == 20
    print("TES L15 R3: semua kasus lulus (110k/5%, 550k/20%, 50k/0%, lewati harga<=0, kuis=20).")
