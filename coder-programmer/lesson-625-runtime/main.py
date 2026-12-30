import dis, io, contextlib
def tambah(a,b): return a+b
def kali_cabang(a,b): return a*b if a>0 else -b
buf=io.StringIO()
with contextlib.redirect_stdout(buf): dis.dis(kali_cabang)
ops=buf.getvalue()
assert tambah(2,3)==5 and kali_cabang(3,4)==12 and kali_cabang(-1,4)==-4
assert "BINARY_OP" in ops or "BINARY_MULTIPLY" in ops
assert "POP_JUMP" in ops or "JUMP" in ops
print("PASS 625 bytecode: operasi + lompatan percabangan terlihat")
