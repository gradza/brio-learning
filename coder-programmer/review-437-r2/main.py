# 437 - Microservices scorecard (review ronde 2)
# Konteks: SaaS absensi/payroll 200 perusahaan, 4 dev; laporan traffic 12x,
# CPU DB 90%; payroll butuh konsistensi kuat. Skor 1-5, makin tinggi makin baik
# (untuk biaya ops: makin tinggi = makin murah/ringan bagi tim kecil).
from pathlib import Path

KRITERIA = {  # nama: bobot
    "scaling": 0.25,
    "frekuensi ubah": 0.15,
    "isolasi gagal": 0.20,
    "konsistensi": 0.20,
    "biaya ops tim kecil": 0.20,
}
assert abs(sum(KRITERIA.values()) - 1.0) < 1e-9

PILIHAN = {
    "A modular monolith": {
        "scaling": 2,        # laporan 12x tetap membebani DB yang sama (CPU 90%)
        "frekuensi ubah": 3,  # modul rapi, tapi deploy tetap satu kesatuan
        "isolasi gagal": 2,   # laporan berat bisa menjatuhkan absensi/payroll
        "konsistensi": 5,     # satu transaksi, terkuat untuk payroll
        "biaya ops tim kecil": 5,  # paling ringan untuk 4 dev
    },
    "B pisah laporan saja": {
        "scaling": 5,        # laporan diskalakan sendiri + read replica
        "frekuensi ubah": 4,  # laporan berubah bebas; inti tetap monolith
        "isolasi gagal": 4,  # kegagalan/beban laporan tidak menjatuhkan inti
        "konsistensi": 4,    # payroll tetap transaksional; laporan boleh telat sesaat
        "biaya ops tim kecil": 4,  # satu layanan tambahan saja
    },
    "C pisah absensi+payroll+laporan": {
        "scaling": 5,
        "frekuensi ubah": 5,  # tiap layanan deploy sendiri
        "isolasi gagal": 5,
        "konsistensi": 2,    # payroll terdistribusi: saga/kompensasi, risiko inkonsistensi
        "biaya ops tim kecil": 2,  # tiga layanan berat untuk 4 dev
    },
}

total = {}
for nama, skor in PILIHAN.items():
    assert set(skor) == set(KRITERIA)
    assert all(1 <= s <= 5 for s in skor.values())
    total[nama] = sum(skor[k] * bobot for k, bobot in KRITERIA.items())

print("Bobot:", KRITERIA)
for nama in PILIHAN:
    print(f"{nama:<34} skor={PILIHAN[nama]} total berbobot={total[nama]:.2f}")

keputusan = max(total, key=total.get)
print(f"\nKeputusan: {keputusan} (total tertinggi {total[keputusan]:.2f})")
# Assert skor & keputusan konsisten dengan hitungan.
assert abs(total["A modular monolith"] - 3.35) < 1e-9
assert abs(total["B pisah laporan saja"] - 4.25) < 1e-9
assert abs(total["C pisah absensi+payroll+laporan"] - 3.80) < 1e-9
assert keputusan == "B pisah laporan saja"
assert total[keputusan] == max(total.values())

# Artefak rencana eksperimen harus memuat semua bagian wajib.
rencana = Path(__file__).with_name("RENCANA_EKSPERIMEN.md").read_text(encoding="utf-8")
for kata in ["2 minggu", "Batas layanan", "Kontrak", "Monitoring", "tracing",
             "p95", "error", "lead time", "biaya", "Rollback",
             "Sengaja TIDAK dipisah", "3 bulan", "Pemicu tinjau"]:
    assert kata in rencana, f"bagian wajib hilang: {kata}"
print("Artefak RENCANA_EKSPERIMEN.md: semua bagian wajib ada.")
print("437 OK: semua assert lulus.")
