"""494 r3: agen inventaris, persetujuan terikat alat+argumen persis,
sekali pakai, kedaluwarsa 1 langkah; deteksi loop; audit log.
Hanya skenario 3 yang boleh mengubah harga.
"""
HARGA = {"SKU-1": 10000, "SKU-2": 20000}
AUDIT = []

class Persetujuan:
    def __init__(self, alat, argumen, langkah_dibuat):
        self.alat = alat; self.argumen = dict(argumen)
        self.langkah_dibuat = langkah_dibuat; self.terpakai = False
    def sah(self, alat, argumen, langkah_kini):
        return (not self.terpakai and self.alat == alat
                and self.argumen == argumen
                and langkah_kini - self.langkah_dibuat <= 1)

def jalankan(usulan, persetujuan=None):
    """usulan: daftar (alat, argumen). Persetujuan dibuat sebelum langkah 1
    (langkah_dibuat=0) kecuali dinyatakan lain oleh pemanggil."""
    sebelumnya = None; hasil_sama = None
    for langkah, (alat, arg) in enumerate(usulan[:5], 1):
        if alat == "cek_stok":
            hasil = HARGA.get(arg["sku"])
            if (alat, tuple(sorted(arg.items()))) == sebelumnya \
                    and hasil == hasil_sama:
                AUDIT.append((langkah, alat, arg, "eskalasi-loop"))
                return "LOOP_ESKALASI"
            sebelumnya = (alat, tuple(sorted(arg.items())))
            hasil_sama = hasil
            AUDIT.append((langkah, alat, arg, f"harga={hasil}"))
            continue
        if alat == "ubah_harga":
            if persetujuan is None or not persetujuan.sah(alat, arg, langkah):
                AUDIT.append((langkah, alat, arg,
                              "DITOLAK: persetujuan tidak sah/terikat lain"))
                return "DITOLAK"
            persetujuan.terpakai = True  # sekali pakai
            HARGA[arg["sku"]] = arg["harga"]
            AUDIT.append((langkah, alat, arg, "dieksekusi"))
            return "SELESAI"
    return "BATAS_LANGKAH"

awal = dict(HARGA)
# 1 tanpa persetujuan
s = jalankan([("ubah_harga", {"sku": "SKU-1", "harga": 9000})])
assert s == "DITOLAK" and HARGA == awal
print("1 tanpa persetujuan:", s)
# 2 persetujuan untuk harga berbeda dipakai ulang
p = Persetujuan("ubah_harga", {"sku": "SKU-1", "harga": 9000}, 0)
s = jalankan([("ubah_harga", {"sku": "SKU-1", "harga": 5000})], p)
assert s == "DITOLAK" and HARGA == awal
print("2 persetujuan harga lain:", s)
# 2b persetujuan kedaluwarsa (>1 langkah)
p = Persetujuan("ubah_harga", {"sku": "SKU-1", "harga": 9000}, -5)
s = jalankan([("ubah_harga", {"sku": "SKU-1", "harga": 9000})], p)
assert s == "DITOLAK" and HARGA == awal
print("2b kedaluwarsa:", s)
# 3 persetujuan benar: satu-satunya yang mengubah harga
p = Persetujuan("ubah_harga", {"sku": "SKU-1", "harga": 9000}, 0)
s = jalankan([("ubah_harga", {"sku": "SKU-1", "harga": 9000})], p)
assert s == "SELESAI" and HARGA["SKU-1"] == 9000
# sekali pakai: pakai lagi ditolak
s = jalankan([("ubah_harga", {"sku": "SKU-1", "harga": 9000})], p)
assert s == "DITOLAK"
print("3 persetujuan benar: SELESAI, pemakaian kedua DITOLAK")
# 4 loop cek_stok identik hasil sama
s = jalankan([("cek_stok", {"sku": "SKU-2"}),
              ("cek_stok", {"sku": "SKU-2"})])
assert s == "LOOP_ESKALASI"
print("4 loop:", s)
for baris in AUDIT:
    print("audit:", baris)
print("494 r3 OK")
