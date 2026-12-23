"""465 r2: kapan error terdeteksi - kompilasi vs runtime. Prediksi vs nyata."""
import subprocess, sys, tempfile, pathlib
kasus = {
 "A": 'print("A mulai")\nif True print("rusak")\n',
 "B": 'print("B mulai")\nif False:\n    print(1/0)\nprint("B selesai")\n',
 "C": 'print("C mulai")\nprint(1/0)\nprint("C selesai")\n',
 "D": 'def tidak_pernah_dipanggil():\n    if True print("rusak")\nprint("D selesai")\n',
}
# Prediksi SEBELUM run: A SyntaxError kompilasi, "A mulai" TIDAK tercetak;
# B selesai tanpa error; C "C mulai" lalu ZeroDivisionError runtime; D SyntaxError
# kompilasi (seluruh file dikompilasi dulu, walau fungsi tak dipanggil).
prediksi = {"A": ("", "SyntaxError"), "B": ("B mulai\nB selesai", None),
            "C": ("C mulai", "ZeroDivisionError"), "D": ("", "SyntaxError")}
with tempfile.TemporaryDirectory() as td:
    for nama, kode in kasus.items():
        p = pathlib.Path(td) / f"{nama}.py"; p.write_text(kode)
        r = subprocess.run([sys.executable, str(p)], capture_output=True, text=True)
        out, err = r.stdout.strip(), r.stderr
        exp_out, exp_err = prediksi[nama]
        assert out == exp_out, (nama, out)
        assert (exp_err is None and r.returncode == 0) or exp_err in err, (nama, err)
        print(nama, "stdout=", repr(out), "error=", exp_err or "-")
# Tantangan: kondisi input -> keputusan error hanya diketahui runtime
def versi_input(jawaban):
    if jawaban == "ya":
        return 1/0
    return "aman"
assert versi_input("tidak") == "aman"
try:
    versi_input("ya"); raise AssertionError("harusnya error")
except ZeroDivisionError:
    pass
print("Penjelasan: A/D gagal saat kompilasi ke bytecode sebelum baris mana pun jalan,")
print("jadi print pertama pun tak tercetak. B: cabang False tak dieksekusi runtime.")
print("C: baris sebelum error sudah jalan, output parsial tercetak.")
print("465 r2 OK")
