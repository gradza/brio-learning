// SPDX-License-Identifier: MIT
// ============================================================
// Telephone.sol — Ethernaut Level 4 (Telephone), REPRODUKSI
// Bounty-Security Hari-1, Lesson 6 Ronde 2 (Smart Contract & Web3)
// ============================================================
// KODE ASLI (OpenZeppelin Ethernaut, level author Kyle Riley):
//   pragma solidity ^0.6.0;
//   contract Telephone {
//     address public owner;
//     constructor() public { owner = msg.sender; }
//     function changeOwner(address _owner) public {
//       if (tx.origin != msg.sender) { owner = _owner; }
//     }
//   }
// Di sini ditulis ulang dengan pragma ^0.8.20 (semantik
// tx.origin / msg.sender sama) agar konsisten dengan lab-06.
//
// CATATAN KEJUJURAN TENTANG BRIEF: brief ronde 2 ini menulis
// "changeOwner dengan cek tx.origin == owner". Itu BUKAN kode
// asli Ethernaut Telephone — cek aslinya adalah
// `tx.origin != msg.sender` (ketidaksamaan, bukan perbandingan
// dengan owner). Bentuk `require(tx.origin == owner)` adalah
// varian lain dari pola yang sama dan dipakai di KUis ronde 2
// ini (kontrak Vault) — dimodelkan di simulate_telephone.py
// Skenario D. Kedua bentuk GAGAL karena akar yang sama:
// tx.origin adalah penanda tangan awal transaksi dan TIDAK
// BERUBAH di sepanjang rantai call, sehingga kontrak perantara
// bisa "meminjam" identitas owner.
//
// PERINGATAN: kontrak latihan saja. Jangan deploy ke
// mainnet/testnet publik. solc/forge TIDAK tersedia di VM ini
// (dicek 2026-11-22: `which forge solc` kosong), jadi kontrak
// ini BELUM dikompilasi dan BELUM dieksekusi di EVM — buktinya
// adalah simulasi Python atas logika yang sama persis
// (simulate_telephone.py).
// ============================================================
pragma solidity ^0.8.20;

contract Telephone {
    address public owner;

    constructor() {
        owner = msg.sender;
    }

    // RENTAN: memakai tx.origin untuk otorisasi.
    // - Panggilan LANGSUNG oleh EOA: tx.origin == msg.sender
    //   -> kondisi false -> owner TIDAK berubah.
    // - Panggilan VIA KONTRAK PERANTARA: tx.origin tetap EOA
    //   penanda tangan, msg.sender = alamat kontrak perantara
    //   -> tx.origin != msg.sender -> kondisi true -> owner
    //   berubah ke alamat ARBITRER yang dilewatkan sebagai
    //   parameter _owner, tanpa satu pun cek terhadap owner lama.
    function changeOwner(address _owner) public {
        if (tx.origin != msg.sender) {
            owner = _owner;
        }
    }
}
