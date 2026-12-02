# L1 Putaran 2 (server) — Sistem skor game + tabel jejak CPU/RAM
# Kuis baru: a=2, b=a+3 (=5), a=b*2 (=10), print(a) -> 10 (indeks 1).
# Urutan instruksi penting: nilai baru a disimpan di RAM setelah dihitung.

def jalankan(urutan):
    skor, bonus = 10, 5
    print(f"  awal: skor={skor}, bonus={bonus}")
    for langkah in urutan:
        if langkah == "skor_tambah_bonus":
            skor = skor + bonus
            print(f"  skor = skor + bonus -> skor={skor}, bonus={bonus}")
        elif langkah == "bonus_kali_2":
            bonus = bonus * 2
            print(f"  bonus = bonus * 2 -> skor={skor}, bonus={bonus}")
    print(f"  print(skor) -> {skor}")
    return skor


print("=== Urutan asli: skor+=bonus, bonus*=2, skor+=bonus ===")
hasil_asli = jalankan(["skor_tambah_bonus", "bonus_kali_2", "skor_tambah_bonus"])
print("Prediksi saya: skor awal 10 + 5 = 15, bonus jadi 10, skor 15 + 10 = 25.")
assert hasil_asli == 25, hasil_asli

print("\n=== Urutan diubah: bonus*=2 dipindah setelah skor+=bonus terakhir ===")
hasil_baru = jalankan(["skor_tambah_bonus", "skor_tambah_bonus", "bonus_kali_2"])
print("Hasil baru: 10+5=15, 15+5=20, bonus jadi 10 (tidak dipakai lagi) -> print 20.")
assert hasil_baru == 20, hasil_baru

# Kuis: a = 2, b = a + 3, a = b * 2, print(a)
a = 2
b = a + 3
a = b * 2
print(f"\nKuis: a=2, b=a+3={b}, a=b*2={a} -> print(a) = {a}")
assert a == 10
print("KESIMPULAN: Mengubah urutan instruksi mengubah hasil akhir karena setiap instruksi membaca nilai variabel dari RAM pada saat itu juga dan menulis kembali nilai barunya; CPU mengeksekusi satu per satu secara berurutan dan tidak bisa menebak maksud programmer — nilai yang dipakai adalah nilai terakhir yang tersimpan di RAM.")
