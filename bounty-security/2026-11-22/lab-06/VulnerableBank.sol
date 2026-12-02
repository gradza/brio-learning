// SPDX-License-Identifier: MIT
// ============================================================
// VulnerableBank.sol — KONTRAK RENTAN UNTUK LATIHAN AUDIT
// Bounty-Security Hari-1, Lesson 6 (Smart Contract & Web3)
// ============================================================
// PERINGATAN: kontrak ini SENGAJA rentan. Jangan deploy ke
// mainnet/testnet publik. Hanya untuk dibaca, diaudit, dan
// disimulasikan logikanya secara lokal (lihat simulate.py).
// solc/forge TIDAK tersedia di VM ini, jadi kontrak ini belum
// dikompilasi — audit di sini adalah audit MANUAL baris per
// baris atas source code-nya.
// ============================================================
pragma solidity ^0.8.20;

contract VulnerableBank {
    // --- STATE (storage, persisten antar transaksi) ---
    mapping(address => uint256) public balances; // saldo internal per alamat
    address public owner;                        // pemilik kontrak
    uint256 public totalDeposits;                // total yang pernah masuk

    // --- EVENTS ---
    event Deposit(address indexed user, uint256 amount);
    event Withdrawal(address indexed user, uint256 amount);
    event OwnerChanged(address indexed oldOwner, address indexed newOwner);

    // --- CONSTRUCTOR ---
    // msg.sender di sini = alamat yang men-deploy kontrak.
    constructor() {
        owner = msg.sender;
    }

    // --- MODIFIER ---
    modifier onlyOwner() {
        require(msg.sender == owner, "bukan owner");
        _;
    }

    // --- 1. DEPOSIT (aman, sebagai pembanding) ---
    // Checks -> Effects -> Interactions sudah benar di sini:
    // state di-update SEBELUM tidak ada interaksi eksternal sama sekali.
    function deposit() external payable {
        require(msg.value > 0, "deposit 0");
        balances[msg.sender] += msg.value; // EFFECT: catat dulu
        totalDeposits += msg.value;
        emit Deposit(msg.sender, msg.value);
    }

    // --- 2. WITHDRAW (RENTAN: REENTRANCY) ---
    // BUG-01 (Critical): urutan salah — INTERACTION dulu, EFFECT belakangan.
    // `call` menyerahkan kontrol ke penerima; kalau penerima adalah
    // kontrak jahat, receive()/fallback()-nya bisa memanggil withdraw()
    // lagi SEBELUM `balances[msg.sender] = 0` dieksekusi. Setiap
    // panggilan ulang masih membaca saldo lama (> 0) dan lolos require,
    // lalu mengirim lagi. Pola klasik ini persis contoh `Fund` di
    // Solidity docs (Security Considerations → Re-Entrancy).
    // Sengaja dipakai `balances[msg.sender] = 0` (bukan `-= amount`):
    // dengan `= 0` tiap panggilan ulang tetap valid di Solidity 0.8
    // (tanpa underflow), sehingga drain benar-benar terjadi di EVM.
    function withdraw() external {
        uint256 amount = balances[msg.sender];
        require(amount > 0, "saldo kosong"); // CHECK
        // INTERACTION (terlalu dini!): kirim ETH + serahkan kontrol
        (bool success, ) = payable(msg.sender).call{value: amount}("");
        require(success, "transfer gagal");
        // EFFECT (terlambat): baru NOL-kan saldo setelah uang keluar
        balances[msg.sender] = 0;
        emit Withdrawal(msg.sender, amount);
    }

    // --- 3. SETOWNER (RENTAN: MISSING ACCESS CONTROL) ---
    // BUG-02 (Critical): TIDAK ADA modifier onlyOwner, TIDAK ADA
    // require(msg.sender == owner). SIAPA PUN bisa memanggil ini
    // dan menjadi owner — persis pola Ethernaut Fallback, di mana
    // `receive()` mengubah `owner = msg.sender` tanpa otorisasi.
    // Setelah jadi owner, penyerang bisa memanggil withdrawAll().
    function setOwner(address newOwner) external {
        address oldOwner = owner;
        owner = newOwner;
        emit OwnerChanged(oldOwner, newOwner);
    }

    // --- 4. WITHDRAWALL (aman SENDIRI, berbahaya BERSAMA BUG-02) ---
    // Fungsi ini sendiri benar: dijaga onlyOwner. Tapi karena
    // setOwner() bocor, onlyOwner di sini tidak ada artinya —
    // penyerang tinggal jadi owner dulu lewat BUG-02.
    function withdrawAll() external onlyOwner {
        uint256 amount = address(this).balance;
        require(amount > 0, "bank kosong");
        (bool success, ) = payable(owner).call{value: amount}("");
        require(success, "transfer gagal");
        emit Withdrawal(owner, amount);
    }

    // --- 5. GETTER (view, tidak mengubah state) ---
    function getBalance() external view returns (uint256) {
        return address(this).balance;
    }
}

// ============================================================
// Kontrak penyerang (ilustrasi pola serangan, TIDAK dieksekusi):
// receive() external payable {
//     if (address(bank).balance >= 1 ether) {
//         bank.withdraw();   // <-- re-enter SEBELUM saldo di-nol-kan
//     }
// }
// ============================================================
