#!/usr/bin/env python3
"""
simulate.py — Simulasi logika accounting VulnerableBank.sol
Bounty-Security Hari-1, Lesson 6 (Smart Contract & Web3)

PENTING / BATASAN JUJUR:
- solc dan forge TIDAK tersedia di VM ini (dicek: `which solc forge`
  tidak mengembalikan apa-apa), jadi kontrak TIDAK dieksekusi di EVM.
- File ini MENSIMULASIKAN logika kontrak dalam Python, baris demi
  baris mengikuti urutan instruksi withdraw() di VulnerableBank.sol:
  require -> call (serahkan kontrol ke penerima) -> baru kurangi saldo.
- Yang dimodelkan secara setia: (a) saldo internal `balances[]` vs
  saldo aktual kontrak `address(this).balance` yang BERPISAH saat
  reentrancy; (b) callback receive() penyerang yang memanggil
  withdraw() lagi sebelum state di-update; (c) versi PERBAIKAN
  (Checks-Effects-Interactions) sebagai pembanding.
- Tidak ada transaksi mainnet/testnet, tidak ada private key,
  tidak ada interaksi dengan kontrak orang lain. Semua saldo fiktif
  (satuan: ETH, angka bulat agar mudah dibaca).

Jalankan:  python3 simulate.py
"""
from __future__ import annotations


class VulnerableBank:
    """Model Python dari VulnerableBank.sol (versi RENTAN)."""

    def __init__(self, owner: str):
        self.balances: dict[str, int] = {}
        self.owner = owner
        self.contract_balance = 0  # address(this).balance

    def deposit(self, who: str, amount: int) -> None:
        assert amount > 0, "deposit 0"
        self.balances[who] = self.balances.get(who, 0) + amount
        self.contract_balance += amount
        print(f"  deposit: {who} +{amount} ETH "
              f"(saldo internal {who}={self.balances[who]}, "
              f"bank={self.contract_balance})")

    def withdraw(self, who: str, on_receive=None) -> None:
        """Urutan PERSIS seperti di .sol: CHECK -> CALL -> EFFECT.
        withdraw() menarik SELURUH saldo internal pemanggil, lalu
        baru menol-kannya (pola klasik `Fund` di Solidity docs).
        `= 0` (bukan `-= amount`) dipilih dengan sengaja: di Solidity
        0.8, pengurangan berulang akan underflow dan me-revert seluruh
        transaksi, sementara `= 0` membuat tiap panggilan ulang tetap
        valid — persis seperti exploit aslinya di EVM."""
        # CHECK
        amount = self.balances.get(who, 0)
        assert amount > 0, "saldo kosong"
        # INTERACTION: kirim ETH, kontrol pindah ke penerima.
        # Di EVM, call ke kontrak penyerang menjalankan receive() di sini.
        self.contract_balance -= amount
        print(f"  [call] bank kirim {amount} ETH ke {who} "
              f"(bank tersisa {self.contract_balance}, "
              f"saldo internal {who} MASIH {self.balances[who]} — belum di-nol-kan!)")
        if on_receive is not None:
            on_receive()  # <-- reentrancy: penyerang panggil withdraw() lagi
        # EFFECT (TERLAMBAT): baru sekarang saldo di-nol-kan.
        self.balances[who] = 0
        print(f"  [effect] saldo internal {who} kini {self.balances[who]}")

    def set_owner(self, who: str, new_owner: str) -> None:
        """BUG-02: tanpa require(msg.sender == owner). Siapa pun bisa."""
        old = self.owner
        self.owner = new_owner
        print(f"  setOwner: {who} mengubah owner {old} -> {new_owner} "
              f"(TANPA cek otorisasi!)")

    def withdraw_all(self, who: str) -> None:
        assert who == self.owner, "bukan owner"
        amount = self.contract_balance
        assert amount > 0, "bank kosong"
        self.contract_balance -= amount
        print(f"  withdrawAll: owner {who} menguras {amount} ETH")


class FixedBank(VulnerableBank):
    """Versi PERBAIKAN: Checks-Effects-Interactions (CEI)."""

    def withdraw(self, who: str, on_receive=None) -> None:
        # CHECK
        amount = self.balances.get(who, 0)
        assert amount > 0, "saldo kosong"
        # EFFECT dulu: nol-kan saldo SEBELUM interaksi eksternal.
        self.balances[who] = 0
        print(f"  [effect] saldo internal {who} di-nol-kan dulu -> "
              f"{self.balances[who]}")
        # INTERACTION terakhir.
        self.contract_balance -= amount
        print(f"  [call] bank kirim {amount} ETH ke {who} "
              f"(bank tersisa {self.contract_balance})")
        if on_receive is not None:
            on_receive()  # panggilan ulang akan GAGAL di require


def scenario_reentrancy() -> None:
    print("=" * 70)
    print("SKENARIO A — REENTRANCY pada withdraw() yang RENTAN")
    print("=" * 70)
    bank = VulnerableBank(owner="deployer")
    bank.deposit("alice", 10)
    bank.deposit("bob", 10)
    bank.deposit("attacker", 1)
    print(f"  -> bank={bank.contract_balance} ETH, "
          f"saldo internal attacker={bank.balances['attacker']} ETH\n")

    attacker_received = {"eth": 0}
    depth = {"n": 0}

    def attacker_receive():
        # receive() kontrak penyerang: panggil withdraw() lagi selama
        # bank masih punya uang. Di EVM ini terjadi otomatis saat call.
        depth["n"] += 1
        print(f"  [receive penyerang #{depth['n']}] callback masuk, "
              f"panggil withdraw() lagi...")
        if bank.contract_balance >= 1:
            attacker_received["eth"] += 1
            bank.withdraw("attacker", on_receive=attacker_receive)
        else:
            print("  [receive penyerang] bank sudah kosong, berhenti.")

    print("Penyerang memanggil withdraw() — hanya berhak 1 ETH:")
    attacker_received["eth"] += 1
    bank.withdraw("attacker", on_receive=attacker_receive)

    print("\nHASIL AKHIR SKENARIO A:")
    print(f"  Penyerang menerima total : {attacker_received['eth']} ETH "
          f"(haknya cuma 1 ETH!)")
    print(f"  Saldo internal attacker  : {bank.balances['attacker']} ETH "
          f"(catatan bank akhirnya 0 — tapi 21 ETH sudah keluar duluan)")
    print(f"  Saldo aktual bank        : {bank.contract_balance} ETH "
          f"(milik Alice+Bob ikut terkuras)")
    print(f"  Saldo internal Alice/Bob : {bank.balances['alice']}/"
          f"{bank.balances['bob']} ETH (catatan bilang masih ada, "
          f"uangnya sudah TIDAK ada)")
    assert attacker_received["eth"] == 21, "simulasi tidak menguras habis"
    assert bank.contract_balance == 0
    print("  => TERBUKTI: saldo internal vs saldo aktual BERPISAH. "
          "Bank mencatat Alice/Bob masih punya 10 ETH, tapi brankas kosong.")


def scenario_fixed() -> None:
    print("\n" + "=" * 70)
    print("SKENARIO B — PEMBANDING: withdraw() yang SUDAH DIPERBAIKI (CEI)")
    print("=" * 70)
    bank = FixedBank(owner="deployer")
    bank.deposit("alice", 10)
    bank.deposit("bob", 10)
    bank.deposit("attacker", 1)

    def attacker_receive():
        print("  [receive penyerang] callback masuk, panggil withdraw() lagi...")
        try:
            bank.withdraw("attacker", on_receive=attacker_receive)
        except AssertionError as e:
            print(f"  [receive penyerang] GAGAL seperti seharusnya: {e} "
                  f"(saldo sudah 0 sebelum call)")

    print("Penyerang memanggil withdraw():")
    bank.withdraw("attacker", on_receive=attacker_receive)
    print("\nHASIL AKHIR SKENARIO B:")
    print(f"  Saldo aktual bank: {bank.contract_balance} ETH "
          f"(hanya berkurang 1 ETH — milik penyerang sendiri)")
    print(f"  Saldo Alice/Bob utuh: {bank.balances['alice']}/"
          f"{bank.balances['bob']} ETH")
    assert bank.contract_balance == 20
    print("  => TERBUKTI: CEI menutup reentrancy — panggilan ulang "
          "gagal di CHECK karena EFFECT sudah ditulis duluan.")


def scenario_access_control() -> None:
    print("\n" + "=" * 70)
    print("SKENARIO C — MISSING ACCESS CONTROL pada setOwner()")
    print("=" * 70)
    bank = VulnerableBank(owner="deployer")
    bank.deposit("alice", 10)
    bank.deposit("bob", 10)
    print(f"  -> owner awal: {bank.owner}, bank={bank.contract_balance} ETH")
    print("Penyerang (bukan owner) memanggil setOwner(attacker):")
    bank.set_owner("attacker", "attacker")
    print("Penyerang kini owner, memanggil withdrawAll():")
    bank.withdraw_all("attacker")
    print("\nHASIL AKHIR SKENARIO C:")
    print(f"  Saldo aktual bank: {bank.contract_balance} ETH")
    assert bank.contract_balance == 0 and bank.owner == "attacker"
    print("  => TERBUKTI: satu fungsi tanpa access control membatalkan "
          "seluruh perlindungan onlyOwner di withdrawAll().")


def scenario_normal_withdraw() -> None:
    print("\n" + "=" * 70)
    print("SKENARIO D — KONTROL: withdraw NORMAL oleh pengguna jujur (EOA)")
    print("=" * 70)
    bank = VulnerableBank(owner="deployer")
    bank.deposit("alice", 10)
    print("Alice (EOA, tanpa callback) memanggil withdraw() (seluruh 10 ETH):")
    bank.withdraw("alice")  # tanpa on_receive: tidak ada reentrancy
    print("\nHASIL AKHIR SKENARIO D:")
    print(f"  Saldo internal Alice: {bank.balances['alice']} ETH, "
          f"bank={bank.contract_balance} ETH — konsisten.")
    assert bank.balances["alice"] == 0 and bank.contract_balance == 0
    print("  => Bug hanya meledak saat penerima adalah KONTRAK dengan "
          "callback — itulah kenapa audit harus berasumsi msg.sender "
          "bisa berupa kontrak jahat, bukan hanya manusia.")


if __name__ == "__main__":
    scenario_reentrancy()
    scenario_fixed()
    scenario_access_control()
    scenario_normal_withdraw()
    print("\n" + "=" * 70)
    print("SEMUA SKENARIO SELESAI — 4/4 assertion lolos.")
    print("Kesimpulan: (1) reentrancy menguras 21 ETH dari hak 1 ETH;")
    print("(2) CEI menutupnya; (3) setOwner() tanpa kontrol = takeover;")
    print("(4) pengguna jujur tidak memicu bug — penyeranglah yang memicu.")
    print("=" * 70)
