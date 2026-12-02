#!/usr/bin/env python3
"""L14 — Simulasi logika smart contract di Python (forge/solc TIDAK tersedia).

Model: alamat = string; msg.sender dicatat per panggilan; hanyaOwner =
modifier yang memeriksa msg.sender == owner; revert = exception.
Semua "dana" fiktif (angka di dict, bukan chain nyata) — fork/testnet saja.

Ronde 1: Vault lesson (withdraw onlyOwner, emergencyWithdraw TANPA modifier).
Ronde 2: Token — mint() tanpa modifier, burn() dengan onlyOwner, setOwner()
  tanpa modifier; + sudut proxy: initialize() implementation bisa dipanggil
  langsung penyerang (proxy pattern yang lupa melindungi init).
Ronde 3: AccessControl ala OpenZeppelin — peran ADMIN/MINTER/PAUSER;
  matriks 4 pemanggil x fungsi sensitif + invarian totalSupply.
"""
OWNER, ALICE, BOB, ATTACKER = "0xOwner", "0xAlice", "0xBob", "0xAttacker"


class Revert(Exception):
    pass


class Vault:
    """Kontrak dari codeExample L14 (ditambah saldo agar bisa diuji)."""
    def __init__(self):
        self.owner = OWNER
        self.balance = 100  # ETH fiktif
        self.balances = {OWNER: 0, ATTACKER: 0}

    def _only_owner(self, sender):
        if sender != self.owner:
            raise Revert("bukan owner")

    def withdraw(self, sender, amount):
        self._only_owner(sender)
        self.balance -= amount
        self.balances[sender] = self.balances.get(sender, 0) + amount

    def emergencyWithdraw(self, sender, amount):
        # RENTAN: fungsi saudara tanpa modifier (persis codeExample L14).
        self.balance -= amount
        self.balances[sender] = self.balances.get(sender, 0) + amount


class VaultFixed(Vault):
    def emergencyWithdraw(self, sender, amount):
        self._only_owner(sender)
        super().emergencyWithdraw(sender, amount)


class Token:
    def __init__(self):
        self.owner = OWNER
        self.total_supply = 1000
        self.balances = {OWNER: 1000}

    def _only_owner(self, sender):
        if sender != self.owner:
            raise Revert("bukan owner")

    def mint(self, sender, to, amount):
        # RENTAN: tanpa modifier.
        self.total_supply += amount
        self.balances[to] = self.balances.get(to, 0) + amount

    def burn(self, sender, amount):
        self._only_owner(sender)
        self.total_supply -= amount
        self.balances[sender] -= amount

    def setOwner(self, sender, new_owner):
        # RENTAN: tanpa modifier — pengambilalihan kepemilikan.
        self.owner = new_owner


class ProxyImpl:
    """Implementation contract di belakang proxy: initialize() tidak dilindungi."""
    def __init__(self):
        self.owner = None
        self.initialized = False

    def initialize(self, sender, new_owner):
        # RENTAN: siapa pun bisa memanggil langsung ke implementation.
        if self.initialized:
            raise Revert("sudah diinisialisasi")
        self.owner = new_owner
        self.initialized = True


class AccessControl:
    ROLES = {"ADMIN", "MINTER", "PAUSER"}
    def __init__(self):
        self.roles = {OWNER: {"ADMIN"}}
        self.total_supply = 0
        self.paused = False

    def _has(self, sender, role):
        return role in self.roles.get(sender, set())

    def _need(self, sender, role):
        if not self._has(sender, role):
            raise Revert(f"butuh peran {role}")

    def grantRole(self, sender, role, who):
        self._need(sender, "ADMIN")
        self.roles.setdefault(who, set()).add(role)

    def mint(self, sender, to, amount):
        self._need(sender, "MINTER")
        if self.paused:
            raise Revert("paused")
        self.total_supply += amount

    def pause(self, sender):
        self._need(sender, "PAUSER")
        self.paused = True

    def setFee(self, sender, fee):
        self._need(sender, "ADMIN")
        self.fee = fee


def access_matrix(contract_cls, functions, callers):
    """Matriks akses: fungsi x pemanggil -> OK / REVERT."""
    rows = {}
    for fname in functions:
        for caller in callers:
            c = contract_cls()
            fn = getattr(c, fname)
            try:
                if fname in ("withdraw", "emergencyWithdraw"):
                    fn(caller, 10)
                elif fname == "mint":
                    fn(caller, caller, 10)
                elif fname == "setOwner":
                    fn(caller, ATTACKER)
                elif fname == "burn":
                    fn(caller, 10)
                rows[(fname, caller)] = "OK"
            except Revert as e:
                rows[(fname, caller)] = f"REVERT ({e})"
            except Exception as e:  # noqa
                rows[(fname, caller)] = f"ERROR {type(e).__name__}: {e}"
    return rows


if __name__ == "__main__":
    print("== RONDE 1: Vault lesson ==")
    v = Vault()
    try:
        v.withdraw(ATTACKER, 10)
        print("  withdraw oleh attacker: OK (SALAH — harus revert)")
    except Revert as e:
        print(f"  withdraw oleh attacker: REVERT ({e}) — benar")
    v.emergencyWithdraw(ATTACKER, 40)
    print(f"  emergencyWithdraw oleh attacker: OK — vault terkuras 40, sisa {v.balance}, attacker {v.balances[ATTACKER]}")
    assert v.balance == 60 and v.balances[ATTACKER] == 40
    m = access_matrix(Vault, ["withdraw", "emergencyWithdraw"], [OWNER, ATTACKER])
    for (f, c), r in m.items():
        print(f"  matriks Vault.{f} oleh {c}: {r}")
    vf = VaultFixed()
    try:
        vf.emergencyWithdraw(ATTACKER, 10)
        print("  FIXED emergencyWithdraw oleh attacker: OK (SALAH)")
    except Revert:
        print("  FIXED emergencyWithdraw oleh attacker: REVERT — perbaikan bekerja")

    print("== RONDE 2: Token + proxy initialize ==")
    t = Token()
    t.mint(ATTACKER, ATTACKER, 10_000)
    print(f"  mint oleh attacker: OK — totalSupply {t.total_supply} (inflasi tanpa batas)")
    # burn diuji pada instance SEGAR sebelum setOwner: bila diuji setelah
    # setOwner, attacker sudah menjadi owner sehingga burn lolos — itu bukan
    # bukti burn aman, melainkan artefak urutan pengujian (ditemukan saat
    # run pertama: burn attacker 'OK' karena owner sudah direbut).
    t_fresh = Token()
    try:
        t_fresh.burn(ATTACKER, 5)
        print("  burn oleh attacker: OK (SALAH)")
    except Revert as e:
        print(f"  burn oleh attacker (instance segar): REVERT ({e}) — satu-satunya fungsi yang dilindungi")
    t.setOwner(ATTACKER, ATTACKER)
    print(f"  setOwner oleh attacker: OK — owner kini {t.owner} (pengambilalihan)")
    t.burn(ATTACKER, 5)
    print(f"  burn oleh attacker SETELAH merebut owner: OK — benar, karena ia kini owner (dampak lanjutan setOwner)")
    impl = ProxyImpl()
    impl.initialize(ATTACKER, ATTACKER)
    print(f"  initialize implementation oleh attacker: OK — owner implementation = {impl.owner}")

    print("== RONDE 3: AccessControl matriks + invarian ==")
    ac = AccessControl()
    ac.grantRole(OWNER, "MINTER", ALICE)
    ac.grantRole(OWNER, "PAUSER", BOB)
    cases = [
        ("mint", ALICE, True), ("mint", BOB, False), ("mint", ATTACKER, False),
        ("pause", BOB, True), ("pause", ALICE, False),
        ("setFee", OWNER, True), ("setFee", ALICE, False),
        ("grantRole", OWNER, True), ("grantRole", ALICE, False),
    ]
    n_ok = 0
    for fname, caller, should_pass in cases:
        c = AccessControl()
        c.grantRole(OWNER, "MINTER", ALICE)
        c.grantRole(OWNER, "PAUSER", BOB)
        fn = getattr(c, fname)
        try:
            if fname == "mint":
                fn(caller, caller, 5)
            elif fname == "grantRole":
                fn(caller, "MINTER", ATTACKER)
            elif fname == "setFee":
                fn(caller, 10)
            else:
                fn(caller)
            got = True
        except Revert:
            got = False
        ok = got == should_pass
        n_ok += ok
        print(f"  [{'OK ' if ok else 'FAIL'}] {fname} oleh {caller}: {'OK' if got else 'REVERT'} (harap {'OK' if should_pass else 'REVERT'})")
    # Invarian: totalSupply hanya berubah lewat mint oleh MINTER.
    before = ac.total_supply
    try:
        ac.mint(ATTACKER, ATTACKER, 999)
    except Revert:
        pass
    assert ac.total_supply == before, "invarian rusak: supply berubah tanpa MINTER"
    ac.mint(ALICE, ALICE, 50)
    assert ac.total_supply == before + 50
    print(f"  invarian totalSupply: OK (tetap {before} setelah mint attacker gagal; {ac.total_supply} setelah mint MINTER)")
    print(f"  matriks AccessControl: {n_ok}/{len(cases)} sesuai ekspektasi")
    assert n_ok == len(cases)
    print("== semua simulasi L14 selesai, exit 0 ==")
