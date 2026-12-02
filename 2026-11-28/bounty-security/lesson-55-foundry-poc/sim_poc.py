"""Simulasi determinisme PoC (BS55): jalankan 'exploit' 2x pada state
yang di-pin (fork block tetap) -> hasil harus identik.
Jalankan: python3 sim_poc.py"""
def run_poc(pinned_block):
    state = {"target_balance": 1000, "block": pinned_block}
    before = state["target_balance"]
    state["target_balance"] -= 250  # langkah exploit (deterministik)
    after = state["target_balance"]
    assert after < before
    return before, after

if __name__ == "__main__":
    r1 = run_poc(19_000_000)
    r2 = run_poc(19_000_000)
    print("Run 1:", r1, "| Run 2:", r2)
    assert r1 == r2, "hasil harus konsisten antar run"
    print("OK: PoC deterministik — blok di-pin, assert sebelum/sesudah ada,")
    print("    perintah lengkap: forge test --fork-url $RPC_URL --fork-block-number 19000000 -vvv")
