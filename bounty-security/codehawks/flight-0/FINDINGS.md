# Flight 0 — Findings (format CodeHawks, PRAKTIK OFFLINE — tidak disubmit)

**Repo:** Puppy Raffle #2 (`src/PuppyRaffle.sol`, 143 nSLOC, solc 0.7.6) + PasswordStore #1 (`src/PasswordStore.sol`, 20 nSLOC, solc 0.8.18)
**PoC:** `puppy-raffle/test/PoC.t.sol` (3 test) dan `passwordstore/test/PoC.t.sol` (2 test) — semua hijau di forge 1.10.1.
**Jalankan:** `forge test --match-contract PoCPuppyRaffle -vv` / `forge test --match-contract PoCPasswordStore -vv`

---

## F-PR-01 — [H] Reentrancy in `refund()` allows draining the entire raffle balance

**Severity:** High (likelihood: High — any player can do it with 1 ticket; impact: High — all funds stolen)
**File:** `src/PuppyRaffle.sol` — `refund()` (L121–130)

### Summary
`refund()` sends the entrance fee to the caller via `Address.sendValue` (a low-level `call` forwarding all gas) **before** clearing the player's slot in `players`. A malicious player contract re-enters `refund()` from its `receive()` and is paid again and again until the raffle is empty.

### Vulnerability Details
1. Attacker enters the raffle with 1 ticket (1 ETH).
2. Attacker calls `refund(attackerIndex)`.
3. `refund` checks `players[index] == msg.sender` (true), then `payable(msg.sender).sendValue(entranceFee)` — this invokes the attacker's `receive()`.
4. Inside `receive()`, the attacker calls `refund(attackerIndex)` again. `players[index]` is still the attacker (the assignment `players[playerIndex] = address(0)` happens only after `sendValue` returns), so all `require` checks pass again and another 1 ETH is sent.
5. This repeats until the contract balance is 0.

This violates invariant 2 (one refund of exactly 1× entranceFee per player).

### PoC
`test/PoC.t.sol::testPoCRefundReentrancyDrainsRaffle` — `forge test --mt testPoCRefundReentrancyDrainsRaffle -vv`
- Setup: 4 honest players × 1 ETH + attacker × 1 ETH = 5 ETH in the contract.
- Result: attacker receives 5 ETH (only entitled to 1 ETH), raffle balance = 0, `players[attackerIndex] == address(0)` only after the drain.

### Impact
Any player can steal every other player's entrance fees plus any accumulated balance. In the PoC, 4 ETH of honest players' funds are stolen with a single 1 ETH ticket. The raffle's core promise (refunds + prize pool) is destroyed.

### Tools Used
Manual review & Foundry.

### Recommendations
Follow Checks-Effects-Interactions: clear the player's slot **before** sending ETH, and/or add a `nonReentrant` guard:
```solidity
function refund(uint256 playerIndex) public nonReentrant {
    address playerAddress = players[playerIndex];
    require(playerAddress == msg.sender, "PuppyRaffle: Only the player can refund");
    require(playerAddress != address(0), "PuppyRaffle: Player already refunded, or is not active");
    players[playerIndex] = address(0);          // effect FIRST
    payable(msg.sender).sendValue(entranceFee); // interaction LAST
    emit RaffleRefunded(playerAddress);
}
```

---

## F-PR-02 — [M] `selectWinner()` randomness is fully predictable, attacker wins on demand

**Severity:** Medium (likelihood: High — all inputs are public before the call; impact: Medium — one round's 80% prize + NFT, not a full drain)
**File:** `src/PuppyRaffle.sol` — `selectWinner()` (L148–150)

### Summary
The winner index is `uint256(keccak256(abi.encodePacked(msg.sender, block.timestamp, block.difficulty))) % players.length`. All three inputs are known to the caller before the transaction is sent, so an attacker can simulate the outcome off-chain and only call `selectWinner()` at a timestamp where they win.

### Vulnerability Details
1. Attacker enters the raffle (any index).
2. Off-chain, the attacker computes `keccak256(abi.encodePacked(attacker, t, block.difficulty)) % players.length` for upcoming timestamps `t` (difficulty is public and changes slowly; timestamp is chosen by the caller within the allowed window).
3. The attacker waits and calls `selectWinner()` exactly at a timestamp where the computed index is their own.
4. The attacker wins the 80% prize pool and the puppy NFT deterministically — no luck involved.

This violates invariant 3 (winner is random and cannot be chosen by the caller).

### PoC
`test/PoC.t.sol::testPoCSelectWinnerRandomnessIsPredictable` — `forge test --mt testPoCSelectWinnerRandomnessIsPredictable -vv`
- The test scans timestamps after the raffle duration until the formula yields the attacker's index, warps there, and calls `selectWinner()` as the attacker.
- Result: `previousWinner == playerFour` (the attacker), attacker receives exactly 80% of 4 ETH (3.2 ETH) + 1 NFT. Win is deterministic, not luck.

### Impact
A raffle participant can guarantee winning the prize pool and the NFT, defeating the entire purpose of a raffle. Every round is winnable on demand by any participant willing to simulate a few timestamps.

### Tools Used
Manual review & Foundry.

### Recommendations
Use a verifiable randomness source (e.g. Chainlink VRF) instead of on-chain variables, or commit–reveal the winner selection. At minimum, never derive randomness from `msg.sender`, `block.timestamp`, or `block.difficulty` alone.

---

## F-PR-03 — [M] `withdrawFees()` is permanently bricked by a forced 1-wei donation

**Severity:** Medium (likelihood: Medium — requires a forced ETH transfer, trivial via `selfdestruct`; impact: Medium — all protocol fees locked forever)
**File:** `src/PuppyRaffle.sol` — `withdrawFees()` (L185–191)

### Summary
`withdrawFees()` requires `address(this).balance == uint256(totalFees)` exactly. Anyone can force-send ETH into the contract (e.g. via `selfdestruct`, which bypasses the lack of a `receive()` function), making the balance permanently exceed `totalFees` by that amount. The equality can then never hold again, so fees can never be withdrawn.

### Vulnerability Details
1. After a round, `totalFees` = 0.8 ETH and the contract balance = 0.8 ETH — `withdrawFees()` would succeed.
2. Attacker deploys a contract holding 1 wei and calls `selfdestruct(payable(raffle))`. The raffle balance becomes 0.8 ETH + 1 wei.
3. `withdrawFees()` now reverts with `"PuppyRaffle: There are currently players active!"` forever: there is no function that can remove the extra wei, and every subsequent round only increases both sides unequally (balance stays `totalFees + 1 wei`).

This violates invariant 4 (fees are withdrawable when no players are active).

### PoC
`test/PoC.t.sol::testPoCWithdrawFeesBrickedByOneWei` — `forge test --mt testPoCWithdrawFeesBrickedByOneWei -vv`
- After `selectWinner()`: `totalFees` = 0.8 ETH, balance = 0.8 ETH.
- 1 wei forced in via `ForceFeeder.feed()` (`selfdestruct`); balance = 0.8 ETH + 1 wei.
- Result: `withdrawFees()` reverts; `feeAddress` balance stays 0; `totalFees` stays 0.8 ETH — permanently locked.

### Impact
The protocol owner's entire fee revenue (20% of every round) becomes permanently unwithdrawable, for a griefing cost of 1 wei + gas. A competitor or disgruntled player can inflict this on the first round.

### Tools Used
Manual review & Foundry.

### Recommendations
Do not require exact balance equality. Track fees accounting-side and withdraw only the recorded amount:
```solidity
function withdrawFees() external {
    uint256 feesToWithdraw = totalFees;
    require(feesToWithdraw > 0, "PuppyRaffle: No fees to withdraw");
    totalFees = 0;
    (bool success,) = feeAddress.call{value: feesToWithdraw}("");
    require(success, "PuppyRaffle: Failed to withdraw fees");
}
```
(Also add a `receive()`/guard if the contract should reject plain ETH transfers, but do not rely on that — `selfdestruct` can still force ETH in.)

---

## F-PS-01 — [H] `setPassword()` has no access control — anyone can overwrite the owner's password

**Severity:** High (likelihood: High — one public call, no funds needed; impact: High — the contract's only integrity guarantee is void)
**File:** `src/PasswordStore.sol` — `setPassword()` (L25–28)

### Summary
The docstring says *"This function allows only the owner to set a new password"* and the README says *"Only the owner may set and retrieve their password"*, but `setPassword()` never checks `msg.sender`. Anyone can call it and replace the owner's password with a value of their choosing.

### Vulnerability Details
1. Owner sets password `"myNewPassword"`.
2. Attacker (any address) calls `setPassword("pwned-by-attacker")` — no revert, no role check.
3. Owner calls `getPassword()` and receives the attacker's value. The owner can no longer store a password that stays theirs: the attacker can re-overwrite after every owner update (and front-run the owner's `setPassword`).

This violates invariant 1 (only the owner can change `s_password`).

### PoC
`test/PoC.t.sol::testPoCNonOwnerCanOverwritePassword` — `forge test --mt testPoCNonOwnerCanOverwritePassword -vv`
- Result: after the attacker's call, `getPassword()` (as owner) returns `"pwned-by-attacker"`.

### Impact
Complete loss of integrity for the contract's sole function. The stored password is attacker-controlled; any downstream system trusting this password is compromised. Note the asymmetry: `getPassword()` *does* check ownership, so the write path is strictly less protected than the read path.

### Tools Used
Manual review & Foundry.

### Recommendations
Mirror the `getPassword()` check in `setPassword()`:
```solidity
function setPassword(string memory newPassword) external {
    if (msg.sender != s_owner) {
        revert PasswordStore__NotOwner();
    }
    s_password = newPassword;
    emit SetNetPassword();
}
```

---

## F-PS-02 — [H] `private` password is readable by anyone from on-chain storage

**Severity:** High (likelihood: High — one RPC call, no funds or privileges needed; impact: High — total loss of the confidentiality the contract exists to provide)
**File:** `src/PasswordStore.sol` — `string private s_password` (L16, slot 1)

### Summary
`private` only hides a variable from other contracts — it does not hide it from the world. Every storage slot is public on Ethereum. The password sits in plaintext in slot 1 and anyone can read it with `eth_getStorageAt` without ever calling `getPassword()`.

### Vulnerability Details
1. Owner sets password `"myNewPassword"`.
2. Anyone queries storage slot 1 of the contract (`eth_getStorageAt`). Short strings (<32 bytes) are stored inline: the last byte holds `length * 2`, the leading bytes hold the characters.
3. The password is recovered in full. The `PasswordStore__NotOwner` check in `getPassword()` is bypassed entirely because the read never goes through the contract.

This violates invariant 2 (nobody except the owner can read `s_password`) and the README's core promise: *"Others should not be able to access the password."*

### PoC
`test/PoC.t.sol::testPoCPasswordReadableFromStorageByAnyone` — `forge test --mt testPoCPasswordReadableFromStorageByAnyone -vv`
- `vm.load` (the Foundry equivalent of `eth_getStorageAt`) reads slot 1, decodes the inline short string, and returns `"myNewPassword"` — while the test also asserts the official path still reverts for a non-owner.
- Result: log `Password leaked from storage slot 1: myNewPassword`.

### Impact
Total confidentiality failure. The password is public the moment it is set. Anyone — including the attacker from F-PS-01 — can read every password the owner ever stores, retroactively and without leaving any on-chain trace of having done so.

### Tools Used
Manual review & Foundry.

### Recommendations
Never store a secret in plaintext on-chain. Store only a hash (`keccak256`) for verification, or encrypt the password off-chain and store only ciphertext whose key never touches the chain. If the contract must hold a secret, it cannot be on a public blockchain as-is — this is an architectural limitation, not a patchable line.
