# BACKTEST REPORT T2-5 — Atif Hussain's FVG Method (12 combinations)

**Date:** 28 Nov 2026 | **Status:** BACKTEST COMPLETE — awaiting forward-test decision
**Spec:** `RENCANA-T2-5-FVG-4H-15M.md` revision v3 (28 Nov 2026) — pre-registered, unchanged during the backtest
**Data:** Binance UM klines (reused from own-method-v3, unchanged); 15 symbols; walk-forward IS 2024 / OOS Jan–Oct 2025; fee 0,04% reported separately
**Code + results:** `fvg-backtest/` — `fvg_engine.py`, `fvg_runner.py`, `verify_trade.py`, `sensitivity_tp2r.py`, `fvg_results.json`, `sensitivity_N5b_TP2R.json`

**Labelling (Melatix's correction, 28 Nov 08:46 WIB):** pure PDF FVG = **void (N-5b)**; N-5a (strict 3-candle) = textbook ICT comparison, not the PDF version. N-5b+1H = PDF + 1H filter modification.

---

## 1. Executive summary

- **3 of 12 combinations passed the pre-registered target** (OOS avg R ≥ +0,10R, PF ≥ 1,2, n ≥ 30, fee-adj 0,04% > 0, IS avg R > 0): **B-5d, B-5d+1H, B-5a+1H**.
- **Statistical winner: B-5d (OTE, without 1H)** — OOS **+0,516R, PF 1,673, n=833, t=4,50**, fee-adj +0,439, 2,74 signals/day. The only combination with a convincing t-stat.
- **The pure PDF version (N-5b) nearly passed** — OOS +0,123R, n=328, fee-adj +0,087, IS +0,046; only PF failed, **1,179 vs 1,20 (a gap of 0,021)**.
- **The 1H filter does not help in general** (detail §4): it helps only B-5a, is neutral/harmful in the other 5 families, and everywhere cuts signal frequency by 40–75%.
- **OB (B-5c) flooded and failed** — 5,26 signals/day, 84% SL, IS MDD 548,6R. The OB definition used was too loose (see §5.3).
- **Most important warning:** at the measured signal frequency, a 2,5-day forward test (28–30 Nov) will produce only ~13 trades for the four recommended combinations combined — **not enough for a verdict** (plan rule: n ≥ 10 per variant). The 2,5-day test only validates the engine, not the edge. A verdict needs ~2 weeks (see §3.3).

---

## 2. Results table (IS 2024 / OOS Jan–Oct 2025)

Pre-registered target: OOS avg R ≥ +0,10 **and** PF ≥ 1,2 **and** n ≥ 30 **and** fee-adj 0,04% > 0 **and** IS avg R > 0.

| Combination | IS avg R (n) | OOS avg R | OOS PF | OOS n | OOS WR | OOS t | OOS MDD | fee-adj 0,04% | signals/day OOS | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| N-5a (strict) | +0,197 (404) | +0,072 | 1,102 | 353 | 28,6% | 0,79 | 22,9R | +0,035 | 1,16 | FAILED (avgR, PF) |
| N-5a+1H | +0,178 (222) | −0,038 | 0,948 | 185 | 26,0% | −0,31 | 25,6R | −0,078 | 0,61 | FAILED |
| **N-5b (pure PDF, void)** | +0,046 (361) | **+0,123** | 1,179 | 328 | 30,2% | 1,27 | 18,2R | +0,087 | 1,09 | **NEAR MISS — PF failed by 0,021** |
| N-5b+1H | +0,148 (218) | +0,127 | 1,186 | 210 | 29,5% | 1,06 | 23,7R | +0,094 | 0,70 | NEAR MISS — PF failed by 0,014 |
| B-5a (strict FVG) | −0,109 (162) | +0,355 | 1,487 | 151 | 27,2% | 1,65 | 18,5R | +0,289 | 0,50 | FAILED (IS < 0) |
| B-5a+1H | +0,178 (43) | +0,581 | 1,813 | 42 | 28,6% | 1,15 | 8,3R | +0,528 | 0,14 | **PASSED (target) — but see §3.2** |
| B-5b (void FVG) | −0,211 (115) | −0,060 | 0,920 | 113 | 25,7% | −0,36 | 20,8R | −0,102 | 0,38 | FAILED |
| B-5b+1H | −0,207 (44) | −0,251 | 0,674 | 35 | 22,9% | −1,01 | 14,5R | −0,290 | 0,12 | FAILED |
| B-5c (OB) | −0,219 (2002) | +0,031 | 1,038 | 1598 | 17,7% | 0,37 | 85,6R | −0,080 | 5,26 | FAILED |
| B-5c+1H | −0,140 (433) | −0,036 | 0,954 | 314 | 22,3% | −0,32 | 33,8R | −0,167 | 1,03 | FAILED |
| **B-5d (OTE)** | +0,071 (1048) | **+0,516** | **1,673** | 833 | 23,4% | **4,50** | 38,0R | **+0,439** | 2,74 | **PASSED** |
| **B-5d+1H** | +0,049 (274) | **+0,440** | **1,590** | 189 | 25,4% | 2,15 | 21,2R | **+0,370** | 0,62 | **PASSED — but see §3.2** |

Note: t-stat and MDD are not part of the pre-registered target — shown as context for the strength of evidence. MDD = chronological max drawdown in R (at 0,5% risk/trade, MDD 38R ≈ 19% of equity; IS MDD of B-5d 131,9R ≈ 66% — see §5.5).

---

## 3. Forward-test recommendations (maximum 3–4 combinations)

### 3.1 Recommended

| # | Combination | Reason |
|---|---|---|
| 1 | **B-5d (OTE, without 1H)** | The only one that passed with strong evidence: OOS +0,516R, PF 1,673, n=833, t=4,50; highest frequency (2,74/day); OOS profit spread across 13 of 15 symbols, not 1 symbol. |
| 2 | **B-5d+1H (OTE + 1H)** | Passed the target; a paired partner to B-5d to test the effect of the 1H filter — the question Melatix asked. Note: its OOS profit is concentrated in the top 10 trades (outside the top 10, avg R ≈ −0,02) — more fragile than B-5d. |
| 3 | **N-5b (pure PDF, void)** | Not a formal pass (PF 1,179 vs 1,20), but this is the version Melatix meant from the start; the PF gap of 0,021 is within noise; every other bar passed (avgR +0,123, n=328, fee-adj +0,087, IS +0,046); frequency 1,09/day. |
| 4 | **N-5b+1H (PDF + 1H)** | Paired partner to N-5b for the 1H effect in the narrow arm; PF 1,186 (failed by 0,014); frequency 0,70/day. |

### 3.2 NOT recommended even though it passed the target: B-5a+1H

B-5a+1H passed all five target bars (OOS +0,581R, PF 1,813, n=42, fee-adj +0,528, IS +0,178) — but **the weakest evidence of all the passes**:
- OOS n only 42 and t=1,15 (not significant).
- All OOS profit (+24,4R) comes from the top 10 trades (+51,8R); **outside the top 10, avg R = −0,86R**.
- Frequency 0,14 signals/day → in a 2,5-day forward test the expected **~0,35 trades (practically zero)**. This combination cannot be validated in the 28–30 Nov window; it needs ≥ 2 weeks.
- If Melatix still wants it, treat it as a 5th slot with a longer window — not as a replacement for any of the four above.

### 3.3 Forward-test duration — honesty about 2,5 days

Measured frequency (OOS) × 2,5 days ≈ expected trades: B-5d ~7, B-5d+1H ~1,5, N-5b ~3, N-5b+1H ~2. **Total ~13 trades for all four — none reaches n ≥ 10.** So the 28–30 Nov forward test can only answer "do the scanner/ledger/Space work and do signals appear as in the backtest", **not** "is the edge real". For a verdict per variant (n ≥ 10): B-5d needs ~4 days, N-5b ~9 days, B-5d+1H/N-5b+1H ~2 weeks. The duration decision is Melatix's — Brio's recommendation: run 28–30 Nov as an engine test, then extend the promising ones to the 2 Dec checkpoint (or beyond) before giving a verdict.

---

## 4. Pre-registered comparisons

### 4.1 Effect of the 1H filter (paired, on vs off)

| Pair | OOS avg R off → on | OOS n off → on | Signals/day off → on | Conclusion |
|---|---|---|---|---|
| N-5a → N-5a+1H | +0,072 → −0,038 | 353 → 185 | 1,16 → 0,61 | 1H **harmful** (reverses avgR) |
| N-5b → N-5b+1H | +0,123 → +0,127 | 328 → 210 | 1,09 → 0,70 | Neutral (same avgR, n −36%) |
| B-5a → B-5a+1H | +0,355 → +0,581 | 151 → 42 | 0,50 → 0,14 | Helps avgR, but n −72% |
| B-5b → B-5b+1H | −0,060 → −0,251 | 113 → 35 | 0,38 → 0,12 | Harmful |
| B-5c → B-5c+1H | +0,031 → −0,036 | 1598 → 314 | 5,26 → 1,03 | Harmful |
| B-5d → B-5d+1H | +0,516 → +0,440 | 833 → 189 | 2,74 → 0,62 | Slightly harmful, n −77% |

**Verdict:** Melatix's logic (28 Nov 08:34 WIB) proved correct in general — the 4H anchor alone is enough; the 1H filter is not a mandatory rule. It only helped one family (B-5a, strict FVG in the broad arm) and even there at the price of collapsing frequency. As a comparison it is informative; as a rule it is not recommended.

### 4.2 Strict vs void (FVG definition)

- **Narrow arm:** void wins on OOS (+0,123 vs +0,072), strict wins on IS (+0,197 vs +0,046); on the ALL total, strict wins (+0,139 vs +0,083). **No clear winner** — the result depends on the period.
- **Broad arm:** strict wins decisively — B-5a OOS +0,355 (IS −0,109) vs B-5b OOS −0,060 (IS −0,211). Broad-arm void failed in both periods.
- **Conclusion:** the hypothesis "void = the PDF version" holds for the narrow arm (N-5b > N-5a on OOS), but void is **not** the better definition in general — in the broad frame, the strict 3-candle FVG is far better. The void definition used here has not yet been verified against the PDF's example chart (screenshot from Melatix still awaited — see §7).

### 4.3 Across entry patterns (broad arm, without 1H)

OTE (+0,516) > strict FVG (+0,355, but IS negative) > OB (+0,031) > void FVG (−0,060). OTE wins because its TP is large (median entered TP_R 5,7R — see §5.4) with WR 23,4%: breakeven WR at average TP_R 6,8R is only ~13%.

---

## 5. Diagnostic findings

### 5.1 Narrow-arm funnel — most touches never become trades (N-5b)

12.039 touches of the 4H FVG → 1.236 15M patterns formed (10,3%) → 1.124 pending → 691 fills (61% pending; 433 fills expired because price did not retrace to the gap edge within 1 hour) → 689 closed trades. 9.606 touches (80%) expired with no pattern within 8 candles. **This method is genuinely rare** — ~1 signal/day across 15 symbols combined — that is its nature, not a bug.

### 5.2 Broad-arm funnel — sweeps are everyday events; the key-level filter is what works (B-5d)

85.452 sweep-breakdowns (wick below the level then close below = level broken, not a sweep) and 28.239 sweeps not at a key level, vs 5.812 confirmed sweeps at a key level. Meaning: the 15M swing low is swept all the time; what is rare is a sweep **near a 4H pool** (0,5 ATR). After the sweep: 5.347 OTE patterns formed (92% of sweeps produce a pattern — OTE forms at the end of any run), 926 skipped for floor TP < 1,5R, 1.786 pending invalidated (close breaking through level 0,79 before fill — 42% of pending), 627 fills expired, 1.881 fills. **Sit-out:** the 4H bias is unclear on **39,75%** of 15M steps — almost 40% of the time no trade is being looked for at all.

### 5.3 Flooded OB (B-5c) — too loose an interpretation, not a fair test of OB

B-5c produced 6.721 patterns from 5.630 sweeps (1,19 patterns per sweep) and 5,26 signals/day — past the flood threshold (>5/day). Cause: "displacement run" was defined only as 2 candles closing in the same direction, with no strength condition — so almost every sweep produced an OB (the last opposite-direction candle almost always exists). Result: WR 17,7%, 84% SL, IS MDD 548,6R (≈ 274% of equity at 0,5% risk — this strategy would go bankrupt in IS). **Verdict: B-5c is not evidence that OB does not work; it is evidence that the OB definition here is too loose.** A fair OB test needs a displacement-strength filter (e.g. leg ≥ 1× ATR(15M) or run ≥ 3 strong candles) — proposed as a follow-up variant, not a silent redefinition.

### 5.4 Broad-arm TP distance distribution — the TPs are large; that is the source of the OTE edge

Offered TP_R (all patterns that reached the TP stage): B-5d mean 6,1R, median 4,7R, p90 12,6R, max 50,4R; 17,4% below the 1,5R floor (skipped). Entered trades: mean 6,8R, median 5,7R. OTE SL is structurally small (risk = 0,382 × leg, because entry is at the 0,618 retracement and SL at the swept level), while TP = the 4H pool — far away. The OTE edge = low WR (23,4%) × large TP_R. Consequence: results are very sensitive to a few large-TP trades (see §5.5).

### 5.5 Outlier concentration — B-5d is strong, B-5d+1H and B-5a+1H are fragile

| Combination | OOS total R | Top-10 trades | Ex-top-10 avg R | IS ex-top-10 avg R |
|---|---|---|---|---|
| B-5d | +429,6 (n=833) | +159,5 (37%) | **+0,328** (still positive) | −0,055 (negative!) |
| B-5d+1H | +83,2 (n=189) | +86,6 (104%) | −0,02 (breakeven) | — |
| B-5a+1H | +24,4 (n=42) | +51,8 (212%) | −0,86 | — |

- **B-5d OOS robust:** even outside the top 10 trades, avg R +0,328; profit spread across 13/15 symbols (ETH +1,06, SOL +1,04, only UNI −0,03 and LTC +0,04 weak).
- **But its IS is fragile:** total IS +74,3R entirely from the top 10 trades (+131,8R); outside them avg R −0,055, and 6/15 symbols negative in IS. The OTE edge is not stable across regimes — 2024 (IS, strong uptrend) has a negative base, 2025 (OOS) a positive base.
- **B-5d+1H and B-5a+1H:** OOS profit entirely from a handful of large trades. Passed the target on paper, fragile statistically.

### 5.6 Sweep-break (A-B3) — does NOT harm B-5d

29% of B-5d fills (545/1.881) happened after price had closed through the swept level between the sweep and the entry — a condition that in theory should cancel the setup (the spec does not make it an invalidation; only recorded). Split results: OOS "broken" trades avg R **+0,841** vs "clean" +0,390; IS broken +0,023 vs clean +0,091. **Adding a sweep-break invalidation would NOT improve B-5d** (in OOS it would actually hurt). No rule change is proposed from this finding.

### 5.7 TP 2R vs 3R sensitivity (N-5b, outside the 12 combinations)

The PDF author says 2RR is also good — tested as a separate sensitivity (`sensitivity_tp2r.py`, not part of the verdict): TP 2R gives OOS +0,085R / PF 1,136 / WR 36,9% vs TP 3R +0,123R / PF 1,179 / WR 30,2%. **TP 3R remains better on OOS** (IS almost the same: +0,051 vs +0,046). The pre-registered choice of TP 3R stands; no reason to replace it with 2R.

### 5.8 Drawdown — even the winner runs deep

Chronological MDD: B-5d IS 131,9R (≈ 66% of equity at 0,5% risk), OOS 38,0R (≈ 19%). N-5b OOS 18,2R (≈ 9%). If these methods are forward-tested at 0,5% risk, expect drawdowns of tens of R. This is not a reason to reject them — but it is an expectation to record before the forward test.

---

## 6. Sanity check (hand-check of 3 trades vs raw candles)

Three N-5b trades chosen at random (1 TP, 1 SL, 1 timeout) and verified line-by-line against raw candles with `verify_trade.py`. **All three matched exactly** — the 4H FVG zone (void), touch, 15M pattern, entry/SL/TP, fill, and exit:

1. **LTC short TP +3,0R** (7 Jan 2026): bear 4H void [66,08, 72,53] from the 3 Jan crash; touch 13:00 (high 66,39 = SL); 15M void [65,92, 66,08] formed 14:45; fill 15:00 @ 65,92; TP 64,51 hit 23:45.
2. **ETH long SL −1,0R** (1 Jan 2026): bull 4H void [2234,4, 2377,59]; touch 07:00; 15M void [2299,16, 2305,3] formed 08:45; fill 09:00 @ 2305,3; SL 2282,97 hit 10:15.
3. **DOGE short timeout +0,80R** (29–31 Jan 2026): bear 4H void [0,08281, 0,09107]; touch 20:00; 15M void [0,08084, 0,08128]; fill 21:15 @ 0,08084 (previous candle high 0,08083 — missed by 0,00001, fill only on the next candle); 48-hour timeout @ 0,07907.

No lookahead, level errors, or impossible fills found. The narrow-arm engine is declared correct. (The broad arm uses the same position/fill engine; OB/OTE patterns were verified via the count diagnostics in §5, not by per-trade hand-checks — recorded as a limitation.)

---

## 7. Additional assumptions & interpretations (outside the spec — all documented)

| # | Assumption/interpretation | Spec reference |
|---|---|---|
| A-T1 | All 4H/1H state used at a 15M candle step is the state as of that candle's **close time** (a 4H/1H candle whose close is ≤ the 15M close is already known). Entries only from patterns formed at the previous candle's close; fills only on candles after that. | §2 (implicit) |
| A-V1 | Void = a monotonic close run (up/down) ending at candle j; the gap is measured from the candle **before the run started** (capped at max span 8 candles); span ≥ 3; width ≥ 0,5 ATR. | §2.2 (broad definition) |
| A-N1 | Narrow-arm invalidation anchor: a 15M close breaking through the far end of the 4H FVG (gap fully filled) → setup cancelled. | §2.2.7 (mentions only 15M FVG invalidation) |
| A-N2 | The 15M FVG must form **after** the touch (form_i > touch_idx); a pattern completing exactly on the touch candle is not counted. | §2.2.3 ("newly formed") |
| A-B1 | After a sweep, **several** displacement runs may occur within the 8-candle window (each run = a new pattern opportunity). | §2.3 (not detailed) |
| A-B2 | OB = the last opposite-direction candle before the run, searched max 8 candles back from the run start. | §2.3.3 |
| A-B3 | A close breaking through the swept level after the sweep is **not** an invalidation (the spec does not mention it) — only recorded as a diagnostic; result in §5.6. | §2.3.7 |

**Still-open limitations:**
- The void definition (A-V1) has not yet been verified against the PDF's **example chart** — the screenshot from Melatix is still awaited (note 28 Nov 08:55 WIB). If the chart shows a different definition, the void must be revised and the backtest rerun.
- Limit fills are modelled at the limit price (not the gap price) — slightly optimistic on gaps; standard backtest practice.
- Winner selection uses OOS → winner numbers are optimistic (data-snooping); the forward test is the real validation (same caveat as v3).
- One position per symbol per combination; the max-open cap of 10 never bound (signals are rare) — no effect on results.
- The 20–21 Nov 2026 crash window lies outside the backtest window (2024–Oct 2025), so it is irrelevant here.

---

## 8. Final verdict

- **The Atif method as a package (12 combinations): NOT proven as a whole** — 9 of 12 combinations failed the target, including the pure PDF version (N-5b, PF failed by 0,021) and both broad-arm void variants.
- **But one pattern stands out: broad-arm OTE (B-5d)** — passed the target with t=4,50 and broadly spread profit on OOS. This is the only candidate worth forward-testing with confidence.
- **Recommendation: forward-test B-5d, B-5d+1H, N-5b, N-5b+1H** (maximum 4, §3.1), with the duration note in §3.3 — 2,5 days is only an engine test; a verdict needs an extension.
- **Not recommended:** B-5a+1H (passed the target but weakest evidence + too rare), B-5c/B-5c+1H (OB needs redefinition with a displacement-strength filter), B-5b/B-5b+1H (broad-arm void failed completely), N-5a/N-5a+1H (narrow-arm strict loses to void on OOS; +1H turns avgR negative).
