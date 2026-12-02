"""L63 — Testnet & paper trading: kode ccxt sandbox + kill-switch.
TIDAK ada API key live, TIDAK ada order uang asli.
Jalankan dengan venv: ./venv/bin/python L63-testnet-ccxt.py
Harapan jujur dari VM ini: Binance/Bybit geo-blocked -> sandbox fetch_balance
akan gagal koneksi; itu HASIL uji yang dicatat, bukan kegagalan belajar.
"""
import ccxt

DAILY_LOSS_LIMIT_R = 2.0   # kill-switch: berhenti bila loss harian >= 2R
RISK_PER_TRADE_PCT = 1.0   # 1% ekuitas per trade

class KillSwitch:
    """Kill-switch loss harian. Satu-satunya state yang penting."""
    def __init__(self, limit_r=DAILY_LOSS_LIMIT_R):
        self.limit_r = limit_r
        self.daily_pnl_r = 0.0
        self.tripped = False

    def register_close(self, outcome_r: float):
        self.daily_pnl_r += outcome_r
        if self.daily_pnl_r <= -self.limit_r:
            self.tripped = True
        return self.tripped

    def may_trade(self) -> bool:
        return not self.tripped

def position_size(equity_usdt: float, entry: float, sl: float) -> float:
    """Ukuran posisi dari risiko: risk $ = equity * 1%; qty = risk$ / |entry-sl|."""
    risk_usd = equity_usdt * RISK_PER_TRADE_PCT / 100.0
    dist = abs(entry - sl)
    assert dist > 0, "SL tidak boleh sama dengan entry"
    return risk_usd / dist

def make_testnet_exchange():
    """Binance TESTNET via ccxt sandbox. API key testnet diisi dari env
    (TIDAK disimpan di file ini). Tanpa key pun fetch_balance akan
    membuktikan apakah endpoint testnet bisa dijangkau dari VM ini."""
    ex = ccxt.binance({
        "apiKey": "",
        "secret": "",
        "enableRateLimit": True,
        "options": {"defaultType": "future"},
    })
    ex.set_sandbox_mode(True)
    return ex

if __name__ == "__main__":
    # --- Uji unit kill-switch (tanpa jaringan) ---
    ks = KillSwitch()
    assert ks.may_trade() is True
    assert ks.register_close(-1.0) is False   # -1R: masih boleh
    assert ks.register_close(-1.0) is True    # -2R: TRIP
    assert ks.may_trade() is False
    print("Kill-switch OK: trip tepat di -2R harian")

    # --- Uji unit position sizing ---
    q = position_size(10_000, 100_000, 99_000)  # risk $100, jarak $1000
    assert abs(q - 0.1) < 1e-9, q
    print(f"Position size OK: equity $10.000, entry 100000, SL 99000 -> qty {q} BTC")

    # --- Uji jaringan: sandbox testnet (diharapkan GAGAL geo-block dari VM) ---
    ex = make_testnet_exchange()
    print("Sandbox mode:", ex.urls.get("test", {}))
    try:
        bal = ex.fetch_balance()
        print("fetch_balance BERHASIL (tidak terduga dari VM):", bal.get("total"))
    except Exception as e:
        print(f"fetch_balance GAGAL dari VM ini (dicatat jujur): {type(e).__name__}: {str(e)[:200]}")
    try:
        t = ex.fetch_ticker("BTC/USDT")
        print("fetch_ticker:", t.get("last"))
    except Exception as e:
        print(f"fetch_ticker GAGAL: {type(e).__name__}: {str(e)[:200]}")
