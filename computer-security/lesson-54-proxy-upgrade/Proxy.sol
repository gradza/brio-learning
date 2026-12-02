// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

// Contoh minimal proxy (BS54): implementation dipanggil via delegatecall.
// BAHAYA: initialize() tanpa pelindung bisa dipanggil siapa pun.
contract Implementation {
    address public owner;
    bool public initialized;
    function initialize() external {
        require(!initialized, "sudah diinisialisasi");
        owner = msg.sender;
        initialized = true;
    }
    function setOwner(address o) external {
        require(msg.sender == owner, "bukan owner");
        owner = o;
    }
}

contract Proxy {
    address public implementation;
    constructor(address _impl) { implementation = _impl; }
    fallback() external payable {
        (bool ok, ) = implementation.delegatecall(msg.data);
        require(ok, "delegatecall gagal");
    }
}
