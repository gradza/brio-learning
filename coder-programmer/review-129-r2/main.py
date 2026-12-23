"""Detektif tahap eksekusi: prediksi vs hasil nyata a/b/c."""
import subprocess, sys
from pathlib import Path
D = Path(__file__).parent
(D/"a_sintaks.py").write_text('print("A: mulai")\ndef rusak(:\n    print("A: di dalam fungsi")\n')
(D/"b_runtime.py").write_text('print("B: mulai")\nhasil = 10 / 0\nprint("B: selesai")\n')
(D/"c_fungsi.py").write_text('def hitung():\n    return 10 / 0\n\nprint("C: mulai")\nprint("C: fungsi sudah didefinisikan")\n# print(hitung())\n')

def jalan(nama):
    r = subprocess.run([sys.executable, nama], cwd=D, capture_output=True, text=True)
    akhir = (r.stderr.strip().splitlines() or ["-"])[-1]
    print(f"{nama}: stdout={r.stdout.strip()!r} error_terakhir={akhir!r}")
    return r

ra, rb, rc = jalan("a_sintaks.py"), jalan("b_runtime.py"), jalan("c_fungsi.py")
assert ra.stdout == "" and "SyntaxError" in ra.stderr      # diterjemahkan dulu, gagal sebelum eksekusi
assert "B: mulai" in rb.stdout and "ZeroDivisionError" in rb.stderr  # runtime, output sebagian
assert rc.returncode == 0 and "C: mulai" in rc.stdout       # fungsi belum dipanggil
# C setelah tanda # dihilangkan:
(D/"c_fungsi.py").write_text((D/"c_fungsi.py").read_text().replace("# print(hitung())", "print(hitung())"))
rc2 = jalan("c_fungsi.py")
assert "C: mulai" in rc2.stdout and "ZeroDivisionError" in rc2.stderr
# Perbaikan minimal B dan C:
(D/"b_runtime.py").write_text('print("B: mulai")\nhasil = 10 / 2\nprint("B: selesai", hasil)\n')
(D/"c_fungsi.py").write_text('def hitung():\n    return 10 / 2\n\nprint("C: mulai")\nprint(hitung())\n')
assert jalan("b_runtime.py").returncode == 0 and jalan("c_fungsi.py").returncode == 0
print("129-r2 OK sintaks gagal sebelum output; runtime sempat output sebagian; fungsi aman sampai dipanggil")
