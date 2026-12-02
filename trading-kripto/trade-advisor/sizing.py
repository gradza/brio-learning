#!/usr/bin/env python3
"""Position sizing for Brio Trade Advisor.

Inputs: account size (USD) + risk per trade (% of account, from CLI).
Outputs: risk in USD, position size in coins, notional in USD.

Rules (kurikulum Trading Kripto):
- risk per trade max 1% of account; default 0.25% (MK backtest max DD ~96R
  guidance — the same sizing the forward tests assume).
- size = risk_usd / |entry - sl| ; notional = size * entry.
- No leverage assumption here: notional is reported as-is; the trader decides
  leverage/margin on the exchange. Sizing is a recommendation, never an order.
"""


def position_size(account_usd, risk_pct, entry, sl):
    """Return {"risk_usd", "qty", "notional_usd", "risk_pct_entry"}.

    risk_pct is in percent (e.g. 0.25 means 0.25% of the account).
    Raises ValueError on invalid inputs.
    """
    if account_usd is None or account_usd <= 0:
        raise ValueError("account_usd harus > 0 (pakai --account-usd)")
    if risk_pct is None or risk_pct <= 0 or risk_pct > 1.0:
        raise ValueError("risk_pct harus 0 < x <= 1.0 (%% akun per trade, "
                         "maks kurikulum 1%%)")
    risk = abs(entry - sl)
    if risk <= 0:
        raise ValueError("risk (entry-SL) harus > 0")
    risk_usd = account_usd * risk_pct / 100.0
    qty = risk_usd / risk
    return {"risk_usd": round(risk_usd, 2),
            "qty": qty,
            "notional_usd": round(qty * entry, 2),
            "risk_pct_entry": round(risk / entry * 100, 3)}
