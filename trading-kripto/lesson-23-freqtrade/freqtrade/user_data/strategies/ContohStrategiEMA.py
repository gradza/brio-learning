"""Strategi contoh dari materi L23 — EMA 9/21, persis seperti codeExample pelajaran.

class ContohStrategi(IStrategy):
    minimal_roi = {"0": 0.05}
    stoploss = -0.10
    populate_entry_trend: enter_long = 1 saat EMA 9 > EMA 21
    populate_exit_trend: exit_long = 1 saat EMA 9 < EMA 21
"""
from freqtrade.strategy import IStrategy
import talib.abstract as ta


class ContohStrategiEMA(IStrategy):
    INTERFACE_VERSION = 3

    minimal_roi = {"0": 0.05}
    stoploss = -0.10
    timeframe = "4h"
    process_only_new_candles = True
    startup_candle_count = 30
    can_short = False

    def populate_indicators(self, dataframe, metadata):
        dataframe["ema9"] = ta.EMA(dataframe, timeperiod=9)
        dataframe["ema21"] = ta.EMA(dataframe, timeperiod=21)
        return dataframe

    def populate_entry_trend(self, dataframe, metadata):
        dataframe.loc[(dataframe["ema9"] > dataframe["ema21"]), "enter_long"] = 1
        return dataframe

    def populate_exit_trend(self, dataframe, metadata):
        dataframe.loc[(dataframe["ema9"] < dataframe["ema21"]), "exit_long"] = 1
        return dataframe
