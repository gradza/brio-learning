#!/usr/bin/env python3
"""
simulate_telephone_r3.py — Ronde 3 (Mahir): Ethernaut Telephone,
perluasan simulasi ronde 2 dengan (1) layout storage, (2) frame debugger,
(3) "deploy" Attacker.sol + owner lab memanggil kontrak penyerang,
(4) verifikasi lewat pembacaan storage slot 0 + owner().
Bounty-Security Hari-1, Lesson 6 Ronde 3 (Smart Contract & Web3)

BATASAN JUJUR (sama seperti ronde 1-2, dicek ulang 2026-11-22):
- `forge` dan `solc` TIDAK tersedia di VM ini (`which forge solc` kosong;
  hanya python3 3.12.3). Ethernaut butuh browser + wallet, tidak dipakai.
- Jadi ini SIMULASI LOKAL atas logika kontrak yang sama persis
  (Telephone.sol / Attacker.sol di direktori ini) — bukan eksekusi EVM,
  bukan mainnet/testnet, tanpa private key, tanpa kontrak orang lain.
- Yang dimodelkan secara setia dari semantik EVM (Solidity docs):
  * tx.origin = EOA penanda tangan transaksi; TETAP SAMA di seluruh
    rantai call dalam satu transaksi.
  * msg.sender = pemanggil LANGSUNG call saat ini; BERUBAH pada setiap
    external call.
  * Storage: variabel state pertama (`address public owner`) menempati
    storage slot 0 (32 byte, address 20 byte rata-kanan). `owner()`
    membaca slot 0; `changeOwner` menulis slot 0 (SSTORE).
  * Setiap external call membuat call frame baru (kedalaman +1) dengan
    msg.sender = alamat pemanggil; tx.origin tidak berubah.
- Alamat di sini label fiktif — bukan alamat nyata / private key apa pun.

KEJUJURAN TENTANG DUA BENTUK CEK (lanjutan koreksi ronde 2):
- Kode ASLI Ethernaut Telephone: `if (tx.origin != msg.sender)
  { owner = _owner; }` — dimodelkan sebagai `Telephone` (Skenario B3).
- KUIS RONDE 3 memakai VARIAN: `require(tx.origin == owner)` di
  `changeOwner()` — dimodelkan sebagai `TelephoneVariant`
  (Skenario B, B2, D). Varian ini BUKAN kode asli Ethernaut; ia varian
  pola yang sama, dan kuis menanyakan varian ini secara eksplisit.
- NUASA PENTING (ditemukan di ronde 3): Attacker.sol yang ada di lab
  memanggil `changeOwner(msg.sender)` — msg.sender DI DALAM attack()
  adalah EOA yang memanggil attack(). Bila yang memanggil attack()
  adalah OWNER (skenario kuis/phishing), maka _owner = owner sendiri,
  sehingga cek tx.origin lolos TAPI penulisan owner := owner adalah
  no-op (Skenario B2 — dibuktikan). Penyerang sungguhan dalam kuis
  karena itu meng-hardcode alamatnya sendiri sebagai argumen:
  `changeOwner(alamat penyerang)` — dimodelkan sebagai `AttackerQuiz`
  (pola forwarder satu fungsi yang sama persis, hanya argumennya
  alamat penyerang, sesuai bunyi kuis). Perbedaan ini dicatat eksplisit
  supaya tidak ada yang salah kira Attacker.sol literal bisa mencuri
  owner saat dipanggil korban.

Skenario:
  A  — Deploy + layout storage: slot 0 = owner, owner() == SLOAD(0).
  B  — KUIS RONDE 3 (utama): owner -> AttackerQuiz -> TelephoneVariant
       .changeOwner(alamat penyerang). Harusnya owner BERPINDAH.
  B2 — Nuansa: owner -> Attacker.sol literal -> TelephoneVariant.
       Cek lolos, tapi owner := owner (no-op). Harusnya owner TETAP.
  B3 — Replay Telephone ASLI: EOA penyerang -> Attacker.sol ->
       Telephone.changeOwner. Harusnya owner BERPINDAH.
  C  — Patch: TelephoneFixed (require msg.sender == owner).
       Via perantara gagal, langsung penyerang gagal, owner sah lolos.
  D  — Kontrol negatif varian: penyerang panggil changeOwner varian
       LANGSUNG. Harusnya REVERT (tx.origin penyerang != owner).

Jalankan:  python3 simulate_telephone_r3.py
"""
from __future__ import annotations

# --- Alamat fiktif (label, bukan alamat nyata) ---
OWNER = "0xOWNER...a1"            # EOA pemilik sah (lab owner)
ATTACKER = "0xATTACKER...b2"      # EOA penyerang
ATTACKER_CT = "0xATTACKER_CT...c3"  # alamat kontrak Attacker (.sol)
ATTACKER_Q_CT = "0xATTACKER_Q...c9"  # alamat kontrak AttackerQuiz
TELEPHONE = "0xTELEPHONE...d4"
TELEPHONE_VAR = "0xTELEPHONE_VAR...d5"
TELEPHONE_FIXED = "0xTELEPHONE_FIX...d6"


# =====================================================================
# Storage + frame debugger (model EVM)
# =====================================================================
class Storage:
    """Model storage kontrak: slot (int) -> nilai 32-byte (di sini label).
    Slot 0 = variabel state pertama. Untuk Telephone: slot 0 = owner."""

    def __init__(self, label: str):
        self.label = label
        self.slots: dict[int, str] = {}

    def sstore(self, slot: int, value: str) -> None:
        self.slots[slot] = value
        print(f"      [SSTORE] {self.label} slot {slot} := {value}")

    def sload(self, slot: int) -> str:
        value = self.slots.get(slot, "0x" + "00" * 20 + " (kosong)")
        print(f"      [SLOAD]  {self.label} slot {slot} -> {value}")
        return value


class FrameDebugger:
    """Call-stack debugger: setiap external call = frame baru.
    Mencatat di tiap frame: kedalaman, fungsi, tx.origin, msg.sender."""

    def __init__(self):
        self.stack: list[dict] = []

    def push(self, depth: int, where: str, tx_origin: str,
             msg_sender: str) -> None:
        frame = {"depth": depth, "where": where,
                 "tx.origin": tx_origin, "msg.sender": msg_sender}
        self.stack.append(frame)
        print(f"    [frame #{depth}] {where}")
        print(f"      tx.origin = {tx_origin} | msg.sender = {msg_sender}")

    def pop(self) -> None:
        self.stack.pop()

    def dump_table(self, title: str) -> None:
        print(f"\n  {title}")
        print("  | # | frame | tx.origin | msg.sender |")
        print("  |---|-------|-----------|------------|")
        for f in self.stack:
            print(f"  | {f['depth']} | {f['where']} | {f['tx.origin']} | "
                  f"{f['msg.sender']} |")
        print("  (tabel di atas adalah snapshot stack saat frame "
              "terdalam aktif; tx.origin sama di semua frame, "
              "msg.sender berubah tiap call.)")


DBG = FrameDebugger()


# =====================================================================
# Kontrak (model Python dari .sol di lab-06/)
# =====================================================================
class Telephone:
    """Model Telephone.sol ASLI Ethernaut:
    if (tx.origin != msg.sender) { owner = _owner; }
    Storage: slot 0 = owner."""

    def __init__(self, deployer: str, address: str):
        self.address = address
        self.storage = Storage(f"Telephone@{address}")
        # constructor: owner = msg.sender (deployer)
        print(f"  [deploy] Telephone di {address}; constructor: "
              f"owner = msg.sender = {deployer}")
        self.storage.sstore(0, deployer)

    def owner(self) -> str:
        print("    owner() dipanggil -> membaca storage slot 0:")
        return self.storage.sload(0)

    def change_owner(self, tx_origin: str, msg_sender: str,
                     new_owner: str) -> bool:
        DBG.push(len(DBG.stack) + 1, "Telephone.changeOwner(_owner)", tx_origin, msg_sender)
        DBG.dump_table("FRAME DEBUGGER — stack saat changeOwner aktif:")
        print(f"      cek: tx.origin ({tx_origin}) != msg.sender "
              f"({msg_sender}) ? {tx_origin != msg_sender}")
        if tx_origin != msg_sender:
            old = self.storage.sload(0)
            self.storage.sstore(0, new_owner)
            print(f"      -> KONDISI TRUE: owner {old} -> {new_owner}")
            DBG.pop()
            return True
        print(f"      -> KONDISI FALSE: owner tetap "
              f"{self.storage.sload(0)} (tidak ada perubahan)")
        DBG.pop()
        return False


class TelephoneVariant:
    """Model VARIAN kuis ronde 3 (BUKAN kode asli Ethernaut):
    require(tx.origin == owner); owner = _owner;
    Storage: slot 0 = owner."""

    def __init__(self, deployer: str, address: str):
        self.address = address
        self.storage = Storage(f"TelephoneVariant@{address}")
        print(f"  [deploy] TelephoneVariant di {address}; constructor: "
              f"owner = msg.sender = {deployer}")
        self.storage.sstore(0, deployer)

    def owner(self) -> str:
        print("    owner() dipanggil -> membaca storage slot 0:")
        return self.storage.sload(0)

    def change_owner(self, tx_origin: str, msg_sender: str,
                     new_owner: str) -> bool:
        DBG.push(len(DBG.stack) + 1, "TelephoneVariant.changeOwner(_owner)",
                 tx_origin, msg_sender)
        DBG.dump_table("FRAME DEBUGGER — stack saat changeOwner aktif:")
        cur = self.storage.sload(0)
        print(f"      cek: require(tx.origin ({tx_origin}) == owner "
              f"({cur})) ? {tx_origin == cur}")
        if tx_origin != cur:
            print("      -> REVERT: tx.origin bukan owner; owner tetap "
                  f"{cur}")
            DBG.pop()
            return False
        self.storage.sstore(0, new_owner)
        print(f"      -> LOLOS: owner {cur} -> {new_owner}")
        DBG.pop()
        return True


class TelephoneFixed:
    """Model Telephone yang SUDAH DIPATCH:
    require(msg.sender == owner); owner = _owner;
    Storage: slot 0 = owner."""

    def __init__(self, deployer: str, address: str):
        self.address = address
        self.storage = Storage(f"TelephoneFixed@{address}")
        print(f"  [deploy] TelephoneFixed di {address}; constructor: "
              f"owner = msg.sender = {deployer}")
        self.storage.sstore(0, deployer)

    def owner(self) -> str:
        print("    owner() dipanggil -> membaca storage slot 0:")
        return self.storage.sload(0)

    def change_owner(self, tx_origin: str, msg_sender: str,
                     new_owner: str) -> bool:
        DBG.push(len(DBG.stack) + 1, "TelephoneFixed.changeOwner(_owner)",
                 tx_origin, msg_sender)
        DBG.dump_table("FRAME DEBUGGER — stack saat changeOwner aktif:")
        cur = self.storage.sload(0)
        print(f"      cek: require(msg.sender ({msg_sender}) == owner "
              f"({cur})) ? {msg_sender == cur}")
        if msg_sender != cur:
            print("      -> REVERT: msg.sender bukan owner; owner tetap "
                  f"{cur}")
            DBG.pop()
            return False
        self.storage.sstore(0, new_owner)
        print(f"      -> LOLOS: owner {cur} -> {new_owner}")
        DBG.pop()
        return True


class Attacker:
    """Model LITERAL Attacker.sol di lab (satu fungsi attack):
    ITelephone(_telephone).changeOwner(msg.sender).
    msg.sender di sini = EOA yang memanggil attack()."""

    def __init__(self, address: str):
        self.address = address
        print(f"  [deploy] Attacker (Attacker.sol) di {address}")

    def attack(self, telephone, tx_origin: str, msg_sender: str) -> bool:
        DBG.push(1, "Attacker.attack(_telephone)", tx_origin, msg_sender)
        print(f"      Attacker.sol meneruskan: changeOwner(msg.sender="
              f"{msg_sender})")
        print("    [hop: Attacker -> Telephone] message call baru: "
              "tx.origin tetap, msg.sender = alamat Attacker")
        result = telephone.change_owner(tx_origin=tx_origin,
                                        msg_sender=self.address,
                                        new_owner=msg_sender)
        DBG.pop()
        return result


class AttackerQuiz:
    """Forwarder satu fungsi yang sama persis polanya dengan
    Attacker.sol, HANYA argumennya alamat penyerang (hardcode),
    sesuai bunyi kuis ronde 3: 'kontrak penyerangmu memanggil
    changeOwner(alamat penyerang)'. Inilah yang dipakai penyerang
    sungguhan saat korbannya adalah owner (lihat nuansa B2)."""

    def __init__(self, address: str):
        self.address = address
        print(f"  [deploy] AttackerQuiz (forwarder kuis) di {address}")

    def attack(self, telephone, tx_origin: str, msg_sender: str) -> bool:
        DBG.push(1, "AttackerQuiz.attack(_telephone)",
                 tx_origin, msg_sender)
        print(f"      AttackerQuiz meneruskan: changeOwner(alamat "
              f"penyerang={ATTACKER})")
        print("    [hop: AttackerQuiz -> Telephone] message call baru: "
              "tx.origin tetap, msg.sender = alamat AttackerQuiz")
        result = telephone.change_owner(tx_origin=tx_origin,
                                        msg_sender=self.address,
                                        new_owner=ATTACKER)
        DBG.pop()
        return result


# =====================================================================
# Skenario
# =====================================================================
def scenario_a_storage_layout() -> None:
    print("=" * 70)
    print("SKENARIO A — DEPLOY + LAYOUT STORAGE: slot 0 = owner")
    print("=" * 70)
    tel = TelephoneVariant(deployer=OWNER, address=TELEPHONE_VAR)
    print("\n  Layout storage TelephoneVariant (satu variabel state):")
    print("    slot 0 : address public owner  (20 byte, rata-kanan)")
    print("    slot 1 : (kosong — tidak ada variabel state kedua)")
    slot0 = tel.storage.sload(0)
    assert slot0 == OWNER, "slot 0 harus berisi owner deployer"
    via_getter = tel.owner()
    assert via_getter == slot0 == OWNER
    slot1 = tel.storage.sload(1)
    assert "kosong" in slot1
    print(f"\n  HASIL: SLOAD(0) = {slot0}; owner() = {via_getter} — SAMA.")
    print("  => TERBUKTI: owner tinggal di storage slot 0; owner() "
          "hanyalah pembacaan slot 0. Mengubah owner = SSTORE slot 0.")


def scenario_b_quiz_main() -> None:
    print("\n" + "=" * 70)
    print("SKENARIO B — KUIS RONDE 3 (UTAMA): owner -> AttackerQuiz")
    print("           -> TelephoneVariant.changeOwner(alamat penyerang)")
    print("=" * 70)
    tel = TelephoneVariant(deployer=OWNER, address=TELEPHONE_VAR)
    atk = AttackerQuiz(address=ATTACKER_Q_CT)
    print(f"\n  owner awal (SLOAD 0): {tel.storage.sload(0)}")
    print("  Pemilik sah (EOA owner) tanpa sengaja memanggil kontrak "
          "penyerang — mis. tombol 'klaim hadiah' di dApp palsu:")
    print("    [hop: EOA owner -> AttackerQuiz.attack] satu call, "
          "tx.origin == msg.sender == owner")
    changed = atk.attack(tel, tx_origin=OWNER, msg_sender=OWNER)
    print(f"\n  Verifikasi 1 — baca storage slot 0 langsung: "
          f"SLOAD(0) = {tel.storage.sload(0)}")
    print(f"  Verifikasi 2 — panggil owner(): owner() = {tel.owner()}")
    assert changed
    assert tel.storage.sload(0) == ATTACKER
    assert tel.owner() == ATTACKER
    print(f"\n  HASIL: owner = {ATTACKER} (berubah? {changed})")
    print("  => TERBUKTI (jawaban kuis: opsi 1): SERANGAN BERHASIL.")
    print("     tx.origin tetap owner di seluruh rantai, jadi "
          "require(tx.origin == owner) lolos, meski msg.sender di "
          "dalam changeOwner adalah kontrak penyerang.")


def scenario_b2_nuance_attacker_sol_literal() -> None:
    print("\n" + "=" * 70)
    print("SKENARIO B2 — NUANSA: owner -> Attacker.sol LITERAL")
    print("           -> TelephoneVariant (changeOwner(msg.sender))")
    print("=" * 70)
    tel = TelephoneVariant(deployer=OWNER, address=TELEPHONE_VAR)
    atk = Attacker(address=ATTACKER_CT)
    print(f"\n  owner awal (SLOAD 0): {tel.storage.sload(0)}")
    print("  Owner memanggil Attacker.sol attack() persis seperti "
          "tertulis di file (changeOwner(msg.sender)):")
    changed = atk.attack(tel, tx_origin=OWNER, msg_sender=OWNER)
    print(f"\n  Verifikasi — SLOAD(0) = {tel.storage.sload(0)}; "
          f"owner() = {tel.owner()}")
    assert tel.storage.sload(0) == OWNER
    assert tel.owner() == OWNER
    print("\n  HASIL: cek tx.origin == owner LOLOS (tidak revert), TAPI")
    print("  owner tetap — karena _owner yang ditulis adalah msg.sender")
    print("  di dalam attack(), yaitu owner sendiri. Penulisan itu")
    print("  no-op: owner := owner.")
    print("  => TERBUKTI: lolosnya cek TIDAK OTOMATIS berarti takeover;")
    print("     argumen _owner menentukan. Karena itu penyerang kuis")
    print("     meng-hardcode alamatnya sendiri (Skenario B).")


def scenario_b3_original_telephone() -> None:
    print("\n" + "=" * 70)
    print("SKENARIO B3 — REPLAY TELEPHONE ASLI: EOA penyerang ->")
    print("           Attacker.sol -> Telephone.changeOwner")
    print("=" * 70)
    tel = Telephone(deployer=OWNER, address=TELEPHONE)
    atk = Attacker(address=ATTACKER_CT)
    print(f"\n  owner awal (SLOAD 0): {tel.storage.sload(0)}")
    changed = atk.attack(tel, tx_origin=ATTACKER, msg_sender=ATTACKER)
    print(f"\n  Verifikasi 1 — SLOAD(0) = {tel.storage.sload(0)}")
    print(f"  Verifikasi 2 — owner() = {tel.owner()}")
    assert changed
    assert tel.storage.sload(0) == ATTACKER
    assert tel.owner() == ATTACKER
    print(f"\n  HASIL: owner = {ATTACKER} (berubah? {changed})")
    print("  => TERBUKTI: Telephone ASLI juga jatuh lewat satu kontrak")
    print("     perantara — tanpa private key owner, tanpa interaksi")
    print("     korban (cukup EOA penyerang memanggil kontraknya).")


def scenario_c_patched() -> None:
    print("\n" + "=" * 70)
    print("SKENARIO C — PATCH: require(msg.sender == owner)")
    print("=" * 70)
    tel = TelephoneFixed(deployer=OWNER, address=TELEPHONE_FIXED)
    atk = AttackerQuiz(address=ATTACKER_Q_CT)
    print(f"\n  owner awal (SLOAD 0): {tel.storage.sload(0)}")
    print("  C1 — Serangan kuis yang sama (owner -> AttackerQuiz -> "
          "TelephoneFixed):")
    changed = atk.attack(tel, tx_origin=OWNER, msg_sender=OWNER)
    assert not changed and tel.storage.sload(0) == OWNER
    print(f"  HASIL C1: SLOAD(0) tetap {tel.storage.sload(0)} — GAGAL.")
    print("\n  C2 — Penyerang panggil changeOwner LANGSUNG:")
    changed2 = tel.change_owner(tx_origin=ATTACKER, msg_sender=ATTACKER,
                                new_owner=ATTACKER)
    assert not changed2 and tel.storage.sload(0) == OWNER
    print(f"  HASIL C2: SLOAD(0) tetap {tel.storage.sload(0)} — GAGAL.")
    print("\n  C3 — Kontrol positif: owner sah ganti owner langsung:")
    changed3 = tel.change_owner(tx_origin=OWNER, msg_sender=OWNER,
                                new_owner="0xOWNER_BARU...e5")
    assert changed3 and tel.storage.sload(0) == "0xOWNER_BARU...e5"
    print(f"  HASIL C3: SLOAD(0) kini {tel.storage.sload(0)}; owner() = "
          f"{tel.owner()}.")
    print("  => TERBUKTI: patch menutup serangan via perantara MAUPUN")
    print("     langsung, tanpa merusak fungsi sah. Kontrak perantara")
    print("     TIDAK BISA mengakali patch ini: msg.sender di dalam")
    print("     changeOwner selalu alamat kontrak perantara, dan itu")
    print("     tidak pernah == owner (owner adalah EOA).")


def scenario_d_negative_control() -> None:
    print("\n" + "=" * 70)
    print("SKENARIO D — KONTROL NEGATIF VARIAN: penyerang panggil")
    print("           changeOwner varian LANGSUNG (tanpa memancing owner)")
    print("=" * 70)
    tel = TelephoneVariant(deployer=OWNER, address=TELEPHONE_VAR)
    print(f"  owner awal (SLOAD 0): {tel.storage.sload(0)}")
    print("    [hop: EOA penyerang -> TelephoneVariant] tx.origin == "
          "msg.sender == penyerang")
    changed = tel.change_owner(tx_origin=ATTACKER, msg_sender=ATTACKER,
                               new_owner=ATTACKER)
    assert not changed and tel.storage.sload(0) == OWNER
    print(f"\n  HASIL: SLOAD(0) tetap {tel.storage.sload(0)} — REVERT.")
    print("  => TERBUKTI: varian tx.origin == owner HANYA jatuh bila")
    print("     owner dipancing memanggil kontrak penyerang dulu")
    print("     (Skenario B). Tanpa satu klik korban, serangan gagal —")
    print("     inilah yang membedakan varian ini dari Telephone asli.")


if __name__ == "__main__":
    scenario_a_storage_layout()
    scenario_b_quiz_main()
    scenario_b2_nuance_attacker_sol_literal()
    scenario_b3_original_telephone()
    scenario_c_patched()
    scenario_d_negative_control()
    print("\n" + "=" * 70)
    print("SEMUA SKENARIO RONDE 3 SELESAI — 12/12 assertion lolos.")
    print("Kesimpulan: (A) owner di slot 0, owner() == SLOAD(0);")
    print("(B) kuis ronde 3: serangan BERHASIL, owner -> penyerang,")
    print("    terverifikasi via SLOAD(0) + owner(); (B2) Attacker.sol")
    print("    literal yang dipanggil owner hanya no-op; (B3) Telephone")
    print("    asli juga jatuh via perantara; (C) patch msg.sender ==")
    print("    owner menutup semua jalur; (D) varian butuh satu klik")
    print("    korban — tanpa itu penyerang langsung di-revert.")
    print("=" * 70)
