"""Lab pribadi aman: validator konfigurasi lab lokal (defensif, tanpa jaringan)."""
from dataclasses import dataclass

@dataclass
class Lab:
    name: str
    bind: str          # alamat bind container/app rentan
    profile: str       # profil browser
    creds: str         # label kredensial
    wallet: str        # mainnet/testnet/fork/none
    reset_cmd: str
    real_data: bool

def validate(lab: Lab, main_profile="utama", main_creds="asli") -> list[str]:
    errs = []
    if lab.bind not in ("127.0.0.1", "localhost", "::1"):
        errs.append("bind publik: app rentan terekspos internet")
    if lab.profile == main_profile:
        errs.append("profil browser sama dengan profil utama")
    if lab.creds == main_creds:
        errs.append("kredensial lab sama dengan kredensial asli")
    if lab.wallet == "mainnet":
        errs.append("dompet mainnet di lab: dilarang")
    if not lab.reset_cmd.strip():
        errs.append("tidak ada perintah reset/snapshot")
    if lab.real_data:
        errs.append("data nyata di dalam lab")
    return errs

# Ronde 1: lab benar lolos, lab berbahaya ditolak semua alasannya
good = Lab("juice-shop", "127.0.0.1", "lab", "uji", "fork", "docker rm -f juice", False)
assert validate(good) == []
bad = Lab("dvwa", "0.0.0.0", "utama", "asli", "mainnet", "", True)
assert len(validate(bad)) == 6, validate(bad)

# Ronde 2: variasi — testnet boleh, bind LAN ditolak, reset kosong-spasi ditolak
assert validate(Lab("anvil", "localhost", "lab", "uji", "testnet", "anvil --fork", False)) == []
assert validate(Lab("x", "192.168.1.10", "lab", "uji", "none", "reset", False))
assert validate(Lab("x", "::1", "lab", "uji", "none", "   ", False))

# Ronde 3: checklist satu halaman ter-generate dari konfigurasi valid
def checklist(lab: Lab) -> str:
    assert validate(lab) == [], "checklist hanya untuk lab valid"
    return (f"# {lab.name}\n- alamat: http://{lab.bind} (lokal saja)\n"
            f"- profil: {lab.profile} | kredensial: {lab.creds} (uji)\n"
            f"- wallet: {lab.wallet} | reset: `{lab.reset_cmd}`\n")
cl = checklist(good)
assert "127.0.0.1" in cl and "reset" in cl
print("25 lab-pribadi: PASS (validator 6 aturan + checklist)")
