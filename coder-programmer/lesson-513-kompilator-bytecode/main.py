# Lesson 513 - Kompilator / Interpreter / Runtime
# Compile source kecil menjadi code object, bongkar bytecode-nya dengan dis,
# lalu jalankan code object itu di runtime dan buktikan hasilnya.
import dis
from collections import Counter

SOURCE = """
total = 0
for i in range(5):
    total += i * i
"""

# 1) Kompilasi: source (teks) -> code object (bytecode + konstanta + nama).
code = compile(SOURCE, filename="<lesson-513>", mode="exec")
assert code.co_consts, "code object harus membawa konstanta"

# 2) Bongkar instruksi bytecode satu per satu.
instructions = list(dis.get_instructions(code))
opnames = [ins.opname for ins in instructions]
counts = Counter(opnames)

print("=== Source ===")
print(SOURCE.strip())
print("\n=== Bytecode (dis) ===")
dis.dis(code)
print("\n=== Ringkasan instruksi ===")
for opname, n in counts.most_common():
    print(f"{opname:<16} x{n}")
print(f"Total instruksi: {len(instructions)}")

# Instruksi kunci perulangan harus ada (nama opcode Python 3.11+).
assert "FOR_ITER" in opnames, "perulangan for harus jadi FOR_ITER"
assert "GET_ITER" in opnames, "range(...) harus diambil iteratornya"
assert any(op.startswith("JUMP") for op in opnames), "loop butuh lompatan balik"
assert any(op.startswith("BINARY_OP") or op.startswith("INPLACE") for op in opnames)

# 3) Runtime: eksekusi code object hasil kompilasi, bukan source-nya lagi.
namespace = {}
exec(code, namespace)
assert namespace["total"] == 0 + 1 + 4 + 9 + 16 == 30, namespace
print(f"\nHasil runtime: total = {namespace['total']} (0+1+4+9+16)")

# 4) Bukti bytecode != source: ubah nama variabel, struktur instruksi sama.
SOURCE2 = """
jumlah = 0
for k in range(5):
    jumlah += k * k
"""
code2 = compile(SOURCE2, filename="<lesson-513b>", mode="exec")
ops2 = [ins.opname for ins in dis.get_instructions(code2)]
assert ops2 == opnames, "ganti nama variabel tidak mengubah urutan opcode"
print("Ganti nama variabel -> urutan opcode identik: nama hilang di bytecode,")
print("yang tersisa instruksi + indeks ke tabel nama/konstanta.")

print("\nOK lesson 513: compile + dis + exec lulus semua assert.")
