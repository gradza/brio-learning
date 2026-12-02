# review3_verifikasi.py — L28 Putaran 3: verifikasi programatik bahwa
# review3_app.js benar-benar membaca APP_MESSAGE + PORT dari environment (bukan
# pesan statis) dan review3_Dockerfile mengikuti urutan yang benar untuk
# image aplikasi-saya:v1.
# Jalankan: python3 review3_verifikasi.py   (exit 0 bila semua lolos)
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
app = (HERE / "review3_app.js").read_text()
dockerfile = (HERE / "review3_Dockerfile").read_text()
dockerignore = (HERE / "review3_dockerignore").read_text()
checks = []


def check(ok, label):
    checks.append(ok)
    print(f"[{'OK  ' if ok else 'GAGAL'}] {label}")


# 1. Pesan dibaca dari environment APP_MESSAGE, bukan ditulis statis.
check("process.env.APP_MESSAGE" in app, "review3_app.js membaca APP_MESSAGE dari process.env")
# Tidak ada string pesan hasil akhir yang di-hardcode di res.end.
check("res.end(APP_MESSAGE" in app, "res.end memakai variabel APP_MESSAGE (bukan string statis)")
check("Halo dari Container A" not in app and "Halo dari Container B" not in app,
      "Tidak ada pesan 'Container A/B' yang di-hardcode di kode")
# 2. Port dibaca dari environment.
check("process.env.PORT" in app, "review3_app.js membaca PORT dari process.env")
check("3001" not in app and "3002" not in app,
      "Tidak ada port 3001/3002 yang di-hardcode di kode")
# 3. Default masih ada bila env tidak diset (aplikasi tetap jalan).
check('"Halo dari Container"' in app, "Ada pesan default bila APP_MESSAGE tidak diset")
# 4. Dockerfile: urutan instruksi benar.
instr = re.findall(r"^(FROM|WORKDIR|COPY|RUN|EXPOSE|CMD)\b", dockerfile, re.M)
check(instr == ["FROM", "WORKDIR", "COPY", "RUN", "COPY", "EXPOSE", "CMD"],
      f"Urutan instruksi review3_Dockerfile benar — {' -> '.join(instr)}")
# 5. Dockerfile menyalin review3_package.json dulu lalu npm install (cache layer).
lines = [l for l in dockerfile.splitlines() if l.strip() and not l.strip().startswith("#")]
copy_pkg = next(i for i, l in enumerate(lines) if "review3_package.json" in l)
run_npm = next(i for i, l in enumerate(lines) if l.startswith("RUN npm install"))
check(copy_pkg < run_npm, "COPY review3_package.json sebelum RUN npm install (cache layer)")
# 6. Dockerfile menyalin review3_app.js yang dirujuk CMD dan file itu ada.
check("review3_app.js" in dockerfile and (HERE / "review3_app.js").exists(),
      "review3_app.js yang dirujuk CMD benar-benar ada")
check('CMD ["node", "review3_app.js"]' in dockerfile,
      'CMD menjalankan ["node", "review3_app.js"]')
# 7. EXPOSE 3000 konsisten dengan PORT default aplikasi.
check("EXPOSE 3000" in dockerfile, "EXPOSE 3000 konsisten dengan PORT default 3000")
# 8. Tag image dan nama container sesuai spesifikasi latihan.
check("aplikasi-saya:v1" in dockerfile, "Dockerfile menyebut image aplikasi-saya:v1")
check("container-a" in dockerfile and "container-b" in dockerfile,
      "Dockerfile menyebut container-a dan container-b")
check("3001:3000" in dockerfile and "3002:3000" in dockerfile,
      "Pemetaan port host 3001:3000 dan 3002:3000 tercatat")
# 9. .dockerignore (versi review3) mengecualikan hal yang tidak perlu masuk image.
check("node_modules" in dockerignore, "review3_dockerignore mengecualikan node_modules")
check(".git" in dockerignore, "review3_dockerignore mengecualikan .git")
# 10. package.json Putaran 3 merujuk file yang benar.
pkg = (HERE / "review3_package.json").read_text()
check('"main": "review3_app.js"' in pkg or '"main":"review3_app.js"' in pkg,
      "review3_package.json main = review3_app.js")
check('"name": "aplikasi-saya"' in pkg or '"name":"aplikasi-saya"' in pkg,
      "review3_package.json name = aplikasi-saya")

print(f"Hasil: {sum(checks)}/{len(checks)} pemeriksaan lolos.")
if all(checks):
    print("Semua pemeriksaan review3 LOLOS.")
    sys.exit(0)
print("ADA PEMERIKSAAN GAGAL.")
sys.exit(1)
