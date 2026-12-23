"""Uji runtime vs sintaks + py_compile, lalu perbaiki keduanya."""
import py_compile, subprocess, sys
from pathlib import Path
D = Path(__file__).parent
(D/"uji_runtime.py").write_text('print("Mulai")\nprint("Menghitung...")\nhasil = 10 / 0\nprint("Selesai")\n')
(D/"uji_sintaks.py").write_text('print("Mulai")\nprint("Menghitung...")\nif True print("Selesai")\n')
print("prediksi: runtime cetak 2 baris lalu ZeroDivisionError; sintaks tak cetak apa pun, SyntaxError")
for nama in ("uji_runtime.py", "uji_sintaks.py"):
    r = subprocess.run([sys.executable, nama], cwd=D, capture_output=True, text=True)
    print(nama, "stdout=", repr(r.stdout.strip()), "error=", (r.stderr.strip().splitlines() or ["-"])[-1])
    if nama == "uji_runtime.py":
        assert "Mulai" in r.stdout and "ZeroDivisionError" in r.stderr
    else:
        assert r.stdout == "" and "SyntaxError" in r.stderr
# py_compile: runtime lolos (bytecode), sintaks gagal
py_compile.compile(D/"uji_runtime.py", doraise=True)
try:
    py_compile.compile(D/"uji_sintaks.py", doraise=True); raise AssertionError("harusnya gagal")
except py_compile.PyCompileError:
    print("py_compile: uji_runtime OK, uji_sintaks gagal kompilasi")
(D/"uji_runtime.py").write_text('print("Mulai")\npembagi = 0\nhasil = 10 / pembagi if pembagi else 0\nprint("Selesai", hasil)\n')
(D/"uji_sintaks.py").write_text('print("Mulai")\nif True:\n    print("Selesai")\n')
for nama in ("uji_runtime.py", "uji_sintaks.py"):
    r = subprocess.run([sys.executable, nama], cwd=D, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
print("129-r3 OK parsing/kompilasi seluruh file dulu; runtime error baru saat operasi dijalankan")
