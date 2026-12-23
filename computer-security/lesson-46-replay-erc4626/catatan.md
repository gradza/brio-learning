# 46 Replay, ERC4626, off-by-one
Signature harus mengikat nonce+chainId+alamat kontrak+deadline (EIP-712). Inflation attack deposit pertama+donasi membuat korban 0 share; mitigasi virtual shares/assets + deposit minimum. Uji batas nol/deadline inklusif. Simulasi aritmetika lokal, tanpa chain/mainnet.
