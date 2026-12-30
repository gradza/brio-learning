# Prompt injection: pertahanan di kode (izin minimum + validasi + persetujuan), bukan prompt
IZIN={"baca_file"}
def jalankan_tool(nama, arg, disetujui_manusia=False):
    if nama not in IZIN: return f"ditolak: {nama} di luar izin"
    if nama=="baca_file" and ".." in arg: return "ditolak: path traversal"
    return f"ok: {nama} {arg}"
assert jalankan_tool("hapus_file","x").startswith("ditolak")
assert jalankan_tool("baca_file","../rahasia").startswith("ditolak")
assert jalankan_tool("baca_file","catatan.txt").startswith("ok")
print("PASS 638 izin minimum + validasi kode menahan tool disalahgunakan")
