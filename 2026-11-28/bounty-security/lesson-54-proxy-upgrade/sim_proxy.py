"""Simulasi takeover initialize() pada proxy (BS54).
Model penyimpanan delegatecall: proxy menyimpan state, implementation
menyediakan logika. Attacker memanggil initialize() sebelum owner sah.
Jalankan: python3 sim_proxy.py"""
class ProxyState:
    def __init__(self):
        self.owner = None
        self.initialized = False

def initialize(state, caller):
    """Versi RENTAN: tanpa pelindung selain flag sekali-pakai."""
    if state.initialized:
        return "gagal: sudah diinisialisasi"
    state.owner = caller
    state.initialized = True
    return f"OK: {caller} menjadi owner"

def initialize_aman(state, caller, admin_yang_diharapkan):
    """Perbaikan: hanya admin yang diharapkan + initializer sekali pakai."""
    if state.initialized:
        return "gagal: sudah diinisialisasi"
    if caller != admin_yang_diharapkan:
        return "gagal: bukan admin yang diharapkan"
    state.owner = caller
    state.initialized = True
    return f"OK: {caller} menjadi owner"

if __name__ == "__main__":
    s = ProxyState()
    print("Rentan — deployer lupa initialize, attacker duluan:")
    print(" ", initialize(s, "attacker"))
    print("  owner sekarang:", s.owner, "| deployer mencoba:", initialize(s, "deployer"))
    assert s.owner == "attacker"
    s2 = ProxyState()
    print("Aman — attacker ditolak, deployer berhasil:")
    print(" ", initialize_aman(s2, "attacker", "deployer"))
    print(" ", initialize_aman(s2, "deployer", "deployer"))
    assert s2.owner == "deployer"
    print("KESIMPULAN: initialize() tak berpelindung = siapa pun bisa jadi owner;")
    print("perbaikan = initializer + hanya admin + disableInitializers() di implementation.")
