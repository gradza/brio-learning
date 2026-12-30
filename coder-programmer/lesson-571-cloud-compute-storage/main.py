# Mesin keputusan sederhana dari tabel latihan: kebutuhan -> pilihan + alasan
def pilih(kebutuhan):
    tabel={
      "foto_profil": ("Object storage (S3)", "murah per GB, tahan lama, akses HTTP", "file statis banyak, bukan disk satu VM"),
      "database": ("Block storage + VM/container terkelola", "disk persisten melekat, IOPS konsisten", "database butuh disk blok, bukan objek"),
      "tugas_malam": ("Serverless terjadwal", "bayar per jalan, ~nol saat idle", "event singkat berkala, tanpa server dirawat"),
      "backup_statis": ("Object storage (S3)", "termurah untuk arsip besar", "daya tahan tinggi, akses jarang"),
    }
    return tabel[kebutuhan]
for k in ["foto_profil","database","tugas_malam","backup_statis"]:
    pilihan,biaya,teknis=pilih(k); print(f"{k}: {pilihan} | biaya: {biaya} | teknis: {teknis}")
assert pilih("foto_profil")[0].startswith("Object") and pilih("tugas_malam")[0].startswith("Serverless")
print("571 PASS tabel keputusan 3 kebutuhan + backup")
