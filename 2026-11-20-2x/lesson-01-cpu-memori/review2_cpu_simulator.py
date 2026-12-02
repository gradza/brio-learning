# Review 2 — Pelajaran 1: CPU, Memori, Instruksi
# Ronde 1: tambah sederhana (5+3=8, 10+7, 100+23, 2+2).
# V2 (ronde 2 lama): simulasi RAM dict + bytecode dis + 10 kasus tambah.
# Review 2 (BARU): simulator CPU mini — LOAD/ADD/SUB/MUL/STORE/PRINT dengan
# jejak eksekusi per instruksi (PC, register, RAM). Data BARU: 14, 6, 9, 27, 48, 2.

RAM_AWAL = {"a": 14, "b": 6, "c": 9, "d": 27, "e": 48, "f": 2}

# Program: hasil1 = (a * b) - c = (14*6)-9 = 75 ; hasil2 = (d + e) * f = 150
PROGRAM = [
    ("LOAD", "R1", "a"),
    ("LOAD", "R2", "b"),
    ("MUL", "R3", "R1", "R2"),
    ("LOAD", "R4", "c"),
    ("SUB", "R5", "R3", "R4"),
    ("STORE", "hasil1", "R5"),
    ("LOAD", "R6", "d"),
    ("LOAD", "R7", "e"),
    ("ADD", "R8", "R6", "R7"),
    ("LOAD", "R9", "f"),
    ("MUL", "R10", "R8", "R9"),
    ("STORE", "hasil2", "R10"),
    ("PRINT", "R5"),
    ("PRINT", "R10"),
    ("HALT",),
]

OPERATOR = {"ADD": "+", "SUB": "-", "MUL": "x"}


def jalankan(ram, program):
    """Eksekusi instruksi satu per satu; kembalikan register + jejak."""
    reg = {}
    jejak = []
    pc = 0
    while pc < len(program):
        instr = program[pc]
        op = instr[0]
        if op == "LOAD":
            _, rd, addr = instr
            reg[rd] = ram[addr]
            jejak.append(f"PC={pc:02d} LOAD {rd},{addr}  -> {rd}={reg[rd]} (RAM -> register)")
        elif op in ("ADD", "SUB", "MUL"):
            _, rd, r1, r2 = instr
            a, b = reg[r1], reg[r2]
            reg[rd] = {"ADD": a + b, "SUB": a - b, "MUL": a * b}[op]
            jejak.append(f"PC={pc:02d} {op} {rd},{r1},{r2} -> {a}{OPERATOR[op]}{b}={reg[rd]} (ALU)")
        elif op == "STORE":
            _, addr, rs = instr
            ram[addr] = reg[rs]
            jejak.append(f"PC={pc:02d} STORE {addr},{rs} -> RAM[{addr}]={reg[rs]}")
        elif op == "PRINT":
            _, rs = instr
            jejak.append(f"PC={pc:02d} PRINT {rs} -> output: {reg[rs]}")
        elif op == "HALT":
            jejak.append(f"PC={pc:02d} HALT -> berhenti")
            break
        else:
            raise ValueError(f"instruksi tidak dikenal: {op}")
        pc += 1
    return reg, jejak


if __name__ == "__main__":
    ram = dict(RAM_AWAL)
    reg, jejak = jalankan(ram, PROGRAM)
    for baris in jejak:
        print(baris)
    print(f"\nTotal instruksi dieksekusi: {len(jejak)} (satu per satu, berurutan)")
    print(f"Register akhir: {reg}")
    print(f"RAM akhir: {ram}")
    assert ram["hasil1"] == 75, ram
    assert ram["hasil2"] == 150, ram
    assert len(jejak) == 15
    print("\nOK: hasil1 = (14x6)-9 = 75 ; hasil2 = (27+48)x2 = 150")
    print("Kesimpulan: CPU mengeksekusi instruksi satu per satu (fetch-decode-execute); "
          "register = tempat kerja cepat CPU, RAM = penyimpanan nama->nilai yang bertahan "
          "antar instruksi.")
