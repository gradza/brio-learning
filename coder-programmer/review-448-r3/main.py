# 448 Portofolio GitHub (review ronde 3) - audit sebagai perekrut backend developer.
# Penjelasan: pin maksimal 3 repo terkuat yang relevan; tutorial/fork tanpa kontribusi
# dilabeli latihan/diarsipkan agar tak mengaburkan bukti.
repo = [  # nama, relevansi, masalah nyata, bukti klik, kontribusi jelas (0-2), jenis
 ("api-invoice", 2, 2, 2, 2, "pribadi"), ("etl-csv", 2, 2, 2, 1, "pribadi"),
 ("tutorial-react", 0, 0, 1, 0, "tutorial"), ("fork-besar", 1, 2, 2, 0, "fork tanpa kontribusi"),
 ("eksperimen-ml", 0, 1, 0, 1, "terbengkalai"), ("tutorial-python", 0, 0, 1, 0, "tutorial"),
]
for nama, *skor, jenis in repo: print(f"{nama:16} total {sum(skor)}/8 ({jenis})")
layak_pin = sorted([r for r in repo if r[5] == "pribadi"], key=lambda r: -sum(r[1:5]))[:3]
pin = [r[0] for r in layak_pin]
label_latihan = [r[0] for r in repo if r[5] != "pribadi"]
print("pin:", pin); print("label latihan/arsip:", label_latihan)
assert pin == ["api-invoice", "etl-csv"] and len(pin) <= 3
readme_profil = """| Masalah | Kontribusiku | Keputusan teknis | Bukti |
|---|---|---|---|
| Invoice dobel saat retry | handler idempoten | klaim atomik + key | demo + CI hijau |
| CSV kotor gagal impor | ETL validasi | proses idempoten | contoh output + pytest |"""
assert readme_profil.count("|") >= 12
print(readme_profil)
print("Uji 90 detik (simulasi incognito): kemampuan utama backend API andal, bukti terkuat api-invoice di pin pertama.")
print("448 r3 PASS")
