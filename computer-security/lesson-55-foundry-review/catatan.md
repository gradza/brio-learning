# id55 Foundry — ronde 2+3
- PoC valid: fork lokal -> exploit -> assert kuantitatif (saldo), bisa dijalankan ulang.
- JUJUR: forge/cast/solc tidak terinstal; Exploit.t.sol validasi struktur saja, logika reentrancy dibuktikan simulasi Python (1->11 ETH rentan, CEI aman).
- Kuis inti: "tidak revert" bukan bukti; assertEq saldo adalah bukti.
