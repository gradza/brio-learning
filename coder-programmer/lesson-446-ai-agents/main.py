"""Loop agent tiruan maks 3 langkah: tool validasi, izin hapus, tool asing."""

def kalkulator(a, b, op):
    if op not in "+-*/":
        raise ValueError(f"operator tidak dikenal: {op}")
    return {"+": a+b, "-": a-b, "*": a*b, "/": a/b if b else None}[op]

def cuaca(kota):
    return {"Jakarta": "cerah 32C", "Bandung": "hujan 24C"}.get(kota, "tidak ada data")

TOOLS = {"kalkulator": kalkulator, "cuaca": cuaca}
DESTRUKTIF = {"hapus_data"}

def jalankan_langkah(nama_tool, args, izin_manusia=False):
    if nama_tool in DESTRUKTIF and not izin_manusia:
        return {"status": "butuh_konfirmasi", "tool": nama_tool}
    if nama_tool not in TOOLS:
        return {"status": "error", "pesan": f"tool tidak dikenal: {nama_tool}"}
    try:
        return {"status": "ok", "hasil": TOOLS[nama_tool](**args)}
    except (TypeError, ValueError) as e:
        return {"status": "error", "pesan": f"argumen salah: {e}"}

rencana = [
    ("cuaca", {"kota": "Jakarta"}, False),
    ("kalkulator", {"a": 6, "b": 7, "op": "*"}, False),
    ("hapus_data", {"id": 1}, False),
]
for i, (tool, args, izin) in enumerate(rencana[:3], 1):  # batas 3 langkah
    print(f"langkah {i}:", jalankan_langkah(tool, args, izin))
assert jalankan_langkah("cuaca", {"kota": "Jakarta"})["hasil"] == "cerah 32C"
assert jalankan_langkah("kalkulator", {"a": 6, "b": 7, "op": "*"})["hasil"] == 42
assert jalankan_langkah("tool_asing", {})["status"] == "error"
assert jalankan_langkah("kalkulator", {"a": "x"})["status"] == "error"
assert jalankan_langkah("hapus_data", {"id": 1})["status"] == "butuh_konfirmasi"
print("446 OK loop maks 3 langkah, validasi tool/argumen, hapus wajib izin manusia")
