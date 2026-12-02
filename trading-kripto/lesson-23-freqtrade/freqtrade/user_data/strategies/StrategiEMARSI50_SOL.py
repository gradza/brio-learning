"""L23 Putaran 3 RESMI (reviewId 48) — Strategi SOL/USDT 1h untuk Freqtrade ASLI.

BARU vs putaran 1 & 2 (strategi, pasangan, dan aturan BERBEDA):
- Putaran 1: BTC/USDT 4h, EMA 9/21.
- Putaran 2: SOL/USDT 1h, EMA 12/26 + RSI 14, exit RSI > 70, stoploss -4%.
- Putaran 3 (ini): SOL/USDT 1h, EMA 12/26 + RSI 14 + FILTER EMA 50,
  exit RSI > 75, stoploss -2%.

Aturan persis latihan resmi putaran 3:
- populate_indicators: RSI 14 dan EMA 50 (ditambah EMA 12 & EMA 26
  yang dipakai sinyal).
- populate_entry_trend: enter_long = 1 hanya saat EMA 12 memotong ke ATAS
  EMA 26 DAN harga (close) di atas EMA 50 DAN RSI < 65.
- populate_exit_trend: exit_long = 1 saat RSI > 75 ATAU EMA 12 memotong
  ke BAWAH EMA 26.
- stoploss -2% (class attribute; config backtest memakai nilai yang sama).
- Risiko per trade: stake 100 USDT x stoploss 2% = maks. rugi 2 USDT =
  0,2% dari wallet dry-run $1.000 — di bawah batas risiko 1% per trade
  (10 USDT) yang diminta latihan.
- minimal_roi {"0": 1.0} artinya ROI praktis dimatikan: exit HANYA lewat
  exit_trend atau stoploss, supaya hitungan "exit_trend vs stoploss"
  yang diminta latihan bersih (tidak tercampur exit ROI seperti di
  putaran 2, yang 1 tradenya keluar lewat ROI +5%).

Paper trading / dry-run saja: tanpa API key live, tanpa uang asli.
"""
from freqtrade.strategy import IStrategy
import talib.abstract as ta


class StrategiEMARSI50_SOL(IStrategy):
    INTERFACE_VERSION = 3

    minimal_roi = {"0": 1.0}  # ROI dimatikan — exit hanya exit_trend/stoploss
    stoploss = -0.02
    timeframe = "1h"
    process_only_new_candles = True
    startup_candle_count = 50
    can_short = False

    def populate_indicators(self, dataframe, metadata):
        dataframe["ema12"] = ta.EMA(dataframe, timeperiod=12)
        dataframe["ema26"] = ta.EMA(dataframe, timeperiod=26)
        dataframe["ema50"] = ta.EMA(dataframe, timeperiod=50)
        dataframe["rsi14"] = ta.RSI(dataframe, timeperiod=14)
        return dataframe

    def populate_entry_trend(self, dataframe, metadata):
        cross_up = (dataframe["ema12"] > dataframe["ema26"]) & (
            dataframe["ema12"].shift(1) <= dataframe["ema26"].shift(1)
        )
        dataframe.loc[
            (cross_up)
            & (dataframe["close"] > dataframe["ema50"])
            & (dataframe["rsi14"] < 65),
            "enter_long",
        ] = 1
        return dataframe

    def populate_exit_trend(self, dataframe, metadata):
        cross_down = (dataframe["ema12"] < dataframe["ema26"]) & (
            dataframe["ema12"].shift(1) >= dataframe["ema26"].shift(1)
        )
        dataframe.loc[(cross_down) | (dataframe["rsi14"] > 75), "exit_long"] = 1
        return dataframe
