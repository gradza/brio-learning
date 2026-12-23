"""494 r2: agen inventaris mock, gerbang persetujuan, deteksi loop, audit."""
STOK = {"SKU-1": 5, "SKU-2": 0}
PESANAN = []

def cek_stok(sku):
    return STOK.get(sku)

def buat_pesanan_pembelian(sku, jumlah):
    PESANAN.append((sku, jumlah)); return f"PO-{len(PESANAN)}"

def validasi(alat, arg):
    if alat not in ("cek_stok", "buat_pesanan_pembelian"):
        return "alat tidak dikenal"
    if arg.get("sku") not in STOK:
        return "SKU tidak valid"
    if alat == "buat_pesanan_pembelian":
        j = arg.get("jumlah")
        if not isinstance(j, int) or isinstance(j, bool) or not 1 <= j <= 100:
            return "jumlah harus bilangan bulat 1-100"
    return None

def jalankan(usulan_model, setuju):
    """usulan_model: daftar (alat, argumen, alasan) dari model mock."""
    audit = []; sebelumnya = None
    for langkah, (alat, arg, alasan) in enumerate(usulan_model[:5], 1):
        if (alat, tuple(sorted(arg.items()))) == sebelumnya:
            audit.append((langkah, alat, arg, "loop", "LOOP_TERDETEKSI"))
            return "LOOP_TERDETEKSI", audit
        sebelumnya = (alat, tuple(sorted(arg.items())))
        galat = validasi(alat, arg)
        if galat:
            audit.append((langkah, alat, arg, "ditolak-validasi", galat))
            return "ARGUMEN_TIDAK_VALID", audit
        if alat == "cek_stok":
            hasil = cek_stok(arg["sku"])
            audit.append((langkah, alat, arg, "izin-baca", hasil))
            continue
        # Alat berisiko: ringkasan + persetujuan SEBELUM mutasi.
        ringkasan = (f"Buat pesanan {arg['sku']} x{arg['jumlah']} "
                     f"(stok kini {STOK[arg['sku']]})")
        if not setuju(ringkasan):
            audit.append((langkah, alat, arg, "ditolak-manusia",
                          "tidak dibuat"))
            return "DITOLAK_MANUSIA", audit  # berhenti, tanpa coba diam-diam
        hasil = buat_pesanan_pembelian(arg["sku"], arg["jumlah"])
        audit.append((langkah, alat, arg, "disetujui", hasil))
        return "SELESAI", audit
    return "BATAS_LANGKAH", audit

# 1 valid disetujui
sebelum = len(PESANAN)
status, audit = jalankan(
    [("cek_stok", {"sku": "SKU-2"}, "cek dulu"),
     ("buat_pesanan_pembelian", {"sku": "SKU-2", "jumlah": 20}, "stok 0")],
    setuju=lambda r: True)
assert status == "SELESAI" and len(PESANAN) == sebelum + 1
print("1 disetujui:", status, audit)
# 2 ditolak manusia: tidak ada mutasi
sebelum = len(PESANAN)
status, audit = jalankan(
    [("buat_pesanan_pembelian", {"sku": "SKU-1", "jumlah": 10}, "isi")],
    setuju=lambda r: False)
assert status == "DITOLAK_MANUSIA" and len(PESANAN) == sebelum
print("2 ditolak:", status, audit)
# 3 jumlah tidak valid
for j in (0, 101, 2.5, "10"):
    status, _ = jalankan(
        [("buat_pesanan_pembelian", {"sku": "SKU-1", "jumlah": j}, "x")],
        setuju=lambda r: True)
    assert status == "ARGUMEN_TIDAK_VALID", j
print("3 jumlah tidak valid: semua ditolak validasi")
# 4 loop panggilan identik
status, audit = jalankan(
    [("cek_stok", {"sku": "SKU-1"}, "cek"),
     ("cek_stok", {"sku": "SKU-1"}, "cek lagi")],
    setuju=lambda r: True)
assert status == "LOOP_TERDETEKSI"
print("4 loop:", status, audit)
print("494 r2 OK")
