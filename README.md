# Real-time market data under $100/mo — survey 2026-11-28

Prices come from official pricing pages read on 2026-11-28 (`research/`). The math is done in bento-calc: exact rational
costs, plus a binary MILP that maximizes weighted capability coverage under the budget (`solve.py`, `plans.json`).
All 194 bento-calc calls are in the hash-chained log at `.bento-store` (`log verify`: all match, chain intact).

## Answer

**Best stack: $40.17/mo, 65 of 69 capability points (no waivers assumed). With ThetaData added: $94.57 (BF2026 code) or $94.17 (IBKR fees waived), 69 of 69.**

| Layer | Source | $/mo | Freshness |
|---|---|---|---|
| US stocks + options L1, tick stream | Tradier brokerage API | 0 (4.17 worst case: $50/yr inactivity fee) | real-time consolidated tick events |
| CME futures L1 | IBKR Snapshot & Futures Value Bundle | 10 (waived at ≥$30 commissions) | 250ms aggregated |
| CME futures depth (all 4 exchanges) | IBKR Futures Value Bundle PLUS | 5 | unsampled |
| Nasdaq TotalView depth | IBKR TotalView (+ $4.50 streaming add-on it needs) | 21 | unsampled, 3 depth requests |
| Forex | IBKR | 0 | 5ms |
| Crypto trades + L2/L3 | Coinbase + Kraken public WebSockets | 0 | streaming (Coinbase 50ms batch without auth) |
| Kalshi book | Kalshi WebSocket | 0 | snapshot + deltas |
| Backtest history (equities, options, futures) | Databento usage-based, $125 one-time credit | 0 | historical; credit expires after 6 months |
| *Add for every-NBBO options + options history* | ThetaData Options Standard, annual | 64 (54.40 with BF2026 code until 2026-12-01) | every OPRA NBBO |

## Scenarios (`results.md`)

| Scenario | $/mo | Score |
|---|---|---|
| S1 worst case, no waivers | 40.17 | 65/69 (missing every-NBBO options) |
| S5 S1 + ThetaData BF2026 code | 94.57 | 69/69 |
| S2 IBKR fees waived by commissions | 94.17 | 69/69 |
| S3 after Databento credit expires | 72.17 | 53/69 (no equity/futures tick history) |
| S4 no Tradier | 100.00 | 63/69 (IBKR stocks are 250ms snapshots) |
| Single-vendor reference: Alpaca Algo Trader Plus | 99 | ~47/69 with the free layers (no futures, no depth) |

## What to know before buying

- **Alpaca Algo Trader Plus ($99) is the simplest single subscription:** SIP + OPRA, unlimited stock symbols,
  history since 2016. It covers no futures and no depth, and the optimizer never picked it because Tradier
  gives the same live L1 for free. Pick it if you'd rather run one account than three.
- **IBKR L1 is snapshots:** 250ms for stocks and futures, 100ms for options. Only its depth is unsampled.
  True tick-by-tick is 5 instruments at the default 100 lines.
- **Freshness ceiling:** under $100 nothing gives CME MBO or true futures ticks. That needs Rithmic
  (~$170 at AMP) or Databento CME ($199).
- **UNVERIFIED risk:** CME's fee list has a $457/mo non-display fee for automated use. No retail
  broker page says it applies to an individual's API algo. Ask IBKR before going live with futures.
- **Unverified items:** Schwab and Tastytrade data costs (docs behind a login), the Finnhub tier's SIP claim,
  and whether the ThetaData code applies to annual billing.
- **Not considered:** the resellers (Finnhub, Twelve Data, Tiingo, FMP, EODHD, Alpha Vantage, Intrinio).
  None sells consolidated SIP + NBBO under ~$150; see `research/02-api-resellers.md`.

## Re-run

    python3 solve.py 100 > results.md
    echo '{"op":"verify"}' | bento-calc --store .bento-store log
