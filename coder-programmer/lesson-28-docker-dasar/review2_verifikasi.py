# review2_verifikasi.py — L28 Putaran 2: verifikasi programatik bahwa
# review2_app.js benar-benar membaca PESAN + PORT dari environment (bukan
# pesan statis) dan review2_Dockerfile mengikuti urutan yang benar.
# Jalankan: python3 review2_verifikasi.py   (exit 0 bila semua lolos)
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
app = (HERE / "review2_app.js").read_text()
dockerfile = (HERE / "review2_Dockerfile").read_text()
checks = []


def check(ok, label):
    checks.append(ok)
    print(f"[{'OK  ' if ok else 'GAGAL'}] {label}")


# 1. Pesan dibaca dari environment, bukan ditulis statis.
check("process.env.PESAN" in app, "review2_app.js membaca PESAN dari process.env")
# Tidak ada string pesan hasil akhir yang di-hardcode di res.end.
check('res.end(PESAN' in app, "res.end memakai variabel PESAN (bukan string statis)")
check("Halo dari Container A" not in app and "Halo dari Container B" not in app,
      "Tidak ada pesan 'Container A/B' yang di-hardcode di kode")
# 2. Port dibaca dari environment.
check("process.env.PORT" in app, "review2_app.js membaca PORT dari process.env")
check("3001" not in app and "3002" not in app,
      "Tidak ada port 3001/3002 yang di-hardcode di kode")
# 3. Default masih ada bila env tidak diset (aplikasi tetap jalan).
check('"Halo dari Container"' in app, "Ada pesan default bila PESAN tidak diset")
# 4. Dockerfile: urutan instruksi benar.
instr = re.findall(r"^(FROM|WORKDIR|COPY|RUN|EXPOSE|CMD)\b", dockerfile, re.M)
check(instr == ["FROM", "WORKDIR", "COPY", "RUN", "COPY", "EXPOSE", "CMD"],
      f"Urutan instruksi review2_Dockerfile benar — {' -> '.join(instr)}")
# 5. Dockerfile menyalin review2_package.json dulu lalu npm install (cache layer).
lines = [l for l in dockerfile.splitlines() if l.strip() and not l.strip().startswith("#")]
copy_pkg = next(i for i, l in enumerate(lines) if "review2_package.json" in l)
run_npm = next(i for i, l in enumerate(lines) if l.startswith("RUN npm install"))
check(copy_pkg < run_npm, "COPY review2_package.json sebelum RUN npm install (cache layer)")
# 6. Dockerfile menyalin review2_app.js yang dirujuk CMD dan file itu ada.
check("review2_app.js" in dockerfile and (HERE / "review2_app.js").exists(),
      "review2_app.js yang dirujuk CMD benar-benar ada")
check('CMD ["node", "review2_app.js"]' in dockerfile,
      'CMD menjalankan ["node", "review2_app.js"]')
# 7. EXPOSE 3000 konsisten dengan PORT default aplikasi.
check("EXPOSE 3000" in dockerfile, "EXPOSE 3000 konsisten dengan PORT default 3000")

print(f"Hasil: {sum(checks)}/{len(checks)} pemeriksaan lolos.")
if all(checks):
    print("Semua pemeriksaan review2 LOLOS.")
    sys.exit(0)
print("ADA PEMERIKSAAN GAGAL.")
sys.exit(1)
