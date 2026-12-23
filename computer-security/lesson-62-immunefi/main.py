"""Aturan Immunefi: severity berbasis dampak, PoC hanya fork lokal/testnet (simulasi lab)."""

def severity(dampak):
    """Dampak dana menentukan tingkat, bukan kerumitan teknik."""
    if dampak in ("curi_dana_langsung", "kunci_dana", "cetak_token_tanpa_batas"):
        return "Critical"
    if dampak in ("kerugian_besar", "gangguan_serius"):
        return "High"
    if dampak in ("kerugian_terbatas", "griefing_berbiaya"):
        return "Medium"
    return "Low"

LINGKUNGAN_POC_IZIN = {"fork_lokal", "testnet", "kontrak_lab"}

def poc_boleh(lingkungan, in_scope, asumsi_admin_realistis=True):
    if lingkungan == "mainnet":
        return False, "eksploitasi mainnet TIDAK PERNAH diizinkan"
    if lingkungan not in LINGKUNGAN_POC_IZIN:
        return False, "lingkungan tak dikenal"
    if not in_scope:
        return False, "kontrak out-of-scope"
    if not asumsi_admin_realistis:
        return False, "asumsi admin tidak realistis"
    return True, "PoC fork/testnet, catat saldo awal-akhir"

# Ronde 1: severity dari dampak — teknik rumit berdampak kecil tetap rendah
assert severity("curi_dana_langsung") == "Critical"
assert severity("kunci_dana") == "Critical"
assert severity("kerugian_besar") == "High"
assert severity("info_saja") == "Low"

# Ronde 2: mainnet selalu terlarang, fork lokal/testnet in-scope diizinkan
assert poc_boleh("mainnet", True)[0] is False
assert poc_boleh("fork_lokal", True)[0] is True
assert poc_boleh("testnet", True)[0] is True

# Ronde 3: penolakan umum — out-of-scope & asumsi admin tak realistis menggugurkan laporan
assert poc_boleh("fork_lokal", False)[0] is False
assert poc_boleh("fork_lokal", True, asumsi_admin_realistis=False)[0] is False
print("62 immunefi: severity=dampak, mainnet terlarang mutlak, PoC fork/testnet in-scope saja OK")
