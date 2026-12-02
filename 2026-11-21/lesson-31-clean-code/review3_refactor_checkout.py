# L31 — Putaran 3 (reviewId 54): Refactor fungsi legacy checkout
# Kode asli BUKAN kode saya — fungsi checkout toko online dengan nama
# satu huruf dan angka ajaib. Tugas: analisis, refactor jadi clean code,
# lalu buktikan perilakunya tidak berubah dengan 3 kasus uji.

# ---------------------------------------------------------------------------
# 1) ANALISIS — arti sebenarnya dari setiap nama dan angka di fungsi asli
# ---------------------------------------------------------------------------
#   a = subtotal belanja (harga total barang sebelum diskon/ongkir/pajak)
#   b = jumlah item dalam pesanan
#   c = kota tujuan pengiriman ('JKT' = Jakarta, selain itu luar Jakarta)
#   d = diskon yang diberikan (10% dari subtotal, hanya jika subtotal besar)
#   e = subtotal setelah diskon (harga yang benar-benar dibayar untuk barang)
#   f = ongkos kirim
#   100000 = BATAS_DISKON — subtotal harus LEBIH dari ini untuk dapat diskon
#   0.1    = TARIF_DISKON — diskon 10% dari subtotal
#   0.11   = TARIF_PAJAK — pajak 11% dari subtotal setelah diskon
#   10000  = ONGKIR_JAKARTA — ongkir ke Jakarta
#   15000  = ONGKIR_LUAR_JAKARTA — ongkir standar ke luar Jakarta
#   25000  = ONGKIR_BARANG_BANYAK — ongkir luar Jakarta bila item > 3
#   200000 = BATAS_GRATIS_ONGKIR — subtotal setelah diskon di atas ini
#            membuat ongkir menjadi Rp0 (gratis ongkir mengalahkan tarif lain)
#
# Logika lengkap fungsi asli, dibaca pelan-pelan:
#   - Diskon 10% hanya bila subtotal > Rp100.000.
#   - Ongkir: Jakarta Rp10.000; luar Jakarta Rp25.000 bila item > 3,
#     kalau tidak Rp15.000; TAPI bila subtotal setelah diskon > Rp200.000,
#     ongkir diganti Rp0 (gratis).
#   - Pajak 11% dihitung dari subtotal SETELAH diskon, bukan sebelum.
#   - Total = subtotal setelah diskon + ongkir + pajak.
# ---------------------------------------------------------------------------

# Konstanta bernama — semua angka ajaib tinggal di sini, di bagian atas,
# bukan tersebar di dalam fungsi.
BATAS_DISKON = 100000
TARIF_DISKON = 0.1
TARIF_PAJAK = 0.11
ONGKIR_JAKARTA = 10000
ONGKIR_LUAR_JAKARTA = 15000
ONGKIR_BARANG_BANYAK = 25000
BATAS_BARANG_BANYAK = 3
BATAS_GRATIS_ONGKIR = 200000
KOTA_JAKARTA = "JKT"


# Fungsi asli, disalin apa adanya — HANYA untuk pembanding tes kesetaraan.
# Nama satu huruf dan angka ajaibnya sengaja dibiarkan di sini.
def p(a, b, c):
    if a > 100000:
        d = a * 0.1
    else:
        d = 0
    e = a - d
    if c == 'JKT':
        f = 10000
    elif b > 3:
        f = 25000
    else:
        f = 15000
    if e > 200000:
        f = 0
    return e + f + e * 0.11


# ---------------------------------------------------------------------------
# 2) REFACTOR — 4 fungsi kecil, masing-masing satu tugas, maksimal 10 baris
# ---------------------------------------------------------------------------

def hitung_diskon(subtotal):
    """Diskon 10% bila subtotal di atas batas, kalau tidak Rp0."""
    if subtotal > BATAS_DISKON:
        return subtotal * TARIF_DISKON
    return 0


def hitung_ongkir(subtotal_setelah_diskon, jumlah_item, kota_tujuan):
    """Ongkir: gratis bila subtotal setelah diskon di atas batas;
    Jakarta lebih murah; luar Jakarta lebih mahal bila item banyak."""
    if subtotal_setelah_diskon > BATAS_GRATIS_ONGKIR:
        return 0
    if kota_tujuan == KOTA_JAKARTA:
        return ONGKIR_JAKARTA
    if jumlah_item > BATAS_BARANG_BANYAK:
        return ONGKIR_BARANG_BANYAK
    return ONGKIR_LUAR_JAKARTA


def hitung_pajak(subtotal_setelah_diskon):
    """Pajak 11% dari subtotal setelah diskon."""
    return subtotal_setelah_diskon * TARIF_PAJAK


def hitung_total_belanja(subtotal, jumlah_item, kota_tujuan):
    """Hanya menggabungkan ketiga perhitungan di atas."""
    diskon = hitung_diskon(subtotal)
    subtotal_setelah_diskon = subtotal - diskon
    ongkir = hitung_ongkir(subtotal_setelah_diskon, jumlah_item, kota_tujuan)
    pajak = hitung_pajak(subtotal_setelah_diskon)
    return subtotal_setelah_diskon + ongkir + pajak


# ---------------------------------------------------------------------------
# 3) BUKTI — 3 kasus uji: total sebelum dan sesudah refactor harus sama
# ---------------------------------------------------------------------------

KASUS_UJI = [
    # (nama, subtotal, jumlah_item, kota_tujuan)
    ("(a) Rp150.000, 2 item, Jakarta", 150000, 2, "JKT"),
    ("(b) Rp80.000, 5 item, luar Jakarta", 80000, 5, "BDG"),
    ("(c) Rp250.000, 1 item, Jakarta (gratis ongkir)", 250000, 1, "JKT"),
]

if __name__ == "__main__":
    print("Perincian versi refactor (cek hitungan tangan):")
    for nama, subtotal, jumlah_item, kota in KASUS_UJI:
        diskon = hitung_diskon(subtotal)
        setelah_diskon = subtotal - diskon
        ongkir = hitung_ongkir(setelah_diskon, jumlah_item, kota)
        pajak = hitung_pajak(setelah_diskon)
        total = hitung_total_belanja(subtotal, jumlah_item, kota)
        print(f"  {nama}")
        print(f"    diskon Rp{diskon:,.0f} | setelah diskon Rp{setelah_diskon:,.0f} | "
              f"ongkir Rp{ongkir:,.0f} | pajak Rp{pajak:,.0f} | TOTAL Rp{total:,.0f}")

    print("\nTes kesetaraan asli vs refactor:")
    lolos = 0
    for nama, subtotal, jumlah_item, kota in KASUS_UJI:
        asli = p(subtotal, jumlah_item, kota)
        baru = hitung_total_belanja(subtotal, jumlah_item, kota)
        status = "LOLOS" if asli == baru else "GAGAL"
        if asli == baru:
            lolos += 1
        print(f"[{status}] {nama}: asli={asli} refactor={baru}")
    print(f"\n{lolos}/{len(KASUS_UJI)} kasus uji lolos — refactor tidak mengubah hasil.")
