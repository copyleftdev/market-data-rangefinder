# Market Data Rangefinder

Set a monthly budget and the markets you trade. The page returns the freshest real-time
market-data stack that fits, picked from 25 plans across Databento, Massive, Alpaca, ThetaData,
Interactive Brokers, Tradier, AMP/Rithmic, Finnhub, Coinbase, Kraken and Kalshi.

**Live page:** https://copyleftdev.github.io/market-data-rangefinder/

Prices were read from each vendor's official page on **2026-11-28**. They change, so check
the source page before you subscribe. Nothing here is financial advice.

## How it works

- `plans.json` holds each plan's price expression (like `50/12` or `199*8/10`), what it covers
  (14 capabilities across stocks, options, futures, crypto, FX and Kalshi), and its freshness grade.
- `tools/build_data.py` evaluates every price exactly with [bento-calc](https://github.com/copyleftdev/bento-calc)
  and stores it as an integer number of 1/300-dollar units in `site/data.json`. The browser
  only adds whole numbers.
- `site/solver.js` runs branch and bound over every plan combination. It maximizes covered weight,
  then minimizes cost, then uses fewer plans, and it respects add-on prerequisites (IBKR TotalView
  needs the streaming bundle, for example).
- `tools/check.py` is the gate. It runs the browser solver against a two-stage mixed-integer program
  solved by `bento-calc linear` on 696 cases: 16 condition sets × 41 budgets, plus 40 seeded random
  need sets. Result: **0 mismatches**.
- `tools/build_site.py` inlines the data and solver into `docs/index.html` (GitHub Pages).

```sh
python3 tools/build_data.py   # exact prices
python3 tools/check.py        # solver gate, must print "0 mismatches"
python3 tools/build_site.py   # docs/index.html
```

`.bento-store` holds bento-calc's hash-chained provenance log for the price computations:
`echo '{"op":"verify"}' | bento-calc --store .bento-store log`.

## Findings (everything selected, annual billing, Databento credit on)

| Budget from | Coverage | Stack change |
|---|---|---|
| $0 | 25/73 | free feeds: Coinbase/Kraken, Kalshi, IBKR forex, Databento credit |
| $5 | 49/73 | + Tradier API (free consolidated L1 ticks; $50/yr inactivity fee worst case) |
| $20 | 61/73 | + IBKR futures L1 and CME depth |
| $41 | 65/73 | + IBKR Nasdaq TotalView |
| $105 | 69/73 | + ThetaData Options Standard (every OPRA NBBO) |
| $264 | 73/73 | + Massive Futures Advanced (futures ticks) |

## Caveats

- CME's June 2026 fee list has a $457/mo non-display (automated use) fee. No retail broker page says it
  applies to an individual's API algo. Ask your broker.
- IBKR stocks and futures arrive as 250ms snapshots (options 100ms). Its depth is unsampled.
- Massive annual prices are computed from its stated 20% discount. Schwab and Tastytrade costs are unverified.
- Capability weights are a judgement. The page lets you switch any of them off.

Research notes with quotes and URLs are in `research/`.

MIT licensed.
