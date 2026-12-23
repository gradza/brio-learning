"""477 r3: insiden produksi model v2.1 - klasifikasi batch A/B/C, tindakan
berbeda untuk bug pipeline vs drift, rencana rilis retrain canary 5%."""
import pathlib
HERE = pathlib.Path(__file__).parent
baseline = {"usia": 35, "missing": 1.0, "positif": 20, "akurasi": 90}
batch = {
    "A Senin": {"usia": 36, "missing": 1.2, "positif": 21, "akurasi": 89},
    "B Rabu": {"usia": 35, "missing": 18.0, "positif": 8, "akurasi": 76},
    "C 3 hari pasca-perbaikan": {"usia": 48, "missing": 1.0, "positif": 34, "akurasi": 78},
}
# Ambang alarm ditetapkan sebelum keputusan
AMBANG = {"usia_pct": 10, "missing_pp": 5, "positif_pp": 5, "akurasi_pp": 3}
def klasifikasi(m):
    if m["missing"] - baseline["missing"] > AMBANG["missing_pp"]:
        return "bug pipeline/data rusak"
    if abs(100 * (m["usia"] - baseline["usia"]) / baseline["usia"]) > AMBANG["usia_pct"]:
        return "dugaan drift populasi/konsep"
    return "variasi normal"
hasil = {}
for nama, m in batch.items():
    hasil[nama] = klasifikasi(m)
    print(f"{nama}: usia {m['usia']} ({100*(m['usia']-35)/35:+.0f}%), missing {m['missing']}%, "
          f"positif {m['positif']}%, akurasi {m['akurasi']}% -> {hasil[nama]}")
assert hasil["A Senin"] == "variasi normal"
assert hasil["B Rabu"] == "bug pipeline/data rusak"
assert hasil["C 3 hari pasca-perbaikan"] == "dugaan drift populasi/konsep"
tindakan_b = ("Batch B: JANGAN retrain dan jangan rollback model; perbaiki pipeline sumber "
              "data baru (missing pendapatan 18% sejak sumber itu aktif), isi ulang/backfill, "
              "validasi missing kembali ~1%. Melatih ulang dari data B berbahaya: model belajar "
              "pola data rusak (pendapatan hilang massal) sebagai sinyal, mengabadikan bug. "
              "Rollback hanya bila artefak model/data/kode ikut berubah, ke v2.1+data v14+commit a3f9 persis.")
tindakan_c = ("Batch C: pipeline sehat (missing 1%) tetapi usia rata-rata 35->48 dan akurasi "
              "90%->78% bertahan 3 hari = drift populasi nyata. Kumpulkan data berlabel baru "
              "dari populasi sekarang, latih kandidat dengan versi data baru tercatat, "
              "sementara v2.1 tetap jalan dengan pemantauan; rollback tidak menyelesaikan drift.")
rilis = ("Rilis kandidat: evaluasi pada data berlabel terbaru + segmen pengguna utama, "
         "shadow lalu canary 5%; rollback otomatis bila akurasi segmen utama turun >3 pp "
         "dari v2.1, missing >5%, atau positif menyimpang >5 pp dari shadow; promosi 100% "
         "setelah 7 hari canary bersih. Artefak disebut persis: model kandidat + versi data "
         "baru + commit kode, terdaftar di registry.")
dok = "# Keputusan batch A/B/C (baseline v2.1, data v14, commit a3f9)\n\n"
dok += "\n".join(f"- {n}: {hasil[n]}" for n in batch)
dok += f"\n\n{tindakan_b}\n\n{tindakan_c}\n\n{rilis}\n"
(HERE / "keputusan-batch.md").write_text(dok)
print("keputusan B (perbaiki pipeline) berbeda beralasan dari C (retrain data baru)")
print("477 r3 OK")
