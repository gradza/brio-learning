// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;
// Lab L22: Vault RENTAN (Ethernaut Reentrancy pola) — HANYA analisis file + simulasi Python, tidak di-deploy.
contract VaultVuln {
    mapping(address => uint256) public balances;
    function deposit() external payable { balances[msg.sender] += msg.value; }
    function withdraw() external {
        uint256 bal = balances[msg.sender];
        require(bal > 0);
        (bool ok, ) = msg.sender.call{value: bal}(""); // panggilan eksternal DULU
        require(ok);
        balances[msg.sender] = 0; // state diperbarui SETELAH -> reentrancy
    }
}
contract VaultFixed {
    mapping(address => uint256) public balances;
    bool private locked;
    modifier nonReentrant { require(!locked); locked = true; _; locked = false; }
    function deposit() external payable { balances[msg.sender] += msg.value; }
    function withdraw() external nonReentrant {
        uint256 bal = balances[msg.sender]; require(bal > 0);
        balances[msg.sender] = 0; // checks-effects-interactions: state dulu
        (bool ok, ) = msg.sender.call{value: bal}(""); require(ok);
    }
}
