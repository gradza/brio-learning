#!/usr/bin/env python3
"""
simulate_telephone.py — Simulasi rantai panggilan Ethernaut Telephone
Bounty-Security Hari-1, Lesson 6 Ronde 2 (Smart Contract & Web3)

PENTING / BATASAN JUJUR:
- solc dan forge TIDAK tersedia di VM ini (dicek 2026-11-22:
  `which forge solc` kosong; hanya python3 3.12.3), dan Ethernaut
  butuh browser + wallet. Jadi level ini TIDAK dimainkan di
  ethernaut.openzeppelin.com — yang dikerjakan adalah SIMULASI
  LOKAL atas logika kontrak yang sama persis (Telephone.sol /
  Attacker.sol di direktori ini).
- Yang dimodelkan secara setia dari semantik EVM (Solidity docs,
  "Units and Globally Available Variables"):
  * tx.origin = alamat EOA penanda tangan transaksi; TETAP SAMA
    di seluruh rantai call dalam satu transaksi.
  * msg.sender = pemanggil LANGSUNG dari call saat ini; BERUBAH
    pada setiap external call (EOA -> kontrak A -> kontrak B).
  * Hanya EOA yang bisa memulai transaksi (tx.origin selalu EOA).
- Alamat di sini label fiktif (0xOWNER, 0xATTACKER, 0xATTACKER_CT,
  0xTELEPHONE) — bukan alamat nyata, bukan private key apa pun.
- Tidak ada transaksi mainnet/testnet, tidak ada private key,
  tidak ada interaksi dengan kontrak orang lain.

Skenario:
  A — Kontrol: penyerang EOA memanggil Telephone.changeOwner
      LANGSUNG (tanpa perantara). Harusnya GAGAL mengubah owner.
  B — Serangan: EOA penyerang -> Attacker.attack() ->
      Telephone.changeOwner. Harusnya owner BERPINDAH ke penyerang.
  C — Patch: TelephoneFixed (require msg.sender == owner).
      Serangan B diulang -> GAGAL; owner sah tetap bisa ganti
      owner lewat panggilan langsung; penyerang langsung juga gagal.
  D — Kuis ronde 2 (varian Vault): Vault.withdraw() memakai
      require(tx.origin == owner); owner dibujuk memanggil
      kontrak jahat, kontrak jahat memanggil withdraw().
      Harusnya dana TERCURI (inilah jawaban kuis opsi 1).

Jalankan:  python3 simulate_telephone.py
"""
from __future__ import annotations

# --- Alamat fiktif (label, bukan alamat nyata) ---
OWNER = "0xOWNER...a1"        # EOA pemilik sah Telephone
ATTACKER = "0xATTACKER...b2"  # EOA penyerang
ATTACKER_CT = "0xATTACKER_CT...c3"  # alamat kontrak Attacker
TELEPHONE = "0xTELEPHONE...d4"


class CallFrame:
    """Satu frame call: mencatat tx.origin & msg.sender yang
    terlihat di dalam fungsi yang sedang dieksekusi."""

    def __init__(self, where: str, tx_origin: str, msg_sender: str):
        self.where = where
        self.tx_origin = tx_origin
        self.msg_sender = msg_sender

    def show(self) -> None:
        print(f"    [{self.where}] tx.origin={self.tx_origin} | "
              f"msg.sender={self.msg_sender}")


class Telephone:
    """Model Python dari Telephone.sol (RENTAN).
    changeOwner: if (tx.origin != msg.sender) { owner = _owner; }"""

    def __init__(self, owner: str):
        self.owner = owner

    def change_owner(self, tx_origin: str, msg_sender: str,
                     new_owner: str) -> bool:
        frame = CallFrame("di dalam Telephone.changeOwner",
                          tx_origin, msg_sender)
        frame.show()
        print(f"      cek: tx.origin ({tx_origin}) != "
              f"msg.sender ({msg_sender}) ? "
              f"{tx_origin != msg_sender}")
        if tx_origin != msg_sender:
            old = self.owner
            self.owner = new_owner
            print(f"      -> KONDISI TRUE: owner {old} -> {self.owner}")
            return True
        print(f"      -> KONDISI FALSE: owner tetap {self.owner} "
              f"(tidak ada perubahan, tidak revert)")
        return False


class TelephoneFixed:
    """Model Python dari Telephone yang SUDAH DIPATCH:
    require(msg.sender == owner); owner = _owner;"""

    def __init__(self, owner: str):
        self.owner = owner

    def change_owner(self, tx_origin: str, msg_sender: str,
                     new_owner: str) -> bool:
        frame = CallFrame("di dalam TelephoneFixed.changeOwner",
                          tx_origin, msg_sender)
        frame.show()
        print(f"      cek: msg.sender ({msg_sender}) == owner "
              f"({self.owner}) ? {msg_sender == self.owner}")
        if msg_sender != self.owner:
            print("      -> REVERT: require(msg.sender == owner) gagal; "
                  "owner tetap " + self.owner)
            return False
        old = self.owner
        self.owner = new_owner
        print(f"      -> LOLOS: owner {old} -> {self.owner}")
        return True


class Attacker:
    """Model Python dari Attacker.sol: satu fungsi attack() yang
    meneruskan panggilan ke Telephone.changeOwner(msg.sender)."""

    def __init__(self, address: str):
        self.address = address

    def attack(self, telephone, tx_origin: str, msg_sender: str) -> bool:
        # (a) Di dalam Attacker.attack: EOA memanggil kontrak ini.
        frame = CallFrame("di dalam Attacker.attack",
                          tx_origin, msg_sender)
        frame.show()
        print(f"      Attacker meneruskan: telephone.changeOwner("
              f"msg.sender={msg_sender})")
        # (b) Attacker memanggil Telephone: message call baru.
        # tx.origin TETAP EOA asal; msg.sender BERUBAH menjadi
        # alamat kontrak Attacker.
        print("    [hop: Attacker -> Telephone] message call baru: "
              "tx.origin tetap, msg.sender = alamat Attacker")
        return telephone.change_owner(
            tx_origin=tx_origin,          # TIDAK berubah
            msg_sender=self.address,      # BERUBAH: kontrak Attacker
            new_owner=msg_sender)         # EOA penyerang jadi owner


class Vault:
    """Model Python dari kontrak Vault pada KUIS ronde 2:
    withdraw() memakai require(tx.origin == owner)."""

    def __init__(self, owner: str, balance: int):
        self.owner = owner
        self.balance = balance  # ETH fiktif di vault

    def withdraw(self, tx_origin: str, msg_sender: str, to: str) -> bool:
        frame = CallFrame("di dalam Vault.withdraw()",
                          tx_origin, msg_sender)
        frame.show()
        print(f"      cek: require(tx.origin ({tx_origin}) == owner "
              f"({self.owner})) ? {tx_origin == self.owner}")
        if tx_origin != self.owner:
            print("      -> REVERT: bukan owner; dana aman.")
            return False
        amount = self.balance
        self.balance = 0
        print(f"      -> LOLOS: {amount} ETH dikirim ke {to}; "
              f"vault kini {self.balance} ETH")
        return True


class Malicious:
    """Kontrak jahat pada kuis: satu fungsi yang dipanggil owner,
    lalu memanggil Vault.withdraw()."""

    def __init__(self, address: str):
        self.address = address

    def do_something(self, vault: Vault, tx_origin: str,
                     msg_sender: str) -> bool:
        frame = CallFrame("di dalam Malicious.doSomething",
                          tx_origin, msg_sender)
        frame.show()
        print("      Kontrak jahat meneruskan: vault.withdraw()")
        print("    [hop: Malicious -> Vault] message call baru: "
              "tx.origin tetap owner, msg.sender = alamat Malicious")
        return vault.withdraw(tx_origin=tx_origin,
                              msg_sender=self.address,
                              to="0xATTACKER...b2")


def scenario_a_direct_call_fails() -> None:
    print("=" * 70)
    print("SKENARIO A — KONTROL: penyerang panggil changeOwner LANGSUNG")
    print("=" * 70)
    tel = Telephone(owner=OWNER)
    print(f"  owner awal: {tel.owner}")
    print("  Penyerang (EOA) memanggil Telephone.changeOwner(attacker):")
    print("    [hop: EOA penyerang -> Telephone] satu call, "
          "tx.origin == msg.sender == EOA penyerang")
    changed = tel.change_owner(tx_origin=ATTACKER, msg_sender=ATTACKER,
                               new_owner=ATTACKER)
    print(f"\n  HASIL: owner = {tel.owner} (berubah? {changed})")
    assert not changed and tel.owner == OWNER
    print("  => TERBUKTI: panggilan langsung GAGAL — persis seperti "
          "di Ethernaut: tx.origin == msg.sender membuat kondisi false.")


def scenario_b_attack_via_intermediary() -> None:
    print("\n" + "=" * 70)
    print("SKENARIO B — SERANGAN: EOA -> Attacker -> Telephone")
    print("=" * 70)
    tel = Telephone(owner=OWNER)
    atk = Attacker(address=ATTACKER_CT)
    print(f"  owner awal: {tel.owner}")
    print("  Penyerang (EOA) memanggil Attacker.attack(telephone):")
    changed = atk.attack(tel, tx_origin=ATTACKER, msg_sender=ATTACKER)
    print(f"\n  HASIL: owner = {tel.owner} (berubah? {changed})")
    assert changed and tel.owner == ATTACKER
    print("  => TERBUKTI: kepemilikan BERPINDAH ke penyerang. "
          "Satu kontrak perantara cukup — tanpa private key owner, "
          "tanpa modal, satu transaksi.")
    print("\n  TABEL RANTAI PANGGILAN (3 hop yang dilacak):")
    print("  | Hop | tx.origin | msg.sender |")
    print("  |-----|-----------|------------|")
    print(f"  | (a) EOA -> Attacker.attack | {ATTACKER} | {ATTACKER} |")
    print(f"  | (b) Attacker -> Telephone.changeOwner | {ATTACKER} | "
          f"{ATTACKER_CT} |")
    print(f"  | (c) di dalam changeOwner | {ATTACKER} | {ATTACKER_CT} |")
    print("  tx.origin TIDAK PERNAH berubah; msg.sender berubah di "
          "setiap external call. Itulah celahnya.")


def scenario_c_patched() -> None:
    print("\n" + "=" * 70)
    print("SKENARIO C — PATCH: require(msg.sender == owner)")
    print("=" * 70)
    tel = TelephoneFixed(owner=OWNER)
    atk = Attacker(address=ATTACKER_CT)
    print(f"  owner awal: {tel.owner}")
    print("  C1 — Serangan yang sama (EOA -> Attacker -> TelephoneFixed):")
    changed = atk.attack(tel, tx_origin=ATTACKER, msg_sender=ATTACKER)
    assert not changed and tel.owner == OWNER
    print(f"  HASIL C1: owner tetap {tel.owner} — serangan GAGAL.")
    print("\n  C2 — Varian yang TIDAK berhasil setelah patch: penyerang")
    print("       memanggil changeOwner SECARA LANGSUNG:")
    print("    [hop: EOA penyerang -> TelephoneFixed] tx.origin == "
          "msg.sender == penyerang, tapi msg.sender != owner")
    changed2 = tel.change_owner(tx_origin=ATTACKER, msg_sender=ATTACKER,
                                new_owner=ATTACKER)
    assert not changed2 and tel.owner == OWNER
    print(f"  HASIL C2: owner tetap {tel.owner} — panggilan langsung "
          f"penyerang JUGA gagal (require msg.sender == owner).")
    print("\n  C3 — Kontrol positif: owner sah ganti owner langsung:")
    changed3 = tel.change_owner(tx_origin=OWNER, msg_sender=OWNER,
                                new_owner="0xOWNER_BARU...e5")
    assert changed3 and tel.owner == "0xOWNER_BARU...e5"
    print(f"  HASIL C3: owner kini {tel.owner} — fungsi tetap berguna "
          f"bagi owner sah.")
    print("  => TERBUKTI: patch menutup serangan via perantara MAUPUN "
          "langsung, tanpa merusak fungsi sah.")
    print("  Catatan: setelah patch, owner yang memakai kontrak "
          "perantara/wallet pintar untuk memanggil changeOwner akan "
          "DITOLAK juga — itu harga yang benar: otorisasi harus "
          "berdasarkan pemanggil langsung, bukan penanda tangan awal.")


def scenario_d_vault_quiz() -> None:
    print("\n" + "=" * 70)
    print("SKENARIO D — KUIS RONDE 2 (varian Vault): "
          "require(tx.origin == owner)")
    print("=" * 70)
    vault = Vault(owner=OWNER, balance=100)
    mal = Malicious(address="0xMALICIOUS...f6")
    print(f"  Vault: owner={vault.owner}, saldo={vault.balance} ETH")
    print("  Penyerang membujuk owner memanggil satu fungsi di "
          "kontrak jahat (mis. 'klaim hadiah' / 'minta tanda tangan'):")
    print("    [hop: EOA owner -> Malicious.doSomething] tx.origin == "
          "msg.sender == owner")
    stolen = mal.do_something(vault, tx_origin=OWNER, msg_sender=OWNER)
    print(f"\n  HASIL: vault saldo = {vault.balance} ETH "
          f"(dicuri? {stolen})")
    assert stolen and vault.balance == 0
    print("  => TERBUKTI (jawaban kuis: opsi 1): dana Vault BERHASIL "
          "dicuri, karena tx.origin tetap owner di seluruh rantai "
          "panggilan, meskipun msg.sender di Vault adalah kontrak "
          "penyerang. Cek tx.origin == owner TIDAK membedakan "
          "'owner memanggil langsung' dari 'owner dipancing "
          "memanggil kontrak jahat'.")


if __name__ == "__main__":
    scenario_a_direct_call_fails()
    scenario_b_attack_via_intermediary()
    scenario_c_patched()
    scenario_d_vault_quiz()
    print("\n" + "=" * 70)
    print("SEMUA SKENARIO SELESAI — 4/4 assertion lolos.")
    print("Kesimpulan: (A) panggilan langsung gagal mengubah owner;")
    print("(B) via satu kontrak perantara owner berpindah ke penyerang;")
    print("(C) patch msg.sender == owner menutup serangan via perantara")
    print("    maupun langsung; (D) varian Vault tx.origin == owner")
    print("    memungkinkan pencurian dana lewat phishing.")
    print("=" * 70)
