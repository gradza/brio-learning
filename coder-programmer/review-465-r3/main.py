"""465 r3: detektif fase eksekusi compile() vs exec() + traceback berantai."""
import traceback
kasus = {
 "A": "print('A')\ndef f():\n    return 10 +\n",
 "B": "print('B')\ndef f():\n    return 1/0\n",
 "C": "print('C')\ndef f():\n    return 1/0\nf()\n",
}
# Prediksi: A SyntaxError fase kompilasi, 'A' tak tercetak; B jalan penuh;
# C 'C' tercetak lalu ZeroDivisionError runtime saat f dipanggil.
for nama, kode in kasus.items():
    try:
        obj = compile(kode, "<uji>", "exec")
    except SyntaxError as e:
        print(nama, "fase kompilasi: SyntaxError", e.msg); assert nama == "A"; continue
    try:
        exec(obj, {})
        print(nama, "kompilasi+runtime OK"); assert nama == "B"
    except ZeroDivisionError:
        print(nama, "runtime: ZeroDivisionError"); assert nama == "C"
def tahap_akhir(): return 1/0
def proses(): return tahap_akhir()
def mulai(): return proses()
try:
    mulai()
except ZeroDivisionError:
    tb = traceback.extract_tb(__import__("sys").exc_info()[2])
    urutan = [f.name for f in tb if f.name in ("mulai", "proses", "tahap_akhir")]
    print("frame aktif:", " -> ".join(urutan), "| penyebab:", tb[-1].line)
    assert urutan == ["mulai", "proses", "tahap_akhir"]
# Tantangan: nama belum terdefinisi juga runtime (NameError), bukan kompilasi
obj = compile("print(variabel_belum_ada)", "<uji>", "exec")
try:
    exec(obj, {}); raise AssertionError
except NameError:
    print("NameError: fase runtime, sama seperti ZeroDivisionError")
print("Kesimpulan: compiler memeriksa sintaks seluruh file -> bytecode sebelum")
print("eksekusi; runtime menjalankan bytecode, mengelola frame panggilan & error.")
print("465 r3 OK")
