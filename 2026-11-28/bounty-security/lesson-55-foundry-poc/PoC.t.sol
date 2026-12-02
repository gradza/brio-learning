// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";

// PoC Foundry (BS55): fork di-pin di nomor blok tertentu agar triager
// bisa menjalankan ulang dengan hasil yang sama. TIDAK menyentuh mainnet.
contract PoCTemplate is Test {
    uint256 constant FORK_BLOCK = 19_000_000; // contoh: pin di sini
    address constant TARGET = address([WALLET-REDACTED]);

    function setUp() public {
        vm.createSelectFork(vm.envString("RPC_URL"), FORK_BLOCK);
    }

    function testExploit() public {
        uint256 before = TARGET.balance;
        vm.startPrank(address(0xBEEF));
        // ... langkah exploit terhadap TARGET ...
        vm.stopPrank();
        uint256 afterBal = TARGET.balance;
        assertLt(afterBal, before, "exploit harus mengubah state target");
        emit log_named_uint("sebelum", before);
        emit log_named_uint("sesudah", afterBal);
    }
}
