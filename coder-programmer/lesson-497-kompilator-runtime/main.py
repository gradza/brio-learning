"""497: tiga error - sintaks (sebelum jalan), runtime bagi-nol, file hilang."""
import pathlib, subprocess, sys
HERE = pathlib.Path(__file__).parent
program = {
 "sintaks.py": "def sapa(:\n    print('halo')\n",
 "bagi_nol.py": "print('mulai')\nprint(10/0)\n",
 "file_hilang.py": "print('mulai')\nopen('tidak-ada-xyz.txt').read()\n",
}
hasil = {}
for nama, isi in program.items():
    (HERE/nama).write_text(isi)
    r = subprocess.run([sys.executable, str(HERE/nama)], capture_output=True, text=True)
    hasil[nama] = r
    print(f"--- {nama} exit={r.returncode} stdout={r.stdout.strip()!r}")
    print(r.stderr.strip().splitlines()[-1])
# Sintaks: gagal sebelum baris mana pun jalan (stdout kosong).
assert hasil["sintaks.py"].stdout == "" and "SyntaxError" in hasil["sintaks.py"].stderr
# Runtime: baris pertama sempat jalan, error muncul saat baris itu dieksekusi.
assert "mulai" in hasil["bagi_nol.py"].stdout and "ZeroDivisionError" in hasil["bagi_nol.py"].stderr
assert "mulai" in hasil["file_hilang.py"].stdout and "FileNotFoundError" in hasil["file_hilang.py"].stderr
(HERE/"catatan-error.md").write_text(
 "# 497 catatan\n\n- sintaks.py: SyntaxError sebelum program berjalan.\n"
 "- bagi_nol.py: ZeroDivisionError saat runtime, setelah 'mulai'.\n"
 "- file_hilang.py: FileNotFoundError saat runtime, setelah 'mulai'.\n"
 "- JIT menerjemahkan bagian panas menjadi kode mesin saat program berjalan.\n")
print("497 OK")
