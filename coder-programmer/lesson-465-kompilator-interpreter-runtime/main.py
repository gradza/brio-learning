"""465 Kompilator/Interpreter/Runtime: bytecode CPython via dis."""
import dis, io

def hitung_total(daftar):
    total = 0
    for x in daftar:
        total += x
    return total

assert hitung_total([1, 2, 3, 4]) == 10
assert hitung_total([]) == 0
buf = io.StringIO()
dis.dis(hitung_total, file=buf)
teks = buf.getvalue()
print(teks)
opnames = [ins.opname for ins in dis.get_instructions(hitung_total)]
print("opnames:", opnames)
# 3 instruksi penting: iterasi loop, penjumlahan in-place, return
penting = [op for op in opnames if op in ("FOR_ITER", "GET_ITER", "BINARY_OP", "INPLACE_ADD", "RETURN_VALUE", "RETURN_CONST")]
print("3 instruksi penting (contoh):", penting[:3])
assert any(op in opnames for op in ("FOR_ITER", "GET_ITER")), "loop harus ada di bytecode"
assert any(op in opnames for op in ("BINARY_OP", "INPLACE_ADD")), "penjumlahan harus ada"
assert any(op.startswith("RETURN") for op in opnames), "return harus ada"
assert len(penting) >= 3
# Runtime vs kompilator: compile() menghasilkan code object, interpreter menjalankannya
code = compile("hasil = 6 * 7", "<latihan>", "exec")
ns = {}
exec(code, ns)
assert ns["hasil"] == 42
print("OK 465: bytecode memuat loop+return, compile->exec runtime benar")
