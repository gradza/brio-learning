#!/usr/bin/env python3
"""Verifikasi programatik Dockerfile L28 (Putaran 1).

Memeriksa:
  1. Urutan instruksi benar: FROM -> WORKDIR -> COPY package*.json
     -> RUN npm install -> COPY . . -> EXPOSE 3000 -> CMD ["node", "server.js"]
  2. File yang dirujuk benar-benar ada: server.js, package.json
  3. server.js benar-benar menampilkan "Halo dari Docker" dan memakai port 3000
  4. EXPOSE dan CMD konsisten dengan server.js (port 3000, node server.js)

Jalankan: python3 r1_verifikasi.py
Keluar dengan kode 0 bila semua pemeriksaan lolos, 1 bila ada yang gagal.
Docker TIDAK dibutuhkan — ini verifikasi isi file, bukan build image.
"""

import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
failures = []
checks = []


def check(name, ok, detail=""):
    checks.append((name, ok, detail))
    if not ok:
        failures.append(name)
    print(f"[{'OK  ' if ok else 'GAGAL'}] {name}" + (f" — {detail}" if detail else ""))


def main():
    dockerfile = (BASE / "Dockerfile").read_text(encoding="utf-8")
    server_js = (BASE / "server.js").read_text(encoding="utf-8")

    # Ambil instruksi Dockerfile (abaikan komentar dan baris kosong),
    # dalam urutan kemunculannya.
    instr = []
    for line in dockerfile.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        instr.append(s)
    kinds = [s.split()[0].upper() for s in instr]

    # 1. Urutan instruksi yang diharapkan (subsequence, harus berurutan).
    expected = [
        ("FROM", r"^FROM\s+node:20-alpine\s*$"),
        ("WORKDIR", r"^WORKDIR\s+/app\s*$"),
        ("COPY", r"^COPY\s+package\*\.json\s+\./\s*$"),
        ("RUN", r"^RUN\s+npm install"),
        ("COPY", r"^COPY\s+\.\s+\.\s*$"),
        ("EXPOSE", r"^EXPOSE\s+3000\s*$"),
        ("CMD", r'^CMD\s+\["node",\s*"server\.js"\]\s*$'),
    ]
    pos = -1
    order_ok = True
    for kind, pattern in expected:
        found = None
        for i in range(pos + 1, len(instr)):
            if kinds[i] == kind and re.match(pattern, instr[i]):
                found = i
                break
        if found is None:
            order_ok = False
            check(f"Instruksi {kind} ({pattern}) ditemukan berurutan", False,
                  f"tidak ditemukan setelah posisi {pos}; instruksi: {instr}")
            break
        pos = found
    if order_ok:
        check("Urutan instruksi Dockerfile benar", True,
              "FROM -> WORKDIR -> COPY package*.json -> RUN npm install "
              "-> COPY . . -> EXPOSE 3000 -> CMD [\"node\", \"server.js\"]")

    # 1b. COPY package harus muncul SEBELUM RUN npm install (alasan cache layer).
    copy_pkg_i = next((i for i, s in enumerate(instr)
                       if re.match(r"^COPY\s+package\*\.json", s)), None)
    run_i = next((i for i, s in enumerate(instr)
                  if s.upper().startswith("RUN")), None)
    check("COPY package*.json sebelum RUN npm install (cache layer)",
          copy_pkg_i is not None and run_i is not None and copy_pkg_i < run_i,
          f"COPY di baris instruksi {copy_pkg_i}, RUN di {run_i}")

    # 1c. COPY . . harus muncul SETELAH RUN npm install.
    copy_all_i = next((i for i, s in enumerate(instr)
                       if re.match(r"^COPY\s+\.\s+\.\s*$", s)), None)
    check("COPY . . setelah RUN npm install",
          copy_all_i is not None and run_i is not None and copy_all_i > run_i,
          f"COPY . . di baris instruksi {copy_all_i}, RUN di {run_i}")

    # 2. File yang dirujuk benar-benar ada.
    check("server.js yang dirujuk CMD benar-benar ada", (BASE / "server.js").is_file())
    check("package.json yang disalin benar-benar ada", (BASE / "package.json").is_file())

    # 3. Isi server.js.
    check('server.js menampilkan "Halo dari Docker"',
          "Halo dari Docker" in server_js)
    check("server.js memakai port 3000",
          re.search(r"(PORT\s*=\s*3000|listen\(3000|listen\(PORT)", server_js) is not None)

    # 4. Konsistensi EXPOSE vs port aplikasi.
    check("EXPOSE 3000 konsisten dengan port server.js",
          "EXPOSE 3000" in dockerfile and "3000" in server_js)

    print()
    passed = len(checks) - len(failures)
    print(f"Hasil: {passed}/{len(checks)} pemeriksaan lolos.")
    if failures:
        print("GAGAL:", ", ".join(failures))
        return 1
    print("Semua pemeriksaan Dockerfile LOLOS.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
