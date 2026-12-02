"""L47 — Refactoring yang Aman dengan Test (System Design & Karier).
Latihan Space: ambil satu fungsi panjang, tulis 2 test untuk perilakunya,
refactor menjadi 2-3 fungsi kecil bernama jelas, jalankan test setelah tiap
langkah, pastikan tetap hijau.

Fungsi panjang: hitung_total_belanja() — menghitung subtotal, diskon member,
pajak, dan ongkir sekaligus dalam satu fungsi.
"""
# --- SEBELUM (fungsi panjang, satu fungsi melakukan 4 hal) ---
def hitung_total_belanja(harga_satuan, jumlah, member, jarak_km):
    total = harga_satuan * jumlah
    if member:
        total = total - total * 0.1
    total = total + total * 0.11
    if jarak_km <= 5:
        total = total + 10000
    elif jarak_km <= 15:
        total = total + 20000
    else:
        total = total + 35000
    return round(total)


# --- SESUDAH (refactor: 3 fungsi kecil, perilaku sama) ---
def subtotal(harga_satuan, jumlah):
    return harga_satuan * jumlah

def diskon_member(nilai, member):
    return nilai * 0.9 if member else nilai

def tambah_pajak(nilai):
    return nilai * 1.11

def ongkir(jarak_km):
    if jarak_km <= 5:
        return 10000
    if jarak_km <= 15:
        return 20000
    return 35000

def hitung_total_belanja_baru(harga_satuan, jumlah, member, jarak_km):
    nilai = subtotal(harga_satuan, jumlah)
    nilai = diskon_member(nilai, member)
    nilai = tambah_pajak(nilai)
    return round(nilai + ongkir(jarak_km))


if __name__ == "__main__":
    # Bukti perilaku identik pada beberapa kasus (dipakai juga oleh test)
    kasus = [(100000, 2, True, 3), (50000, 1, False, 10), (25000, 4, True, 20),
             (10000, 1, False, 5), (10000, 1, False, 15), (10000, 1, False, 16)]
    for k in kasus:
        lama = hitung_total_belanja(*k)
        baru = hitung_total_belanja_baru(*k)
        assert lama == baru, f"{k}: lama={lama} baru={baru}"
        print(f"{k} -> {lama} (lama == baru)")
    print("L47 OK: refactor 1 fungsi panjang -> 4 fungsi kecil, perilaku identik")
