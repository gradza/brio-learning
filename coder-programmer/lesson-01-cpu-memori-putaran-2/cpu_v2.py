# V2 Pelajaran 1 — CPU, Memori, Instruksi (lebih sulit dari Ronde 1)
# Ronde 1 hanya: a+b sekali jalan. Ronde 2: simulasi RAM, bytecode, 10 kasus uji.
import dis
from io import StringIO


def tambah(a, b):
    """Satu operasi tambah yang akan kita bedah bytecode-nya."""
    return a + b


# --- 1. Simulasi RAM sebagai dict nama -> nilai ---
ram = {}
ram["a"] = 5
ram["b"] = 3
ram["hasil"] = tambah(ram["a"], ram["b"])
assert ram["hasil"] == 8, ram

# --- 2. Bytecode: bukti CPU mengeksekusi instruksi satu per satu ---
buf = StringIO()
dis.dis(tambah, file=buf)
bytecode = buf.getvalue()
print("=== Bytecode tambah(a, b) ===")
print(bytecode)
assert "BINARY_OP" in bytecode or "BINARY_ADD" in bytecode
assert "RETURN_VALUE" in bytecode

# --- 3. 10 kasus uji, termasuk edge case ---
kasus = [
    (5, 3, 8), (10, 7, 17), (100, 23, 123), (2, 2, 4),
    (0, 0, 0), (-5, 5, 0), (-10, -20, -30),
    (1_000_000, 2_000_000, 3_000_000),
    (999, 1, 1000), (7, -3, 4),
]
for a, b, harap in kasus:
    ram["a"], ram["b"] = a, b
    ram["hasil"] = tambah(a, b)
    assert ram["hasil"] == harap, (a, b, ram["hasil"], harap)
    print(f"OK: {a} + {b} = {ram['hasil']} (RAM: a={a}, b={b}, hasil={ram['hasil']})")

print(f"\nSemua {len(kasus)}/10 kasus lulus. RAM akhir: {ram}")
print("Kesimpulan V2: CPU = eksekutor instruksi (LOAD, ADD, STORE, RETURN); "
      "RAM = penyimpanan sementara nama->nilai; bytecode membuktikan tiap baris "
      "Python menjadi beberapa instruksi mesin.")
