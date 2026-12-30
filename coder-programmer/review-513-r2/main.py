"""Review 513 r2: Kompilator / Interpreter / Runtime.

Prediksi sebelum jalan:
| Berkas | Prediksi | Alasan |
| A: if False: print(nama_belum_ada) | Mulai, Selesai, exit 0 | sintaks valid; cabang mati tidak dieksekusi, NameError tidak terjadi |
| B: if False: print(  (tidak lengkap) | SyntaxError, Mulai TIDAK tercetak | parsing/kompilasi bytecode seluruh berkas gagal sebelum eksekusi baris pertama |
| C: 100/0 | ZeroDivisionError saat runtime; versi perbaikan menolak 0 tanpa crash | pembagian dievaluasi saat berjalan, bukan saat parsing |
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

A = 'print("Mulai")\nif False:\n    print(nama_belum_ada)\nprint("Selesai")\n'
B = 'print("Mulai")\nif False:\n    print(\nprint("Selesai")\n'
C_ASLI = "pembagi = 0\nprint(100 / pembagi)\n"
C_FIX = '''def bagi(pembagi):
    if pembagi == 0:
        raise ValueError("pembagi tidak boleh 0")
    return 100 / pembagi

for p in (4, 0, -2):
    try:
        print(bagi(p))
    except ValueError as e:
        print(f"ditolak: {e}")
'''


def run(name, code):
    p = HERE / name
    p.write_text(code, encoding="utf-8")
    return subprocess.run([sys.executable, str(p)], capture_output=True, text=True)


def main():
    ra = run("berkas_a.py", A)
    print(f"A exit={ra.returncode} stdout={ra.stdout!r} stderr={ra.stderr!r}")
    assert ra.returncode == 0
    assert ra.stdout.splitlines() == ["Mulai", "Selesai"], ra.stdout

    rb = run("berkas_b.py", B)
    print(f"B exit={rb.returncode} stdout={rb.stdout!r} stderr_tail={rb.stderr.strip().splitlines()[-1] if rb.stderr.strip() else ''!r}")
    assert rb.returncode != 0
    assert "Mulai" not in rb.stdout, "SyntaxError harus menggagalkan sebelum baris pertama jalan"
    assert "SyntaxError" in rb.stderr

    rc = run("berkas_c_asli.py", C_ASLI)
    print(f"C-asli exit={rc.returncode} stderr_tail={rc.stderr.strip().splitlines()[-1] if rc.stderr.strip() else ''!r}")
    assert rc.returncode != 0 and "ZeroDivisionError" in rc.stderr

    rf = run("berkas_c_fix.py", C_FIX)
    print(f"C-fix exit={rf.returncode} stdout={rf.stdout!r}")
    assert rf.returncode == 0
    assert rf.stdout.splitlines() == ["25.0", "ditolak: pembagi tidak boleh 0", "-50.0"]

    print("PASS 513: A Mulai+Selesai | B SyntaxError sebelum Mulai | C ZeroDivisionError runtime, fix menolak 0 tanpa crash")


if __name__ == "__main__":
    main()
