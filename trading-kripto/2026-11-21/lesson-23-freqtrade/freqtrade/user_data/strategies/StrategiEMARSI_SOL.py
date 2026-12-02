"""L23 Putaran 2 RESMI (reviewId 45) — Strategi SOL/USDT 1h untuk Freqtrade ASLI.

Salinan strategi contoh Freqtrade (ContohStrategiEMA) yang dimodifikasi
sesuai latihan resmi putaran 2:
- populate_indicators: EMA 12, EMA 26, RSI 14.
- populate_entry_trend: enter_long = 1 hanya saat EMA 12 memotong ke ATAS
  EMA 26 DAN RSI < 65.
- populate_exit_trend: exit_long = 1 saat EMA 12 memotong ke BAWAH EMA 26
  ATAU RSI > 70.
- stoploss default -4% (class attribute); perbandingan -8% dilakukan lewat
  config backtest kedua (config meng-override stoploss strategi).
- Dry-run wallet virtual $1.000 (di config), stake 100 USDT/trade.

Paper trading / dry-run saja: tanpa API key live, tanpa uang asli.
"""
from freqtrade.strategy import IStrategy
import talib.abstract as ta


class StrategiEMARSI_SOL(IStrategy):
    INTERFACE_VERSION = 3

    minimal_roi = {"0": 0.05}
    stoploss = -0.04
    timeframe = "1h"
    process_only_new_candles = True
    startup_candle_count = 30
    can_short = False

    def populate_indicators(self, dataframe, metadata):
        dataframe["ema12"] = ta.EMA(dataframe, timeperiod=12)
        dataframe["ema26"] = ta.EMA(dataframe, timeperiod=26)
        dataframe["rsi14"] = ta.RSI(dataframe, timeperiod=14)
        return dataframe

    def populate_entry_trend(self, dataframe, metadata):
        cross_up = (dataframe["ema12"] > dataframe["ema26"]) & (
            dataframe["ema12"].shift(1) <= dataframe["ema26"].shift(1)
        )
        dataframe.loc[(cross_up) & (dataframe["rsi14"] < 65), "enter_long"] = 1
        return dataframe

    def populate_exit_trend(self, dataframe, metadata):
        cross_down = (dataframe["ema12"] < dataframe["ema26"]) & (
            dataframe["ema12"].shift(1) >= dataframe["ema26"].shift(1)
        )
        dataframe.loc[(cross_down) | (dataframe["rsi14"] > 70), "exit_long"] = 1
        return dataframe
