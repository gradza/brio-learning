# Study of the Design of MK Test #2 — 7 Variants (T2-1 to T2-4b)

**Study date:** Friday 27 Nov 2026, 08:00 WIB (cron `mtf-4h-study`)
**Instruction:** Melatix 27 Nov 00:04 WIB + corrections/additions 00:14, 00:19, 00:55, 01:00, 01:07, 01:11 WIB
**Status:** STUDY ONLY — implementation + new crons await Melatix's decision on the results of this study.
No scanner, ledger, or cron was changed in this study.

**Reference test #1 (final evaluation 26 Nov 2026 22:00 WIB, fresh from the final ledger):**

| Variant | Closed | Win rate | Avg R (±SE, 95% CI) | Total R | PF | MDD |
|---|---|---|---|---|---|---|
| #1 Baseline EMA21, baseline SL | 157 | 39,5% | +0,185 (±0,117, [−0,045, +0,415]) | +29,00 | 1,305 | 16,0R |
| #2 MTF-1H-EMA50 | 120 | 40,8% | +0,225 (±0,135, [−0,040, +0,490]) | +27,00 | 1,380 | 12,0R |
| #3 SL 0.5ATR | 140 | 37,1% | +0,114 (±0,123, [−0,127, +0,355]) | +16,00 | 1,182 | 13,0R |
| #4 MTF + SL 0.5ATR | 101 | 38,6% | +0,158 (±0,146, [−0,128, +0,445]) | +16,00 | 1,258 | 14,0R |

All 95% CIs include 0 — no edge is proven. Test #1 has STOPPED; test #2 tests new
factors (4H MTF, 1H entry, SL buffer, top-200-USDT universe), NOT a repeat of test #1.

**Supporting backtest for this study** (new, run on the morning of 27 Nov 2026 — script
`kajian_test2_backtest.py`, results `kajian_test2_results.json`, in this folder):
Jan–Oct 2025, 15 symbols, the same Binance UM klines, top-3/bottom-3 screening +
qv > $5M, vol=mult + avoid=on, TP1 2R, 48-hour timeout. Consistency check: BASE 3.845
trades/+0,162R, MTF-1H 2.424/+0,177R, MTF-4H 2.063/+0,159R — all three MATCH the
reference report exactly. All backtest figures below come from this run, unless
stated otherwise.

---

## 1. Executive summary — the recommended design

### 1.1 Seven variants (all top-200-USDT, USDT volume, TP 2R, 48-hour timeout)

| Variant | Entry | Filter | SL | Cron | Duration |
|---|---|---|---|---|---|
| **T2-1** MK 15M ORIGINAL baseline (control) | 15M, EMA 21 | — | baseline, **without buffer** | every 15 min | 3 days |
| **T2-1b** MK 15M + SL buffer | 15M, EMA 21 | — | baseline + **0,25%** buffer, TP 2R from the new SL | every 15 min | 3 days |
| **T2-2a** MK-MTF 1H + buffer **(v2, revised 27 Nov — formerly 4H)** | 15M, EMA 21 | 1H close vs **EMA 50 1H** in the same direction | baseline + 0,25% buffer, TP 2R from the new SL | every 15 min | 3 days (v2 starts 27 Nov ~23:00 WIB) |
| **T2-2b** MK-MTF 1H+4H + buffer | 15M, EMA 21 | 1H close vs **EMA 50 1H** AND 4H close vs **EMA 50 4H**, both in the same direction | baseline + 0,25% buffer, TP 2R from the new SL | every 15 min | 3 days |
| **T2-3** MK 1H + buffer | **1H, EMA 21** | — | 1H baseline + 0,25% buffer, TP 2R from the new SL | every 1 hour | 5 days min, extendable to 10 days |
| **T2-4a** MK 1H + MTF 4H + buffer | 1H, EMA 21 | 4H close vs **EMA 50 4H** in the same direction | 1H baseline + 0,25% buffer, TP 2R from the new SL | every 1 hour | 5 days min, extendable to 10 days |
| **T2-4b** MK 1H + HTF 4H+1D + buffer | 1H, EMA 21 | 4H close vs **EMA 50 4H** AND 1D close vs **EMA 50 1D**, both in the same direction | 1H baseline + 0,25% buffer, TP 2R from the new SL | every 1 hour | 5 days min, extendable to 10 days |

**15M/1H entry rules** (the same in all variants, only the TF differs): close above/below
the entry-TF EMA 21; body ≥ 60% of range; trade-side wick ≤ 20% of range; volume ≥ 1,5x
the previous candle; avoid-filter ON (range > 2× ATR(14) of the entry TF OR price > 3% from
EMA 21 → reject). Limit entry at the signal candle's close.
**Baseline SL:** LONG = max(entry candle low, entry-TF EMA 21); SHORT = min(entry candle
high, entry-TF EMA 21). R = |entry − SL|.
**Buffered SL (all variants except T2-1):** LONG SL = baseline SL × (1 − 0,25%);
SHORT SL = baseline SL × (1 + 0,25%). If the baseline SL is the EMA 21, the buffer is applied
to that EMA 21 level. **TP = entry ± 2R from the NEW, already-buffered SL** (TP moves
further away — decision §8, TP definition (i)).
**Screening (all variants):** top-200-USDT universe (fixed list, §2) → top-15 daily gainers
(long) / bottom-15 daily losers (short) → no $5M floor (top-200 replaces it,
§2). One open position per symbol per variant.
**Fill expiry:** 15M group = 1 hour (4 candles); 1H group = 4 hours (4 1H candles) — §3.4.
**Risk + cap:** 0,5% per trade, max-open cap of 10 positions per variant — §7.
**Trading Method Test Space:** 7 new ids (ids 8–14; ids 1–7 already used: 1=#1, 2=#2,
3=#3, 4=#4, 5=exit variant B, 6–7=own-method v1/v2).

### 1.2 Key decisions of the study (details + figures in §2–§8)

1. **EMA: keep the period numbers** (EMA 21 entry, EMA 50 all filters) — standard
   practice + faithful to the MK method. Time-scaled EMAs (EMA 5–6 on 1H, EMA 12–13 on 4H,
   EMA 8 on 1D) were already computed and did NOT improve results (§3).
2. **SL buffer 0,25% + TP(i)** — curriculum standard (lesson 13/11/19), an a-priori
   choice (not the ex-post maximum value). TP(ii) rejected: its expectancy is the same as without
   buffer (§8).
3. **Top-200-USDT fixed-list universe** at the start of the test; USDT volume = volCcy24h × last
   (the volCcyQuote24h field does NOT EXIST on OKX — verified live on the morning of 27 Nov); $5M floor
   NO LONGER used (§2).
4. **Risk 0,5%, cap 10.** Risk 1% REJECTED: chronological MDD 35–48R → 35–48% of equity,
   violating the MDD% < ~20–25% requirement. Cap 10 → max heat 5% (§7).
5. **15M group 3 days (27–30 Nov, evaluation 30 Nov 22:00 WIB)** — sufficient sample
   (~95–120 closed/variant). **1H group 5 days minimum (27 Nov–2 Dec) + extension
   to 10 days (to 7 Dec)** — 5 days only gives ~35–41 closed, CI ±0,46R;
   explicit extension criteria in §6 (§5–§6).
6. **Honest prior for the 4H/1D filters: the backtest gives NO support.** The 4H filter
   discards trades whose average is THE SAME OR BETTER than the ones it keeps (§4).
   Variants 2a/2b/4a/4b are still tested because the signal engine is shared (marginal cost
   ~zero) and the paired design isolates the filter effect — but the correct
   expectation is "test a hypothesis, not hunt for an edge".

---

## 2. Point 1 — USDT volume + top-200 universe

### 2.1 USDT volume implementation (decided)

- **Formula: 24h USDT volume = `volCcy24h` × `last`** from OKX `/market/tickers`
  (`instType=SWAP`).
- **Live verification 27 Nov 2026 ~08:10 WIB:** 557 USDT-SWAP tickers; the
  `volCcyQuote24h` field **DOES NOT EXIST** (BTC-USDT-SWAP field list: askPx, askSz, bidPx,
  bidSz, high24h, instId, instType, last, lastSz, low24h, open24h, sodUtc0, sodUtc8,
  ts, vol24h, volCcy24h). So the multiplication fallback is the only way — the same
  as used in the 26 Nov 22:00 WIB evaluation. At check time: BTC volCcy24h 67.823,9 ×
  last $60.691,2 ≈ **$4,12 billion USDT/24h**; ETH 2.046.895,9 × $1.701,6 ≈
  **$3,48 billion USDT/24h**.
- **Universe: FIXED LIST, set once at the start of the test** (snapshot of the
  top-200 ranking from `/market/tickers` when the test starts, recorded with timestamp +
  the list of 200 symbols). Reasons: (a) all seven variants compare apples-to-apples
  on the SAME universe every run; (b) the rank-200 boundary is very thin — at the
  26 Nov evaluation, rank 200 (BONK) $1,57M vs rank 201 (MINA) $1,53M, a difference of only
  ~2,6% — dynamic per-run ranking would make coins around ranks ~180–220 move in and out of the
  universe and contaminate the comparison between variants; (c) it removes the test
  #1 caveat (rank measured at evaluation, not at signal time). Accepted trade-off:
  the list can go stale if a coin's volume collapses mid-test (still
  eligible) or a new coin explodes (still excluded) — acceptable for a
  3–5 day test; recorded as a caveat.
- **$5M floor: NO LONGER used — top-200 REPLACES IT.** Reasons: (a) rank 200
  alone is only $1,57M/24h — applying both gates at once would shrink the effective
  universe to ~120–150 coins and revive exactly the confusion this is meant to
  fix; (b) test #1 data shows the positive top-200 group INCLUDES sub-$5M coins
  (BONK rank 200: 2 closed, +4R in #2; CC rank 184, CFX rank 193 also
  positive) — cutting them discards signals proven to contribute;
  (c) top-200-USDT itself is already a tighter and more correct liquidity proxy
  than the $5M floor. Daily screening (top-15 gainers/losers) still applies
  INSIDE the top-200, as in test #1.
- **BTC/ETH are in the universe** (ranks 1–2 by USDT volume). Test #1: 0 BTC/ETH positions in
  all four ledgers because of the volCcy24h vs $5M bug. The 15-symbol backtest actually includes
  BTC (137 trades) and ETH (100 trades) — test #2 fixes this test #1 vs backtest universe
  mismatch.

### 2.2 Impact of coins entering/leaving vs test #1

- Test #1 (all 4 variants): 518 closed — **439 top-200-USDT (84,7%) vs 79
  non-top-200 (15,3%)**. The non-top-200 group was consistently negative in all four
  variants (avg −0,125 to −0,400R; total −19R: #1 −6R, #2 −6R, #3 −3R, #4 −4R),
  while all net total R came from the top-200. Test #2 discards ~15%
  of losing trades — mechanically raising expected avg R, BUT this is
  not a "new edge": it is the same universe selection already visible in test #1.
- **The backtest does NOT need to be rerun with the USDT universe:** the backtest universe (15
  liquid symbols: BTC, ETH, SOL, XRP, DOGE, ADA, LINK, AVAX, LTC, DOT, NEAR, ATOM,
  UNI, ARB, OP) is already entirely inside top-200-USDT and entirely > $5M —
  this backtest already sits inside the test #2 universe. What cannot be backtested
  is the effect of the FULL universe (200 coins vs 15 symbols) — that is precisely what the
  forward test measures.

---

## 3. Point 0 — Firm variant definitions + EMA & fill expiry adjustments

### 3.1 EMA time-scale calculation (explicit, not assumed)

| Parameter | Time lookback |
|---|---|
| EMA 21 15M (test #1 entry) | 21 × 15 min = **315 min** |
| EMA 21 1H (1H group entry, option a) | 21 × 60 min = **1.260 min (4x slower)** |
| EMA 5 1H / EMA 6 1H (option b, scaled) | 300 / 360 min ≈ 315 min |
| EMA 50 1H (test #1 #2 filter) | **50 hours** |
| EMA 12 4H / EMA 13 4H (option b, scaled) | 48 / 52 hours ≈ 50 hours |
| EMA 50 4H (4H filter, option a) | **200 hours** |
| EMA 8 1D (option b, scaled) | 192 hours ≈ 200 hours |
| EMA 50 1D (1D filter, option a) | **50 days** |

### 3.2 Backtest results: option (a) keep the numbers vs option (b) time-scale

**Filters (Grid A, 15M entry, 4.719 events):**

| Variant | Events | Trades | WR | Avg R | SE | PF | MDD | Fee 0,02% |
|---|---|---|---|---|---|---|---|---|
| A0 BASE (no filter) | 4.719 | 3.845 | 38,73% | +0,162 | 0,024 | 1,264 | 96R | +0,066 |
| A1 1H-EMA50 | 2.993 | 2.424 | 39,23% | **+0,177** | 0,030 | 1,291 | 59R | +0,107 |
| A2 4H-EMA50 | 2.498 | 2.063 | 38,63% | +0,159 | 0,032 | 1,259 | 49R | +0,078 |
| A3 4H-EMA12 (scaled) | 2.774 | 2.267 | 38,29% | +0,149 | 0,031 | 1,241 | 49R | +0,073 |
| A4 4H-EMA13 (scaled) | 2.749 | 2.249 | 38,42% | +0,153 | 0,031 | 1,248 | 51R | +0,077 |
| A5 1H50+4H50 | 2.161 | 1.768 | 38,69% | +0,161 | 0,035 | 1,262 | 37R | +0,091 |
| A6 1H50+4H12 (scaled) | 2.681 | 2.186 | 38,47% | +0,154 | 0,031 | 1,251 | 49R | +0,081 |
| A7 1H50+4H13 (scaled) | 2.673 | 2.179 | 38,50% | +0,155 | 0,031 | 1,252 | 49R | +0,082 |
| A8 4H50+1D50 | 1.397 | 1.153 | 38,33% | +0,150 | 0,043 | 1,243 | 35R | +0,070 |
| A9 4H12+1D8 (scaled) | 1.723 | 1.409 | 37,97% | +0,139 | 0,039 | 1,224 | 42R | +0,066 |

- **Scaling the EMA down does NOT help:** A3/A4 < A2; A6/A7 < A1; A9 the lowest
  (+0,139R). No filter variant beats A1 (+0,177R).
- **Blocked-event counterfactual** (simulated as if traded): what the filter blocked
  still had positive expectancy — A1: +0,129R (1.515 trades, 570 TP/945 SL);
  A2: +0,167R; A3: +0,174R; A5: +0,160R; A8: +0,170R; A9: +0,177R. Only the
  1H filter (A1) discards trades below the variant average (+0,129 < +0,177). **The
  4H filter discards trades whose average is THE SAME OR BETTER than the ones it keeps**
  (A2: blocked +0,167R > kept +0,159R; A9: blocked +0,177R = A1).
  Consistent with forward test #1: blocked MTF-1H candidates (BLOCKED-REKAP.md,
  update 27 Nov 04:08 WIB) 52 closed (19 TP, 33 SL), total +5,00R, avg +0,096R —
  below variant #2's average (+0,225R).

**1H entry (Grid B, 304 days):**

| Variant | Events/day | Trades/day | Trades | WR | Avg R | SE | PF | MDD | Fee 0,02% | Risk/trade | Hold |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 EMA21, no filter | 2,59 | 2,36 | 718 | 40,67% | +0,211 | 0,055 | 1,355 | 24,3R | +0,146 | 1,173% | 5,8 hours |
| B2 EMA21 + 4H50 | 1,31 | 1,23 | 373 | 38,87% | +0,153 | 0,075 | 1,250 | 13,3R | +0,070 | 1,267% | 5,9 hours |
| B3 EMA21 + 4H12 | 1,58 | 1,46 | 444 | 42,57% | **+0,266** | 0,070 | 1,463 | 13,3R | +0,227 | 1,308% | 6,6 hours |
| B4 EMA21 + 4H12 + 1D8 | 0,93 | 0,88 | 266 | 40,23% | +0,193 | 0,090 | 1,323 | 13,8R | +0,129 | 1,306% | 5,8 hours |
| B5 EMA21 + 4H50 + 1D50 | 0,69 | 0,64 | 196 | 36,22% | +0,087 | 0,103 | 1,136 | 25,0R | −0,052 | 1,256% | 5,3 hours |
| B6 EMA5, no filter | 3,88 | 3,55 | 1.078 | 38,78% | +0,161 | 0,045 | 1,263 | 35,0R | +0,133 | 1,119% | 4,0 hours |
| B7 EMA5 + 4H12 | 2,46 | 2,25 | 684 | 38,60% | +0,159 | 0,056 | 1,259 | 24,0R | +0,136 | 1,223% | 4,1 hours |
| B8 EMA5 + 4H12 + 1D8 | 1,51 | 1,38 | 421 | 37,05% | +0,113 | 0,071 | 1,181 | 27,0R | +0,090 | 1,235% | 3,8 hours |
| B9 EMA6, no filter | 3,77 | 3,41 | 1.037 | 39,54% | +0,186 | 0,046 | 1,309 | 45,0R | +0,155 | 1,170% | 4,5 hours |
| B10 EMA6 + 4H12 | 2,39 | 2,16 | 658 | 39,97% | +0,202 | 0,057 | 1,337 | 21,0R | +0,179 | 1,288% | 4,7 hours |

- B3 (+0,266R) looks best, but the difference vs B1 (+0,211R) = +0,055R with SE
  of the difference ≈ 0,089 → z ≈ 0,6 — **not significant**. And its direction is opposite to
  Grid A (there EMA12 was worse than EMA50). The EMA50 vs EMA12 difference is
  noise in both grids.
- B1 vs B9 (EMA21 vs EMA6 without filter): difference +0,025R, SE of the difference ≈ 0,072 →
  z ≈ 0,35 — not significant. EMA21 gives the highest avg R + equivalent fee-adjusted
  result, EMA5/6 gives ~50% more trades at slightly lower avg R.

### 3.3 EMA decision (firm, per variant)

- **15M entry (T2-1, T2-1b, T2-2a, T2-2b): EMA 21 15M** — unchanged from MK.
- **1H entry (T2-3, T2-4a, T2-4b): EMA 21 1H** — option (a), keep the number.
  Reasons: (1) standard practice when moving TF is to keep the period number;
  (2) EMA 21 IS the MK method — changing TF and changing the EMA period at the same time means
  testing a different method, not "MK on 1H"; (3) backtest: EMA21 gives the highest avg R
  in the 1H group (+0,211R) and the difference vs EMA5/6 is not significant, so
  no statistical price is paid; (4) the sample cost (fewer trades)
  is handled through flexible duration (§6), not by changing the method. The EMA6
  alternative is noted: if Melatix prioritizes sample size over fidelity,
  EMA6 gives ~50% more trades (3,41 vs 2,36/day) at avg R −0,025R
  (noise) — but the study's recommendation remains EMA21.
- **1H filter: EMA 50 1H** — as in test #1 #2 (already validated in the forward
  test, and the only filter proven to discard below-average trades).
- **4H filter: EMA 50 4H** — option (a). Reasons: (1) scaling to EMA12/13
  improves nothing (Grid A: A3/A4 < A2; Grid B: B3 > B2 but not significant
  and opposite in direction to Grid A); (2) consistency: all filters use the same
  period number (50), so T2-2a vs T2-2b differ only in the additional 4H filter
  and T2-4a vs T2-4b differ only in the additional 1D filter — isolation of the
  additional filter's effect is PRESERVED. *(REVISION 27 Nov 2026 ~22:54 WIB: this sentence originally
  read "differ only in the additional 1H filter" because T2-2a was originally the 4H-only
  filter; after the design revision, T2-2a = 1H-only filter and what distinguishes 2a vs
  2b is the additional 4H filter. See Addendum 27 Nov 22:56 WIB at the end of
  the document.)* (3) cross-test consistency: the 1H-EMA50 filter in test #2
  is identical to test #1 #2. **Recorded caveat:** EMA 50 4H = 200-hour lookback
  and EMA 50 1D = 50 days — the slower the filter, the more rarely it flips, the longer it
  blocks one direction. Within a 5-day window, the 1D filter is practically CONSTANT (almost
  never flips during the test) — T2-4b basically tests a "50-day regime gate",
  not a dynamic filter. That is accepted as a property of the design, not a flaw.
- **1D filter: EMA 50 1D** — option (a), same reasons (consistency + no evidence
  EMA8 is better: A9 lowest in Grid A, +0,139R; B4 vs B5 not
  significant).

### 3.4 Fill expiry (decided)

- **15M group: 1 hour** (4 15M candles) — unchanged from test #1.
- **1H group: 4 hours** (4 1H candles) — proportional to the entry TF. Reason: 1 hour =
  1 1H candle; a limit order at the 1H signal candle's close price most likely
  would not be touched within 1 hour, fill rate would fall and most signals
  would expire for nothing. The paper_forward_testing skill rule is "expire after 4
  candles" (1 hour on 15M) — 4 hours on 1H keeps the same rule in
  candle units. The option of keeping 1 hour for comparability was REJECTED: low fill rate
  is not comparability, it is selection bias (only signals that immediately
  reverse back to the entry price get filled). Fill rate per group MUST be reported in
  the evaluation (expired signals = 0R, recorded separately as in test #1: 8
  expired signals).
- **Timeout stays 48 hours** in both groups (48 1H candles for the 1H group).

---

## 4. Point 2 — MTF 4H vs 1H+4H (15M group)

**Backtest evidence (Grid A):** the 4H-only filter (A2, +0,159R) ≈ BASE (+0,162R); the
1H+4H filter (A5, +0,161R) ≈ the same; both below the 1H-only filter (A1, +0,177R).
Difference A1−A2 = +0,018R (SE of the difference ≈ 0,044 → z ≈ 0,4, not significant), but
the direction is consistent across all measures: WR, PF, fee-adjusted — and most telling,
**the set blocked by 4H is better than the set it keeps** (A2: +0,167R vs +0,159R;
A3: +0,174R vs +0,149R). The 4H filter does not select quality — it discards random trades
(exactly as the 24 Nov MTF backtest concluded: "the 4H filter discards random trades,
not bad trades"). The 1H+4H filter is no better than 1H alone because the 4H layer
only discards additional trades that are also random.

**Forward test #1 evidence:** blocked MTF-1H candidates total +5,00R from 52 closed
(avg +0,096R) vs variant #2 +0,225R — the 1H filter discards below-variant-average trades.
There is no forward data for the 4H filter (never forward-tested)
— Grid A is the only evidence, and the evidence is negative.

**The honest trade-off:** a stricter filter raises WR/avg R per trade ONLY if what
it discards is below the variant average. Here what 4H discards is ABOVE
the average — so the stricter filter lowers the trade count (A2: −46% trades vs BASE;
A5: −54%) WITHOUT raising quality; total R falls with it (622R → 328R / 284R).
The only thing that improves: MDD (49R/37R vs 96R) — but that is bought by discarding
almost half the trades.

**Recommendation: forward-test BOTH 2a AND 2b.** Reasons: (a) 2a is the control
2b needs — without 2a, 2b's result cannot be attributed to the 4H filter vs
the 1H+4H combination; the 2a vs 1b comparison isolates the 4H effect, 2b vs 2a isolates
the effect of adding the 1H filter; (b) marginal cost ~zero — one 15M signal engine + a filter
layer per variant (§10); (c) the negative prior from the backtest is precisely what makes this forward
test informative: if 2a/2b still come out ≈ 1b in the forward test, the 4H hypothesis can be
closed with two independent pieces of evidence. What must NOT be done: claiming 2b is
"most interesting in theory" and then ignoring it if the result is ≈ 1b — Melatix's
preference for 2b is noted, but the verdict follows the numbers. If Melatix forces
a choice of only one: pick **2b** (strictest, the only 4H probe that still
has a theoretical story) and drop 2a — with the consequence that attribution of the 4H vs
1H+4H effect becomes unclean.

---

## 5. Point 3 — 1H entry (group 2) + sample estimate

### 5.1 Live vs backtest calibration

Test #1: #1 gave 157 closed / ~3,5 days ≈ **45/day** live, vs backtest BASE
3.845 trades / 304 days = **12,6/day** → live/backtest ratio ≈ **3,6x**. #2: 120
closed / 3,5 days ≈ 34/day vs backtest 8,0/day → ratio ≈ 4,3x. This ratio
reflects the much larger live universe (~95 perps, top-15 screening)
vs the backtest (15 symbols, top-3). **A conservative calibration factor of 3,5x is used**
for the 1H group projection (the test #2 universe is larger still — fixed top-200 — but
the top-15 screening limits daily candidates, so the ratio is not assumed to explode).

### 5.2 Estimated closed trades in 5 days per 1H group variant (EMA 21 1H)

| Variant | Trades/day (backtest) | Live projection/day (×3,5) | Closed in 5 days (gross) | Closed in 5 days (net*) | 95% CI of avg R at that n |
|---|---|---|---|---|---|
| T2-3 (EMA21, no filter) | 2,36 | ~8,3 | ~41 | **~35–37** | ±0,46–0,50R |
| T2-4a (EMA21 + 4H50) | 1,23 | ~4,3 | ~21 | **~18–19** | ±0,64–0,68R |
| T2-4b (EMA21 + 4H50 + 1D50) | 0,64 | ~2,2 | ~11 | **~10** | ±0,88–0,92R |
| (comparison) EMA6 no filter | 3,41 | ~12,0 | ~60 | ~52–55 | ±0,38–0,40R |

\* Net = minus ~10–15% of signals from the last ~6 hours not yet closed at cutoff
(average hold for the 1H group 5,3–6,6 hours; compare 15M group: hold 1,7 hours,
35 positions still open when test #1 was stopped — 16 of them in #3).
CI formula: SE ≈ 1,47R/√n (forward test #1 R std = SE 0,117 × √157 ≈ 1,47R);
CI95 half-width ≈ 2,88/√n → n=50: ±0,41R; n=30: ±0,53R; n=20: ±0,64R;
n=100: ±0,29R.

**Honest conclusion:** 5 days is NOT enough for the 1H group. T2-3 only ~35–41 closed
(CI ±0,46R — verdict still weak), T2-4a ~18–19 (CI ±0,65R), T2-4b ~10 (CI
±0,9R — practically nothing can be concluded). Even EMA6 (the alternative) only
gives ~52–60 closed in 5 days. The target of ~80–100 closed per variant requires:
T2-3 ≈ 10–12 days, T2-4a ≈ 19–23 days, T2-4b ≈ 36–45 days (at the EMA21 rate).
**T2-4b will never reach the target within a reasonable duration** — this must
be accepted from the start: 4b's value is not in its own verdict, but in
the paired comparison 4b vs 4a (subset: signals blocked by the 1D filter) and
in directional consistency with 4a.

### 5.3 1H group decision

- **EMA 21 1H entry** (§3.3). **Duration: 5 days minimum, flexible to 10 days**
  (27 Nov–2 Dec, checkpoint 2 Dec; if the §6 criteria are met, extend to
  7 Dec). Interim evaluation 2 Dec 22:00 WIB **together with the own-method evaluation** (interim
  report, NOT the final verdict for the 1H group); final 1H group evaluation **7 Dec 22:00 WIB**
  if extended, or **2 Dec 22:00 WIB** if not (criteria §6).
- **Fill expiry 4 hours** (§3.4). **Risk 0,5% + cap 10** as in the 15M group
  (the cap will likely rarely bind in the 1H group — fewer concurrent opens —
  but it is still set for consistency and blocked max-open recording, §7).
- **Note the 1H group's risk/trade is ~2x the 15M group's** (1,17–1,31% vs 0,62–0,67%):
  1H SLs are wider. This does NOT change the comparison in R (position size
  is computed from each trade's own SL distance; see §7). The 1H group's fee-adjusted result is actually
  better (B1 +0,146R at 0,02% fee vs A0 +0,066R) because risk per trade is larger → fee cost
  in R units is smaller.

---

## 6. Point 4 — Duration + cron schedule (flexible)

### 6.1 Confirmed schedule

| Group | Variants | Cron | Start | End | Evaluation |
|---|---|---|---|---|---|
| [1] 15M | T2-1, T2-1b, T2-2a, T2-2b | every 15 min, ~:01/:16/:31/:46 WIB (as in test #1) | Fri 27 Nov 2026 (after Melatix agrees) | Mon 30 Nov ~22:00 WIB | **Mon 30 Nov 22:00 WIB** |
| [2] 1H | T2-3, T2-4a, T2-4b | every 1 hour, :01 after the 1H close | Fri 27 Nov 2026 | Wed 2 Dec ~22:00 WIB (checkpoint) | Interim **2 Dec 22:00 WIB**; final **7 Dec 22:00 WIB** if extended |

- The scanner MUST check **every candle that has closed since the last run**,
  not only the latest candle (test #1 lesson: the hourly run before 24 Nov
  12:16 only checked the :45 candle = 25% sampling). The 15-minute cron checks 1
  15M candle per run; the 1-hour cron checks 1 1H candle per run (+ all 15M candles
  since fill for TP/SL checks).
- **Test #2 rules are FIXED from the start.** Any mid-test change (fill
  window, sampling, definitions) splits the evaluation at the change point — test
  #1 lesson (fill window 24 hours → 1 hour on 24 Nov 14:31 WIB). No mid-test rule change
  without Melatix's approval + recording of when it takes effect.

### 6.2 Does the duration give enough sample?

- **15M group, 3 days:** backtest buffer 0,25% TP(i) = 3.396 trades/304 days =
  11,2/day × 3,5 ≈ **39/day live → ~117 signals/3 days**, minus cap-blocking
  and the not-yet-closed tail → **~95–105 closed/variant**. Target ~80–100: **MET**.
  T2-1 (no buffer, shorter hold): ~120 closed. Enough for CI ±0,29–0,32R.
- **1H group, 5 days:** NOT enough (§5.2). **10 days:** T2-3 ~83 closed
  (CI ±0,32R), T2-4a ~42 (CI ±0,44R), T2-4b ~22 (CI ±0,61R). Still below
  target for 4a/4b, but 10 days is the reasonable limit — extending 4b to
  80 closed (≈ 36 days) makes no sense for one filter variant. Accept
  this limitation from the start and judge 4a/4b via paired comparisons
  (§9), not via standalone verdicts.

### 6.3 Extension criteria (explicit — extension is decided by Melatix on the interim report, NOT automatic)

The 15M group is extended (from 3 days, 30 Nov evaluation pushed back) if on 30 Nov:
- (i) closed < 70 per variant; OR (ii) CI95 half-width of avg R > ±0,35R on
  ≥2 variants; OR (iii) >15% of signals still open/unresolved.
The 1H group is extended (from 5 days to 10 days, final evaluation 2 Dec → 7 Dec) if
at the 2 Dec checkpoint:
- (i) T2-3 closed < 70; OR (ii) CI95 half-width > ±0,35R on T2-3; OR
  (iii) >15% of signals still open; OR (iv) signal frequency far below
  estimate (< 5 closed/day for T2-3 — an indication the chosen EMA turned out
  too slow / the universe has a problem).
If the criteria are met, the test is extended (not forced to a verdict) and the
evaluation date adjusts accordingly. The 2 Dec interim report must contain these figures
explicitly so the extension decision can be taken by Melatix from data, not
from gut feeling.

---

## 7. Point 5 — Risk per trade + max open limit

### 7.1 Principle (from the paper_forward_testing skill)

Variants are compared in R with the SAME risk per trade across all variants.
Risk% does not change signals, WR, avg R, or PF — it only scales equity:
return% per trade = avg R × risk%; MDD% = MDD_R × risk%.

### 7.2 MDD_R — an important methodological correction

The MDD published in the backtest reports (BASE 96R, MTF-1H 59R, MTF-4H 49R,
#3 68,7R, #4 56,8R) was computed on trades **grouped per symbol**,
not chronologically — that is NOT the true portfolio equity curve. Recomputed
chronologically (sorted by exit_ts) from the stored trade files:

| Variant | MDD_R (published, per-symbol) | MDD_R (chronological, correct) |
|---|---|---|
| BASE (#1) | 96R | **41–48R** (41R from the trade file; 48R from chronological replay — the difference comes from exit boundary) |
| MTF-1H (#2) | 59R | **35–39R** |
| MTF-4H | 49R | **42R** |
| #3 SL 0.5ATR | 68,7R | ~30–34R (estimate, correction factor 0,43–0,5 × grouped) |
| #4 MTF + SL 0.5ATR | 56,8R | ~24–28R (estimate, same factor) |
| Buffer 0,25% TP(i) | 72,9R | ~31–36R (estimate) |

**All MDD% calculations below use chronological MDD.** The old 96R figure
overstates drawdown ~2x. (Forward test #1 MDD — 12–16R — still cannot be
compared with the 10-month backtest; that is ~2,5 days of drawdown.)

### 7.3 Risk 0,5% vs 1% — the calculation

| Variant (chronological MDD_R) | 0,5%: MDD% | 1%: MDD% | Expected %/trade at 0,5%* | Total % during the test at 0,5%* |
|---|---|---|---|---|
| BASE 41–48R | 20,5–24% | 41–48% | +0,08–0,09% (avg R +0,162) | ~+10% (120 closed) |
| MTF-1H 35–39R | 17,5–19,5% | 35–39% | +0,09% (avg R +0,177) | ~+11% (120 closed) |
| Buffer 0,25% TP(i) ~31–36R | 15,5–18% | 31–36% | +0,12% (avg R +0,233) | ~+14% (120 closed) |
| #3 SL 0.5ATR ~30–34R | 15–17% | 30–34% | +0,15% (backtest +0,292 — NOT replicated forward: +0,114) | — |

\* Hypothetical: using backtest/forward avg R; the edge is NOT proven (all CIs
include 0). These % figures are scaling mathematics, NOT a profit promise.

**Decision: risk 0,5% per trade. Risk 1% REJECTED.** At 1%, the MDD% of all variants
(31–48%) violates the MDD% < ~20–25% requirement. At 0,5%, all variants are within
or at the limit of the requirement (15,5–24%). Melatix's instruction "at least 0,5%, possibly
even 1%" has been tested with the calculation: 1% fails the safety requirement — the study
does not recommend 1% just because avg R is positive. Implementation: position size
= risk% × equity / SL distance (the hypothetical equity curve is recorded in the ledger alongside R).

### 7.4 Max-open cap — calculated from the test #1 ledger (not from the backtest)

**Methodological finding:** the cap CANNOT be answered from the Jan–Oct 2025 backtest.
Chronological backtest replay (Grid D): max concurrent open only 6 (BASE) / 4
(MTF-1H), median 1 — caps 5/8/10 practically NEVER bind (only 1 blocked event
out of thousands). Cause: backtest universe of 15 symbols + top-3 screening
= few concurrent signals. The live forward test (~95 perps, top-15) is a different
regime: max open #1=9, #2=9, #3=22, #4=18 (computed fresh from the 4 ledgers,
fill→close sweep). **So the cap is computed from the test #1 ledger** — exact replay
(closed/open using the ledger's fill_ts/close_ts; cap-blocked signals do NOT
open a position; the outcome of blocked signals is KNOWN from the ledger because those signals were
actually traded in test #1):

| Variant | Cap 5: blocked (TP/SL, total R) → accepted closed, avg R | Cap 8: blocked → closed, avg R | Cap 10: blocked → closed, avg R | No cap: closed, avg R |
|---|---|---|---|---|
| #1 | 27 (11 TP/16 SL, +6,0R) → 130, +0,177 | 3 (1/2, 0,0R) → 154, +0,188 | **0 → 157, +0,185** | 157, +0,185 |
| #2 | 15 (7/8, +6,0R) → 105, +0,200 | 3 (2/1, +3,0R) → 117, +0,205 | **0 → 120, +0,225** | 120, +0,225 |
| #3 | 109 (36/62, +10,0R) → 42, +0,143 | 78 (25/45, +5,0R) → 70, +0,157 | 62 (18/37, −1,0R) → 85, +0,200 | 140, +0,114 |
| #4 | 69 (25/36, +14,0R) → 40, +0,050 | 46 (18/23, +13,0R) → 60, +0,050 | 31 (11/17, +5,0R) → 73, +0,151 | 101, +0,158 |

(Replay caveat: blocked signals do not open a position, so the next signal on the same
symbol that was skipped in test #1 (because the position was still open) remains skipped in
this replay — the blocked count is an upper bound and accepted closed a lower bound; the
actual live cap effect is slightly milder.)

**Portfolio heat** (max open × risk%): #1/#2 max 9 → 4,5% (0,5%) / 9% (1%);
#3 max 22 → 11% / 22%; #4 max 18 → 9% / 18%.

**Decision: max-open cap = 10 per variant, risk 0,5% → max heat 5%.**
Reasons: (a) cap 10 does NOT bind at all in the baseline regime (#1/#2: 0
blocked) but does bind in the wide-SL regime (#3: 62/156 = 40% blocked) —
the buffered test #2 variants (hold ~3,1 hours vs 1,7 hours baseline, §8) are estimated
to sit in between (max open ~12–16, moderate blocking ~10–25% of signals) —
cap 10 protects heat without killing the sample; (b) cap 8 already binds too much
in the wide-SL regime (50% blocked in #3); (c) cap 5 destroys the sample (70%
blocked in #3, 61% in #4; even in #1 17% blocked) — REJECTED even though its heat is
smallest (2,5% at 0,5%); (d) the avg R of the accepted set at cap 10 is no
worse than without a cap in all variants (#3 even +0,200 vs +0,114 — but that is
noise: its blocked set averages −0,016R ≈ 0; the cap is a risk control, NOT an edge,
and must not be claimed as an improvement).
**Cap mechanics (binding):** the cap applies PER variant (each variant its own
paper portfolio). When open positions are at the cap, a new qualifying signal
is STILL BLOCKED — recorded as blocked with reason max-open (like
blocked MTF), NOT queued, NOT entered in the ledger as pending; a
blocked signal expires following its group's fill expiry (1 hour 15M group, 4 hours
1H group). A new slot opens only after a position CLOSES (TP/SL) — the next FRESH
signal is then accepted. The scanner checks the open count BEFORE fill.

### 7.5 Own-method v1/v2 — DO NOT change

The v1/v2 test running until 2 Dec is NOT changed. The same risk + cap
(0,5% + cap 10) is suitable for the next Own iteration (v3 / a new test
post-2 Dec), with the note: current v1/v2 OOS is ~breakeven (avg R ~0) — risk%
does not create an edge, it only scales the result. If v3 later uses risk
0,5% + cap 10, record its hypothetical equity curve the same way.

---

## 8. Point 9 — SL buffer / tolerance (final figure decision)

### 8.1 Facts used

- (a) The curriculum teaches an SL buffer: **0,25%** (lesson 13 position sizing,
  lesson 11 BOS, lesson 19 CoC/ChoCH), **0,3%** (lesson 10 horizontal SR,
  lesson 06 top-down), **0,5%** (lesson 18 dynamic SR); lesson 27 liquidity:
  give a buffer outside the cluster / wait for a sweep first. Curriculum standard 0,25%,
  max 0,5%.
- (b) The MK method itself does NOT mention a buffer — its SL sits below the entry candle /
  EMA21, whichever is closer, without a buffer. The buffer is an addition from
  the curriculum + Melatix's manual practice, not from MK.
- (c) The 24 Nov SL-reversal analysis supports this idea: SLs too tight (median
  risk 0,5%; 3 of 4 real SL trades had risk of 0,05–0,13%); 79–84% of post-entry
  peaks were wick rejections (not closes); median life of an SL trade only
  2–3 candles; 3/4 sampled SL trades had risen first but got wick-stopped.
- (d) BUT the forward test of the wider SL 0,5ATR gave lower avg R instead
  (#3 +0,114R vs #1 +0,185R; #4 +0,158R vs #2 +0,225R) — a wider SL is not
  automatically better; paired #3 vs #1 (149 pairs, BLOCKED-REKAP.md): 18
  saved by the wide SL, 72 both hit SL, 12 reversed — the wider SL
  changes timing, not expectancy.

### 8.2 Backtest results for buffer candidates (Grid C — identical BASE 15M events, 4.719 events)

| Buffer | TP def. | Trades | WR | Avg R | SE | PF | MDD | Fee 0,02% | Risk/trade | Hold | Paired diff vs no-buffer | SL→TP | TP→SL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| — (no-buffer) | — | 3.845 | 38,73% | +0,162 | 0,024 | 1,264 | 96R | +0,066 | 0,618% | 1,7 hours | — | — | — |
| **0,25%** | **(i) TP moves away** | 3.396 | 41,11% | **+0,233** | 0,025 | 1,395 | 72,9R | +0,204 | 0,875% | 3,1 hours | **+0,077** | 309 | 223 |
| 0,25% | (ii) TP stays | 3.633 | 51,31% | +0,169 | 0,019 | 1,348 | 58,3R | +0,141 | 0,873% | 2,3 hours | +0,011 | 460 | 0 |
| 0,3% | (i) TP moves away | 3.319 | 41,16% | +0,234 | 0,026 | 1,398 | 89,8R | +0,208 | 0,925% | 3,5 hours | +0,086 | 336 | 242 |
| 0,3% | (ii) TP stays | 3.607 | 53,01% | +0,165 | 0,019 | 1,352 | 56,9R | +0,139 | 0,923% | 2,4 hours | +0,010 | 521 | 0 |
| 0,5% | (i) TP moves away | 2.983 | 42,88% | **+0,285** | 0,027 | 1,498 | 73,0R | +0,265 | 1,133% | 5,0 hours | **+0,149** | 411 | 265 |
| 0,5% | (ii) TP stays | 3.469 | 58,95% | +0,161 | 0,017 | 1,393 | 43,5R | +0,141 | 1,126% | 2,8 hours | +0,014 | 712 | 0 |
| ATR 0,1x | (i) TP moves away | 3.726 | 39,51% | +0,185 | 0,024 | 1,306 | 79,0R | +0,134 | 0,681% | 2,0 hours | +0,030 | 120 | 83 |
| ATR 0,1x | (ii) TP stays | 3.786 | 42,16% | +0,168 | 0,022 | 1,291 | 75,0R | +0,117 | 0,682% | 1,8 hours | +0,007 | 131 | 0 |
| ATR 0,25x | (i) TP moves away | 3.575 | 40,00% | +0,200 | 0,025 | 1,333 | 83,0R | +0,161 | 0,776% | 2,4 hours | +0,053 | 219 | 157 |
| ATR 0,25x | (ii) TP stays | 3.717 | 46,62% | +0,171 | 0,021 | 1,320 | 72,4R | +0,132 | 0,778% | 2,0 hours | +0,013 | 298 | 0 |

On the MTF-1H subset (2.993 events): 0,25% TP(i) +0,205R (paired +0,041; SL→TP 170
vs TP→SL 141); 0,5% TP(i) +0,248R (paired +0,104; 240 vs 174); TP(ii) in
both ≈ no-buffer (paired −0,014 / −0,003). The same pattern: TP(i) raises
avg R, TP(ii) does not.

**Bug correction found during the study:** the first run of this grid had
credited TP(ii) as a full +2,0R even though TP(ii) only moves 2R_old ≈
1,1R_new — the results were falsely inflated (0,5% TP(ii) initially read +0,769R,
PF 2,87). Already fixed (custom simulator, TP credited at the actual distance /
new risk; assert: identical to `simulate_events` on no-buffer events,
3.845 trades). All TP(ii) figures above are the corrected results.

### 8.3 Decision: 0,25% buffer + TP(i) — and why

- **Chosen TP definition: TP(i)** — TP = entry ± 2R from the NEW, already-buffered
  SL (TP moves away, RR stays 2). Reasons: (1) TP(i) preserves the method's
  identity (RR always 2) — only the SL placement changes; TP(ii) changes the effective
  RR to ~1,1R (at 0,5% buffer: R_new ≈ 1,83× R_old, TP 2R_old =
  1,09R_new) — that is a different system (approaching 1:1, WR 51–59%), not "MK +
  buffer"; (2) TP(i) gives a real expectancy gain (paired +0,077 to
  +0,149), TP(ii) practically ZERO (paired +0,010 to +0,014) despite the WR jump —
  TP(ii) trades win size for frequency: same expectancy, lower variance
  (MDD cut 40–55%). If expectancy is what is sought,
  TP(i) is the answer; if low variance is what is sought, TP(ii) — but
  the purpose of test #2 is to test whether the buffer IMPROVES the method, so TP(i).
  TP(i)'s impact to note: TP moves away → longer holding (1,7 → 3,1
  hours at 0,25%; 5,0 hours at 0,5%) → fewer trades (3.845 → 3.396) and
  more positions still open at cutoff.
- **Buffer figure: 0,25%.** Reasons: (1) curriculum standard (a-priori), not the
  ex-post maximum value — 14 candidates were tested on the same data, and picking 0,5%
  because it is the highest is classic data-snooping (skill warning:
  validate a promising exit on out-of-sample data BEFORE the forward test —
  the forward test is itself the out-of-sample validation, so the choice must be
  the principled one); (2) 0,25% already captures more than half of the 0,5% gain (paired
  +0,077 of +0,149) with the smallest distortion: trades −12% (vs −22% at
  0,5%), hold 3,1 hours (vs 5,0 hours — far fewer positions open at the
  3-day cutoff), risk/trade 0,875% (vs 1,133%); (3) 0,3% is practically identical to 0,25%
  (+0,234R vs +0,233R; paired +0,086 vs +0,077) — the difference is noise, no
  reason to pick 0,3% over the 0,25% standard; (4) ATR buffers are weaker on every
  measure (paired max +0,053) and more complex to implement — REJECTED.
  Recorded honestly: if Melatix chooses 0,5% for a larger measurable effect
  within 3 days (paired diff +0,149R ≈ 2x the 0,25% figure), that is defensible —
  but the study recommends 0,25% as the principled choice; if the
  0,25% forward test shows a positive paired diff, the next test may try 0,5%.
- **Applies EQUALLY to T2-1b, T2-2a, T2-2b, T2-3, T2-4a, T2-4b. T2-1 does NOT use a
  buffer** (original control, decision 27 Nov 01:11 WIB). Consequence:
  T2-1 (top-200 universe, no buffer) is the cleanest cross-test comparator
  vs test #1 #1 (differing only in universe); T2-1b is the baseline for
  all other buffered variants. The buffer effect is tested in the forward test via the pair
  T2-1b vs T2-1 (§9.0).

---

## 9. Point 6 — Statistics + pre-registered comparisons

7 variants = risk of cherry-picking the best variant after the results are out. So the
main comparisons are set BEFORE the test runs (below). The main measure in all
comparisons: **avg R per closed trade + 95% CI + PF / WR / MDD**, NOT raw total R
(closed counts differ; the same signal appears in several variants).

### 9.0 Buffer effect (main comparison #0)

**T2-1b vs T2-1** — paired, identical signals, only the SL differs. Compute: flips (how many
wick-stops are saved SL→TP vs TPs lost TP→SL), paired-diff avg R + its CI,
and the trade/closed counts in each. Expectation from the backtest: paired diff
+0,077R (0,25% TP(i)); SL→TP 309 vs TP→SL 223 over 3.341 paired trades.

### 9.a 15M group — filter effect (compared vs T2-1b, NOT vs T2-1)

- **T2-2a vs T2-1b** (1H filter effect); **T2-2b vs T2-1b** (1H+4H filter effect);
  **T2-2b vs T2-2a** (effect of adding the 4H filter on top of 1H). *(REVISION 27 Nov
  2026: originally "4H filter effect" / "effect of adding the 1H filter on top of 4H" —
  changed because T2-2a was switched from the 4H filter to the 1H filter. See Addendum
  27 Nov 22:56 WIB.)*
- IMPORTANT: buffered MTF variants are compared vs T2-1b (the buffered baseline),
  so the MTF effect is not mixed with the buffer effect. Comparing 2a/2b vs T2-1 would
  confound two effects at once — FORBIDDEN in the evaluation.
- Subset structure: 2b ⊂ 2a ⊂ 1b (filters only discard signals, SL/TP identical) —
  so besides each variant's avg R, report the avg R of the signals BLOCKED at each
  filter step (like the Grid A counterfactual): if the blocked avg R is
  ≥ the kept avg R, the filter is not selecting quality.

### 9.b 1H group — entry timeframe effect + HTF filter

- **T2-3 vs T2-1b** (entry timeframe effect, both buffered) — head-to-head
  using the **overlapping window 27–30 Nov (first 3 days)**; each variant's statistics
  over its full window are reported separately. Reason:
  T2-1b only runs 3 days, T2-3 runs 5–10 days — comparing full windows
  would mix in a duration effect.
- **T2-4a vs T2-3** (4H filter effect on 1H entry); **T2-4b vs T2-3** (4H+1D filter effect);
  **T2-4b vs T2-4a** (effect of adding the 1D filter). Same subset structure
  as 9.a (4b ⊂ 4a ⊂ T2-3).
- **T2-1 vs test #1 #1** (cross-test): identical rules, differing only in universe
  (top-200-USDT + BTC/ETH in vs the buggy test #1 universe) — the cleanest
  comparator for measuring the universe fix. Reported as a
  secondary comparison, not the main verdict (different time windows).

### 9.c Other analysis rules

- Verdict per variant: avg R + CI95; "proven" only if the CI does not include 0
  AND the backtest direction is replicated — the same standard as the test #1 evaluation.
- Comparisons between variants: avg R difference + SE of the difference (or paired-diff if
  signals are identical); a difference < 2 SE = noise, do not claim it as a win.
- Total R is NOT used for verdicts; the total R of the four/seven ledgers must NOT be
  summed (the same signal appears in several variants).
- Per-coin/token ranking + market-cap (MC) groups are computed FRESH from
  the final ledger at evaluation time (not from the morning draft) — the 26 Nov 07:57 WIB instruction
  which still applies. MC groups: top-10 / 50 / 100 / 150 / 200 + other
  (see the following bullet). Because the test #2 universe is the top-200 by volume,
  the "non-top-200 volume" group should be empty — if there is any, report it
  as an anomaly, not as a group. Per-coin/token recap format
  (revised 27 Nov 15:41 WIB, Melatix's instruction): per variant (each variant's own ledger
  — do not merge across variants, the same signal appears in
  several variants), columns: positions, closed, TP, SL, avg R, sorted by
  MC rank (highest MC first; no MC — e.g. SQQQ — at the end, recorded
  separately). Only coins/tokens ever traded are listed; those
  never traded need not be included.
- **Market-cap (MC) groups for the final evaluation (revised 27 Nov 15:18 WIB,
  harmonized 28 Nov 11:24 WIB, Melatix's instruction — BEFORE the results came out, not cherry-picking):** the main
  analysis (verdict) stays on **overall** — the entire fixed-200 universe
  (top-200 by 24h USDT volume at the test snapshot, 27 Nov 09:09 WIB). In addition
  the final evaluation MUST report the same analysis (avg R + CI95, WR, PF,
  total R, variant ranking) restricted to categories based on **market cap,
  not volume: MC top-10, MC top-50, MC top-100, MC top-150, MC top-200** (cumulative tiers)
  **plus the other category (MC outside top-200 + no MC)**. The old rule
  (core tiers top-150/top-100 based on USDT volume at evaluation, 09:22/09:28
  WIB) is REPLACED by this rule — volume-based tiers are no longer used.
  MC rank is measured at evaluation (source: CoinGecko market_cap_rank; if
  CoinGecko does not cover a symbol, use CoinMarketCap; symbols with no MC at all
  — e.g. SQQQ, non-crypto perpetual ETFs — go into the "other" category
  and are recorded separately). The same caveat applies: MC rank
  at evaluation is not necessarily the same as at signal time, especially near the
  10/50/100/150/200 boundaries; if the variant ranking / direction of conclusions changes across
  categories, report that change explicitly, do not hide it.
  Note: MC top-10 shrinks the sample the most (especially the 1H group, which is
  already small), so its CI will be wider — that is the price paid for
  robustness, not a reason to drop it.
- **Implementation:** reuse ONE signal engine per entry TF (15M and 1H) + a filter
  layer per variant — not 7 full independent scanners (saves tokens/time).
  T2-1 and T2-1b share the exact same signal engine, only the SL layer differs.
  One ledger per variant; blocked signals recorded with a reason (MTF-1H / MTF-4H /
  MTF-1D / max-open) + their counterfactual where possible.

---

## 10. Implementation steps (awaiting Melatix's decision)

1. **Melatix decides** on this study (agree to the design above / change EMA /
   buffer / risk / duration). If there are changes, update §1.1 and the §9 pre-registration
   BEFORE the test runs — do not change definitions mid-test.
2. **Snapshot the top-200 universe** from OKX `/market/tickers` (volCcy24h × last,
   USDT-SWAP only) when the test starts; save the list + timestamp in
   `mk-method-mtf/` (e.g. `universe_test2_20261127.json`). Fixed list for
   all seven variants.
3. **One signal engine per entry TF** (15M: reuse + adapt `mtf_scan.py`;
   1H: new engine with the same rules on 1H candles) + filter layer per
   variant (1H-EMA50, 4H-EMA50, 1D-EMA50) + SL layer (0,25% buffer except T2-1)
   + max-open cap layer (check open count before fill) + reasoned blocked recording.
4. **New ledger per variant** (7 separate ledgers; do NOT reuse
   test #1's `paper_ledger.json`; numbering T2-1/T2-1b/etc. — do NOT reuse
   the old #3/#4 to avoid confusion). The ledger also records the hypothetical equity curve
   at 0,5% risk alongside R, plus blocked max-open counts.
5. **New crons (2 crons):** 15M group every 15 minutes (:01/:16/:31/:46 WIB);
   1H group every 1 hour (:01 after the 1H close). Both start Fri 27 Nov 2026
   after the decision. The existing hourly recap cron is NOT changed (still
   serving own-method v1/v2 until 2 Dec).
6. **Trading Method Test Space:** register 7 new methods, ids 8–14, with
   the §1.1 definitions. Verify Space figures vs ledger as in test #1 (total R
   difference < 0,001R; expired/unfilled positions recorded 0R).
7. **Evaluation:** 15M group 30 Nov 22:00 WIB; 1H group interim 2 Dec 22:00 WIB
   (together with the own-method evaluation) + final 7 Dec 22:00 WIB if extended
   (criteria §6.3). Evaluations use the §9 pre-registration — no new comparisons
   added after seeing the results.

---

## 11. Main risks + open notes

1. **1H group sample too small** — the biggest risk of test #2. T2-4b only
   ~10 closed in 5 days (CI ±0,9R). Mitigation: extension to 10 days +
   judgment via paired comparisons, not standalone verdicts (§5–§6).
2. **EMA adjustment** — EMA50 on 4H (200 hours) and 1D (50 days) is very slow;
   the 1D filter is practically constant during the test. If 4a/4b ≈ T2-3, that is evidence slow
   filters do not help — not evidence that "big trends don't matter".
3. **SL buffer 0,25%** — its effect is small (paired +0,077R in the backtest) and could
   disappear into forward-test noise (SE ~0,12–0,15R per variant; paired SE
   smaller but still ~0,07R at n≈130). If T2-1b vs T2-1 ≈ 0, that is a RESULT
   (the buffer is not proven), not a test failure.
4. **Risk 0,5% + cap 10** — safe according to the chronological MDD calculation, but chronological MDD
   for #3/#4 and the buffer variant are ESTIMATES (correction factor) — if
   live MDD exceeds the estimate, the evaluation must report it and risk for
   the next test is reviewed. Do not raise it to 1% mid-test.
5. **Backtest ≠ forward test** — all backtest figures in this study come from
   15 symbols Jan–Oct 2025 (one market regime, no slippage, entries assumed
   filled at close). The forward test is the arbiter; if the forward test
   goes against the backtest (as SL 0,5ATR did in test #1), the forward test
   wins.
6. **3 paper positions from test #1 still open** when the cron was stopped (#2: ENA long since
   26 Nov 07:00, APT long 21:00, PI short 21:30 — plus open positions in #1/#3/#4,
   35 positions total + 3 pending at evaluation). No scanner closes them
   any more — they need manual monitoring or a separate decision on their fate, apart from test #2.
   Test #2 does NOT take over those positions (new ledgers, new signals).
7. **Data-snooping:** 14 buffer candidates + 10 filter/entry variants tested on
   the same backtest data. The study's choices (EMA50, 0,25% buffer) were deliberately taken
   from a-priori principles (curriculum standard + standard practice), NOT from the
   backtest maximum — so the forward test remains an honest out-of-sample
   validation.

---

## Appendix — data sources for this study

- Final evaluation of test #1, 26 Nov 2026 22:00 WIB: `mk-method/BACKTEST-REPORT.md`
  (§ "Forward test 2–3 hari", "Kelompok volume USDT") + `mk-method-mtf/BACKTEST-REPORT.md`
  (§ "Forward test (evaluasi akhir — 26 Nov 2026, 22:00 WIB)") +
  `~/workspace/goals/trading-kripto-space-and-curriculum/hidden_files/mk_eval_20261126_final.json`
  (the figures agree with each other).
- MTF backtest: `mk-method-mtf/BACKTEST-REPORT.md` + `mtf_backtest.py`
  (BASE 3.845/+0,162R; MTF-1H 2.424/+0,177R; MTF-4H 2.063/+0,159R).
- SL variant backtest: `mk-method/BACKTEST-REPORT.md` (§ "Varian SL") +
  `mk-method/backtest_sl_variants_results.json` (SL 0.5ATR: #1 +0,292R,
  MTF-1H +0,263R — NOT replicated in the forward test).
- SL-reversal analysis: `mk-method/ANALISIS-SL-REVERSAL.md` (24 Nov 2026).
- Blocked MTF + paired SL: `mk-method-mtf/BLOCKED-REKAP.md` +
  `blocked_rekap.json` (update 27 Nov 04:08 WIB: 53 blocked, 52 closed,
  19 TP/33 SL, +5,00R; paired #1 vs #3: 149 pairs, 18 saved/72
  both SL/12 reversed; paired #2 vs #4: 106 pairs, 10/53/5).
- New backtest for this study: `mk-method-mtf/kajian_test2_backtest.py` +
  `mk-method-mtf/kajian_test2_results.json` (Grids A/B/C/D; consistency check
  A0/A1/A2 match exactly; TP(ii) bug correction recorded in §8.2).
- Test #1 ledgers (4 files, max-open + cap replay §7.4 computed fresh
  from these): `mk-method/paper_ledger.json` (#1),
  `mk-method-mtf/paper_ledger.json` (#2),
  `mk-method-sl05atr/paper_ledger.json` (#3),
  `mk-method-mtf-sl05atr/paper_ledger.json` (#4).
- Live OKX `/market/tickers` check 27 Nov ~08:10 WIB: 557 USDT-SWAP tickers,
  NO `volCcyQuote24h`; BTC ~$4,12 billion, ETH ~$3,48 billion USDT/24h.
- Skill: `~/workspace/custom-skills/paper_forward_testing/SKILL.md`
  (scan every closed candle; same risk then compare in R; fill expiry 4
  candles; one exit rule; record regime changes; small samples stated
  frankly; baseline runs as control).
- Trading Kripto curriculum (SL buffer): lessons 06/10/11/13/18/19/27 —
  standard 0,25%, max 0,5%.

*— End of study. Implementation decision awaits Melatix. —*

---

## Addendum 27 Nov 09:12 WIB — EMA34 + EMA100 (Melatix's instruction 09:02 WIB)

**Melatix's questions:** (a) is the 1H group's EMA21 too small — is there a reference
EMA between 21–50 (e.g. 32)? (b) for T2-4b (4H+1D filter) maybe use an EMA
above 50 (e.g. 100)? **Short answer: neither improves anything —
the 1H group entry stays EMA21, the T2-4b filter stays EMA50.** Details below.

**Naming:** Grids C/D in this addendum are DIFFERENT from Grid C (SL buffer) and
Grid D (max-open cap) in the main study. Here Grid C = 1H entry EMA34/EMA30,
Grid D = EMA100 filter on EMA21 entry.

**Script:** `mk-method-mtf/addendum_ema34_ema100.py`, raw results
`mk-method-mtf/addendum_ema34_ema100_results.json`. Setup IDENTICAL to Grid B of the
study (Binance UM Jan–Oct 2025, 15 symbols, 304 days; top-3/bottom-3 screening
+ quote volume > $5M; entry vol-mult + avoid-on; TP1 2R; 48-hour timeout; exit
on the 15M candle; SL wins on a tie; one position per symbol; NO SL buffer).
MDD in this addendum is CHRONOLOGICAL (sorted by exit_ts) — not grouped per symbol.

### A.1 Baseline reproduction — exact MATCH

| Variant | Trades | Avg R | Status |
|---|---|---|---|
| B1 EMA21, no filter | 718 | +0,211 | MATCH (718 / +0,211) |
| B5 EMA21 + 4H50 + 1D50 | 196 | +0,087 | MATCH (196 / +0,087) |

Reproduction matches to 0,000R / 0 trades. Setup verified — the new grids can be
trusted. Additional note from the reproduction: chronological MDD B1 = 16,7R
(grouped 24,3R) and B5 = 11,0R (grouped 25,0R) — once again confirming
the §7.2 correction (grouped MDD overstates ~1,5–2,3x).

### A.2 Grid C — 1H entry EMA34 / EMA30

| Variant | Events | Trades | Trades/day | WR | Avg R | SE | PF | Chrono MDD | Fee 0,02% | Risk/trade | Hold |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 EMA21, no filter | 788 | 718 | 2,36 | 40,67% | +0,211 | 0,055 | 1,355 | 16,7R | +0,146 | 1,173% | 5,8 hours |
| **C1 EMA34, no filter** | 641 | 596 | 1,96 | 39,26% | +0,169 | 0,060 | 1,278 | 30,7R | +0,115 | 1,143% | 5,9 hours |
| C2 EMA34 + 4H50 | 331 | 309 | 1,02 | 36,89% | +0,089 | 0,082 | 1,142 | 12,0R | +0,062 | 1,225% | 6,1 hours |
| C3 EMA34 + 4H12 | 400 | 372 | 1,22 | 40,86% | +0,211 | 0,076 | 1,358 | 21,7R | +0,190 | 1,255% | 6,7 hours |
| C4 EMA34 + 4H50 + 1D50 | 166 | 156 | 0,51 | 37,18% | +0,105 | 0,116 | 1,167 | 12,0R | +0,081 | 1,252% | 5,8 hours |
| C5 EMA34 + 4H100 + 1D100 | 140 | 132 | 0,43 | 37,12% | +0,101 | 0,126 | 1,161 | 12,0R | +0,070 | 1,160% | 5,9 hours |
| C6 EMA30, no filter | 683 | 633 | 2,08 | 40,44% | +0,203 | 0,058 | 1,340 | 19,7R | +0,119 | 1,138% | 5,9 hours |

Difference tests vs B1 (pooled SE) and vs B5; paired differences (the same trade:
symbol + entry_ts + direction) as a comparison:

| Variant | vs B1: difference / z | vs B5: difference / z | Paired vs B1: difference / z (n) |
|---|---|---|---|
| C1 EMA34 | −0,042 / −0,52 | +0,082 / +0,69 | −0,043 / −1,22 (n=558) |
| C2 EMA34+4H50 | −0,122 / −1,24 | +0,002 / +0,02 | +0,025 / +0,86 (n=291) |
| C3 EMA34+4H12 | 0,000 / 0,00 | +0,124 / +0,97 | +0,004 / +0,14 (n=343) |
| C4 EMA34+4H50+1D50 | −0,106 / −0,83 | +0,018 / +0,12 | +0,050 / +1,20 (n=146) |
| C5 EMA34+4H100+1D100 | −0,110 / −0,80 | +0,014 / +0,09 | +0,058 / +0,98 (n=128) |
| C6 EMA30 | −0,008 / −0,10 | +0,116 / +0,98 | −0,032 / −1,04 (n=607) |

Blocked-event counterfactual (simulated as if traded): what C2's 4H50 blocked averaged
**+0,258R** (n=291) vs what it kept +0,089R; what C3's 4H12 blocked averaged +0,114R (n=237) vs
what it kept +0,211R — the ONLY filter in this addendum that discards below-variant-average
trades; what C4 blocked +0,189R (n=441) vs +0,105R; what C5 blocked +0,183R (n=466)
vs +0,101R.

**Grid C interpretation — EMA34 does NOT improve the 1H entry:**
- C1 vs B1: avg R down −0,042R (not significant, z −0,52 pooled /
  −1,22 paired — negative direction in both tests), trades −17% (596 vs 718),
  and chronological MDD jumping 16,7R → **30,7R** (almost 2x). A slower EMA
  gives fewer signals, lower avg R, AND deeper drawdown. Not a single measure improves.
- C6 (EMA30, comparison): +0,203R ≈ B1 (difference −0,008R, z −0,10) with
  trades −12% and MDD 19,7R vs 16,7R. The pattern is monotonic: the slower the entry EMA
  (21 → 30 → 34), the fewer the trades and the lower/worse the avg R and MDD —
  without a single improvement. EMA30 is also not an improvement, just B1 with a smaller sample.
- C3 (EMA34+4H12) = +0,211R, exactly the same as B1 — but below B3
  (EMA21+4H12, +0,266R); difference C3−B3 = −0,055R (z ≈ −0,53, noise).
  The 4H12 filter remains the "least bad" filter, but there is no reason
  to switch the entry to EMA34 to get it.
- C5 vs C4: switching the 4b filter from EMA50 to EMA100 on the EMA34 entry does not
  change anything (+0,101R vs +0,105R, difference −0,004R) — it only reduces
  trades 156 → 132.

### A.3 Grid D — EMA100 filter on EMA21 entry

| Variant | Events | Trades | Trades/day | WR | Avg R | SE | PF | Chrono MDD | Fee 0,02% | Risk/trade | Hold |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 EMA21, no filter | 788 | 718 | 2,36 | 40,67% | +0,211 | 0,055 | 1,355 | 16,7R | +0,146 | 1,173% | 5,8 hours |
| B5 EMA21 + 4H50 + 1D50 | 209 | 196 | 0,64 | 36,22% | +0,087 | 0,103 | 1,136 | 11,0R | −0,052 | 1,256% | 5,3 hours |
| **D1 EMA21 + 4H100** | 379 | 355 | 1,17 | 38,31% | +0,135 | 0,077 | 1,219 | 16,7R | +0,046 | 1,213% | 5,7 hours |
| D2 EMA21 + 4H50 + 1D100 | 159 | 147 | 0,48 | 34,69% | +0,041 | 0,118 | 1,062 | 13,0R | −0,138 | 1,192% | 5,5 hours |
| D3 EMA21 + 4H100 + 1D50 | 236 | 222 | 0,73 | 37,39% | +0,122 | 0,098 | 1,194 | 14,0R | −0,006 | 1,215% | 5,3 hours |
| **D4 EMA21 + 4H100 + 1D100** | 174 | 162 | 0,53 | 34,57% | +0,037 | 0,112 | 1,057 | 16,0R | −0,130 | 1,154% | 5,5 hours |

Difference tests vs B1 and vs B5 (pooled SE). Methodological note: the paired test
for filter variants is NOT meaningful — the entries are identical
(EMA21), so the trades kept in both variants are the SAME trades with the same
outcome; paired diff = 0,0 by construction.
The correct tool for filters is the blocked-event counterfactual:

| Variant | vs B1: difference / z | vs B5: difference / z | What was blocked (counterfactual) |
|---|---|---|---|
| D1 4H100 | −0,076 / −0,80 | +0,048 / +0,37 | +0,283R (n=373) vs kept +0,135R |
| D2 4H50+1D100 | −0,170 / −1,30 | −0,046 / −0,29 | +0,258R (n=572) vs kept +0,041R |
| D3 4H100+1D50 | −0,089 / −0,80 | +0,035 / +0,25 | +0,256R (n=501) vs kept +0,122R |
| D4 4H100+1D100 | −0,174 / −1,39 | −0,050 / −0,33 | +0,265R (n=557) vs kept +0,037R |

**Grid D interpretation — EMA100 makes 4b WORSE, not better:**
- D4 (T2-4b if EMA100 were used): +0,037R vs B5 +0,087R (difference −0,050R,
  z −0,33 — not formally significant, but negative in every
  measure: WR 34,57% vs 36,22%, PF 1,057 vs 1,136, fee-adjusted 0,02% **−0,130R**
  vs −0,052R — the worst fee-adjusted figure in the whole addendum). Trades 162 vs 196.
- What the EMA100 filter blocked averaged **+0,256–0,283R** — far ABOVE
  what it kept (+0,037–0,135R). The same pattern as the 4H50 filter in
  Grid A: the slow filter discards trades that are BETTER than the ones it keeps.
  The most damaging is the 1D100 filter: D2 (only changing 1D50 → 1D100)
  falls to +0,041R; D3 (only changing 4H50 → 4H100) is still +0,122R.
- D1 (4H100 alone) +0,135R vs B2 (4H50, +0,153R): difference −0,018R, noise —
  the 4H100 filter is no better than 4H50, only fewer trades
  (355 vs 373).

### A.4 5-day sample estimate (§5.2 method: live/backtest calibration 3,5x; net −12,5%)

| Variant | Trades/day (backtest) | Closed in 5 days (net) | CI95 of avg R at that n |
|---|---|---|---|
| B1 EMA21 (T2-3) | 2,36 | ~36 | ±0,48R |
| C1 EMA34 | 1,96 | ~30 | ±0,53R |
| C6 EMA30 | 2,08 | ~32 | ±0,51R |
| B5 EMA21+4H50+1D50 (T2-4b) | 0,64 | ~10 | ±0,92R |
| C5 EMA34+4H100+1D100 | 0,43 | ~7 | ±1,12R |
| **D4 EMA21+4H100+1D100** | 0,53 | **~8** | **±1,01R** |

EMA34 and EMA100 both shrink the 1H group's already-small sample.
D4 in 5 days only ~8 closed with CI ±1,01R — practically nothing can be
concluded; C5 is even worse (~7 closed, CI ±1,12R). Even
in 10 days, D4 only ~16 closed (CI ±0,72R) vs B5 ~20 (CI ±0,64R).

### A.5 Firm recommendations

1. **1H group entry: STAY EMA21. Do NOT move to EMA34 (or EMA30).**
   Reasons: EMA34 gives lower avg R (−0,042R vs B1), −17% trades,
   and chronological MDD almost 2x (30,7R vs 16,7R). EMA30 is no different from
   B1 except fewer trades. Not one entry variant
   beats B1 on any measure. The Fibonacci reference (34) is real,
   but the backtest evidence rejects it for this method — "standard" does not mean
   "better". Melatix's goal (somewhat tamer 1H group signals) is ALREADY
   achieved just by switching TF: EMA21 1H = 2,36 trades/day vs the 15M entry
   ~12,6 trades/day in the same backtest.
2. **T2-4b filter: STAY EMA50 (4H and 1D). Do NOT move to EMA100 —
   in part or in full.** Reasons: D4 (+0,037R) is worse than B5
   (+0,087R) in avg R, WR, PF, and fee-adjusted result; the EMA100 filter discards
   +0,26–0,28R trades while keeping +0,04–0,14R trades; the 5-day sample shrinks
   10 → ~8 closed. Changing 1D50 → 1D100 alone (D2, +0,041R) is already enough
   to damage 4b; changing 4H alone (D3, +0,122R) does not help.
   T2-4b remains the weakest variant — accepted from the start (§5.2): its value
   is in the paired comparison 4b vs 4a, not in a standalone verdict.
3. **One exception noted but NOT recommended as a
   replacement:** C3 (EMA34 + 4H12) = +0,211R with the best fee-adjusted result
   (+0,190R) and the only filter that discards below-average trades
   (+0,114R blocked vs +0,211R kept). But C3 does not beat B3
   (EMA21 + 4H12, +0,266R) and does not beat B1 — so there is no reason
   to switch the entry to EMA34 for C3's sake. If Melatix wants one additional probe
   for the 4H12 filter in the 1H group, that variant is B3 (already in the study),
   not C3.
4. **No addendum variant qualifies as a replacement for the study design.**
   The Test #2 design in §10–§11 is UNCHANGED: T2-3 EMA21, T2-4a 4H50,
   T2-4b 4H50+1D50. This addendum CLOSES the EMA34 and EMA100 questions with
   evidence, it does not open new variants. Test #2 implementation still awaits
   Melatix's decision on the study + this addendum.

*— End of addendum. Implementation decision awaits Melatix. —*

---

## Addendum 27 Nov 2026 22:56 WIB — Design revision of T2-2a: 4H filter → 1H filter (Melatix's decision)

**Background:** At the 22:04 WIB recap, T2-2a and T2-2b recorded exactly the same
interim result (20 closed, −2,0R). The 22:30 WIB check proved both were indeed
applied correctly (MOODENG short 13:30 was blocked by `mtf-1h` in 2b and
`mtf-4h` in 2a) — the identical result happened because, of 26 signals, the 1H filter had only once
rejected one, and that signal was also rejected by 4H (0 distinguishing cases). Melatix then
asked whether T2-2a should be 1H, and explained the logic: the intended pattern is [lower-TF only, lower-TF + higher-TF],
i.e. [1H, 1H+4H] in the 15M group and [4H, 4H+1D] in the 1H group. The initial design
([4H, 1H+4H]) was wrong in this respect because 4H is more dominant, making both
variants too similar. Melatix approved the change + restart ("restart is fine").

**Changes (ONLY T2-2a; other variants unchanged):**
- T2-2a: filter [4H EMA50] → **[1H EMA50]** (0,25% buffer stays).
- T2-2b stays [1H EMA50 + 4H EMA50]. New 15M group pattern: [1H, 1H+4H],
  parallel to the 1H group [4H, 4H+1D].
- The §9.a comparisons change: 2a vs 1b = 1H filter effect; 2b vs 2a = effect of
  adding the 4H filter on top of 1H. The subset structure 2b ⊂ 2a ⊂ 1b still holds.

**Handling of v1 data (4H filter, ran 27 Nov 09:31–22:56 WIB):**
- Ledger archived: `mk-method-test2/ledger_T2-2a_v1_4H_20261127.json`
  (22 positions: 20 closed −2,0R + 2 pending GIGADEV/MINIMAX signals 22:30
  closed expired 0R at shutdown). V1 data is NOT merged into the v2 evaluation.
- Space method 14 archived; new v2 method = id 15
  (`test-2-t2-2a-v2-mk-15m-mtf-1h-ema50-buffer`).
- Ledger `ledger_T2-2a.json` reset to empty; 18 T2-2a dedup keys removed from
  `signals_state_15M.json`.
- Crons updated: `mk-test2-15m-scan` (new 2a slug/id), `test2-hourly-recap`
  (id 15), `mk-test2-15m-eval` (id 15 + new comparisons + v1 note
  excluded). The scan cron was paused ~22:55–23:00 WIB during the change,
  then re-enabled.
- T2-2a v2 starts ~23:00 WIB 27 Nov; the 15M group evaluation remains 30 Nov 22:00 WIB,
  so the v2 sample is ~2,5 days (shorter than the other variants). If the
  §6.3 extension criteria are met for 2a, the evaluation reports it and Melatix
  decides — not automatic.

**Honesty note:** the 1H-only filter as a standalone variant in the 15M group
was never backtested separately in this study (what was backtested is
the 1H filter as part of a combination, and the 1H-EMA50 filter of test #1 #2).
V2 is a pure forward test; there is no backtest support claimed for it.
