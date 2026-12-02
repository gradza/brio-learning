# Review 3 — Pelajaran 1: CPU, Memori, Instruksi
# Ronde 1 & V2: tambah sekali jalan. Review 2: simulator CPU (kali/kurang, 14,6,9,27,48,2).
# Review 3 (BARU): perulangan — CPU mengeksekusi instruksi yang SAMA berulang kali
# (loop), plus bukti bytecode adanya instruksi lompat. Data BARU: faktorial 6, jumlah 1..20.
import dis
from io import StringIO


def faktorial(n):
    hasil = 1
    for i in range(2, n + 1):
        hasil *= i
    return hasil


def jumlah_sampai(n):
    total = 0
    for i in range(1, n + 1):
        total += i
    return total


# --- 1. Jejak loop faktorial 6 (simulasi PC yang kembali ke awal loop) ---
print("=== Jejak loop: 6! ===")
hasil = 1
langkah = 0
for i in range(2, 7):
    hasil *= i
    langkah += 1
    print(f"iterasi {langkah}: i={i}, hasil = sebelumnya x {i} = {hasil}")
assert hasil == 720
print(f"6! = {hasil} (benar: 720)")

print("\n=== Jejak loop: jumlah 1..20 ===")
total = 0
for i in range(1, 21):
    total += i
    if i in (1, 10, 20):
        print(f"i={i}: total={total}")
assert total == 210
print(f"jumlah 1..20 = {total} (benar: 210, rumus 20x21/2)")

# --- 2. Bytecode: bukti instruksi iterasi/lompat (loop = lompat balik) ---
buf = StringIO()
dis.dis(faktorial, file=buf)
bytecode = buf.getvalue()
print("\n=== Bytecode faktorial(n) ===")
print(bytecode)
assert "FOR_ITER" in bytecode or "JUMP" in bytecode
assert "RETURN_VALUE" in bytecode
print("OK: bytecode mengandung instruksi iterasi/lompat (FOR_ITER/JUMP) + RETURN_VALUE.")
print("Kesimpulan Review 3: loop bukan sihir — CPU mengeksekusi blok instruksi yang sama "
      "berulang kali sampai kondisi berhenti; instruksi lompat (JUMP) yang mengarahkan PC "
      "kembali ke awal loop.")
