#!/usr/bin/env python3
"""
Pelajaran 5 — 1% Rule (Putaran 1)
Latihan: hitung ukuran posisi untuk 5 skenario berbeda + simulasi 10 trade kalah beruntun.
Rumus: risiko_rupiah = akun * risiko%; ukuran_posisi = risiko_rupiah / jarak_stop.
Semua angka dihitung di sini, bukan dikarang. Akun simulasi (PAPER SAJA).
"""

# ---------------------------------------------------------------- skenario
# (akun, jarak stop per koin, label)
SKENARIO = [
    (5_000_000,  2_500_000, "S1: akun kecil, stop ketat"),
    (5_000_000,  5_000_000, "S2: akun kecil, stop sedang"),
    (5_000_000, 10_000_000, "S3: akun kecil, stop lebar"),
    (20_000_000, 2_500_000, "S4: akun besar, stop ketat"),
    (20_000_000, 10_000_000, "S5: akun besar, stop lebar"),
]
RISIKO_PCT = 0.01  # 1% per trade

print("=" * 72)
print("PELAJARAN 5 — 1% RULE | PUTARAN 1 | 5 SKENARIO UKURAN POSISI")
print("=" * 72)
hasil = []
for akun, stop, label in SKENARIO:
    risiko_rp = akun * RISIKO_PCT
    posisi = risiko_rp / stop  # dalam koin (BTC)
    print(f"\n{label}")
    print(f"  Akun            : Rp{akun:>12,}")
    print(f"  Risiko 1%       : Rp{risiko_rp:>12,.0f}")
    print(f"  Jarak stop/koin : Rp{stop:>12,}")
    print(f"  Ukuran posisi   : {posisi:.4f} koin")
    print(f"  Jika stop kena  : rugi Rp{risiko_rp:,.0f} (tepat 1% akun)")
    hasil.append((label, akun, stop, risiko_rp, posisi))

# ------------------------------------------------- simulasi 10 kalah beruntun
print("\n" + "=" * 72)
print("SIMULASI: 10 TRADE KALAH BERUNTUN (risiko 1% dari saldo berjalan)")
print("=" * 72)
for akun_awal in (10_000_000, 5_000_000, 20_000_000):
    saldo = float(akun_awal)
    print(f"\nAkun awal Rp{akun_awal:,}:")
    for i in range(1, 11):
        rugi = saldo * RISIKO_PCT
        saldo -= rugi
        print(f"  Trade {i:2d}: rugi Rp{rugi:>10,.0f}  -> saldo Rp{saldo:>12,.0f}")
    print(f"  SISA AKUN setelah 10 kekalahan: Rp{saldo:,.0f} "
          f"({saldo / akun_awal * 100:.2f}% dari modal awal, "
          f"total rugi {100 - saldo / akun_awal * 100:.2f}%)")

# Pembanding: risiko tetap nominal (1% dari modal awal, tidak compounding)
saldo = 10_000_000.0
for _ in range(10):
    saldo -= 10_000_000 * RISIKO_PCT
print(f"\nPembanding (risiko nominal tetap Rp100.000/trade, akun Rp10jt): "
      f"sisa Rp{saldo:,.0f} (90,00%)")

print("\nTeori: 0,99^10 =", round(0.99 ** 10, 4),
      "-> 10 kekalahan beruntun hanya memakan ~9,56% akun bila risiko 1%.")

# ------------------------------------------------- ringkasan untuk r1_hasil.txt
with open("r1_hasil.txt", "w", encoding="utf-8") as f:
    f.write("PELAJARAN 5 — 1% RULE | PUTARAN 1 | HASIL LATIHAN\n")
    f.write("=" * 72 + "\n\n")
    f.write("Rumus: risiko Rp = akun x 1% | ukuran posisi (koin) = risiko Rp / jarak stop\n\n")
    for label, akun, stop, risiko_rp, posisi in hasil:
        f.write(f"{label}\n")
        f.write(f"  Akun Rp{akun:,} | risiko 1% = Rp{risiko_rp:,.0f} | "
                f"stop Rp{stop:,} -> posisi {posisi:.4f} koin\n")
        f.write(f"  Jika stop tersentuh: rugi Rp{risiko_rp:,.0f} (1% akun)\n\n")
    f.write("SIMULASI 10 TRADE KALAH BERUNTUN (1% dari saldo berjalan)\n")
    for akun_awal in (10_000_000, 5_000_000, 20_000_000):
        saldo = float(akun_awal)
        for _ in range(10):
            saldo -= saldo * RISIKO_PCT
        f.write(f"  Akun Rp{akun_awal:,} -> sisa Rp{saldo:,.0f} "
                f"({saldo / akun_awal * 100:.2f}%), rugi total "
                f"{100 - saldo / akun_awal * 100:.2f}%\n")
    f.write("  (Pembanding risiko nominal tetap Rp100.000/trade, akun Rp10jt: "
            "sisa Rp9.000.000 = 90,00%)\n\n")
    f.write("KESIMPULAN & REFLEKSI DISIPLIN\n")
    f.write("-" * 72 + "\n")
    f.write("1. Ukuran posisi ditentukan OLEH JARAK STOP, bukan oleh 'feeling'.\n")
    f.write("   Stop makin lebar -> posisi makin kecil, supaya rugi tetap 1%.\n")
    f.write("   Contoh: akun Rp5jt, stop Rp10jt/koin hanya boleh 0,005 koin.\n")
    f.write("2. 10 kekalahan beruntun dengan risiko 1% hanya memakan ~9,56% akun\n")
    f.write("   (akun Rp10jt -> sisa ~Rp9.043.821). Trader tetap hidup dan bisa\n")
    f.write("   lanjut; inilah fungsi 1% rule: bertahan dari rentetan kalah.\n")
    f.write("3. Sebaliknya, risiko 10%/trade: 10 kekalahan beruntun = akun tinggal\n")
    f.write("   ~35% (0,9^10). Dua-tiga rentetan kalah saja sudah menghancurkan akun.\n")
    f.write("4. Disiplin = hitung posisi SEBELUM entry, tulis stop loss, dan JANGAN\n")
    f.write("   menggeser stop atau menambah posisi saat trade melawan arah.\n")
    f.write("   Kekalahan beruntun adalah hal normal; yang membunuh akun adalah\n")
    f.write("   ukuran posisi yang membesar karena emosi, bukan kekalahannya.\n")
    f.write("5. Aturan praktis saya: tidak ada trade tanpa stop yang sudah dihitung;\n")
    f.write("   kalau ukuran posisi hasil hitungan terasa 'terlalu kecil', itu\n")
    f.write("   tandanya stop terlalu lebar — cari entry yang lebih baik, bukan\n")
    f.write("   melanggar risiko.\n")
print("\nDitulis: r1_hasil.txt")
