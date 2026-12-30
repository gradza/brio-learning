"""Review 513 r3 (reviewId 400): VM mini berbasis stack.

Instruksi: PUSH n, ADD, SUB, MUL, PRINT, STORE nama, LOAD nama.
Error harus jelas (VMError berpesan), bukan crash mentah (IndexError dsb).
Stdlib only, semua di-assert.
"""


class VMError(Exception):
    """Error VM yang jelas untuk program yang salah."""


BINOPS = {
    "ADD": lambda a, b: a + b,
    "SUB": lambda a, b: a - b,
    "MUL": lambda a, b: a * b,
}


def jalankan(instruksi, verbose=True):
    """Jalankan daftar instruksi (tuple). Kembalikan (stack, variabel, keluaran)."""
    stack, variabel, keluaran = [], {}, []
    for ins in instruksi:
        op = ins[0]
        if op == "PUSH":
            stack.append(ins[1])
        elif op in BINOPS:
            if len(stack) < 2:
                raise VMError(
                    f"{op} butuh 2 nilai di stack, sekarang hanya {len(stack)}: {stack}"
                )
            b, a = stack.pop(), stack.pop()
            stack.append(BINOPS[op](a, b))
        elif op == "PRINT":
            if not stack:
                raise VMError("PRINT butuh 1 nilai di stack, stack kosong")
            keluaran.append(stack[-1])
        elif op == "STORE":
            if not stack:
                raise VMError(f"STORE {ins[1]} butuh 1 nilai di stack, stack kosong")
            variabel[ins[1]] = stack.pop()
        elif op == "LOAD":
            if ins[1] not in variabel:
                raise VMError(f"LOAD {ins[1]}: variabel belum pernah di-STORE")
            stack.append(variabel[ins[1]])
        else:
            raise VMError(f"instruksi tidak dikenal: {op!r}")
        if verbose:
            print(f"  {ins!s:<18} stack={stack} variabel={variabel}")
    return stack, variabel, keluaran


def main():
    print("Program 1: (7+5)*3")
    stack, _, out = jalankan([
        ("PUSH", 7), ("PUSH", 5), ("ADD",),
        ("PUSH", 3), ("MUL",), ("PRINT",),
    ])
    assert out == [36], out
    assert stack == [36], stack
    print(f"  hasil PRINT={out} stack akhir={stack}")

    print("Program 2: (10-4)*(2+3), hasil kurang disimpan dulu")
    stack, variabel, out = jalankan([
        ("PUSH", 10), ("PUSH", 4), ("SUB",), ("STORE", "kurang"),
        ("PUSH", 2), ("PUSH", 3), ("ADD",),
        ("LOAD", "kurang"), ("MUL",), ("PRINT",),
    ])
    assert variabel == {"kurang": 6}, variabel
    assert out == [30], out
    assert stack == [30], stack
    print(f"  variabel={variabel} hasil PRINT={out}")

    # Error jelas, bukan crash mentah.
    for program, potongan_pesan in [
        ([("PUSH", 1), ("ADD",)], "ADD butuh 2 nilai"),
        ([("ADD",)], "ADD butuh 2 nilai"),
        ([("LOMPAT", 3)], "instruksi tidak dikenal"),
        ([("LOAD", "belum_ada")], "belum pernah di-STORE"),
        ([("PRINT",)], "stack kosong"),
    ]:
        try:
            jalankan(program, verbose=False)
        except VMError as e:
            assert potongan_pesan in str(e), (program, e)
            print(f"  error jelas OK: {program} -> VMError: {e}")
        except Exception as e:  # crash mentah = gagal
            raise AssertionError(f"crash mentah {type(e).__name__}: {e} untuk {program}")
        else:
            raise AssertionError(f"harusnya VMError untuk {program}")

    print("PASS 513: (7+5)*3=36, (10-4)*(2+3)=30 via STORE/LOAD, error VM jelas")


if __name__ == "__main__":
    main()
