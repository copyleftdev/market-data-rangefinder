# Data vendors — fetched 2026-11-28 (rendered pages via headless Chrome)

| Plan | $/mo monthly · annual-eq | Assets | Freshness | Feed | Depth | History | Limits / license |
|---|---|---|---|---|---|---|---|
| Databento usage-based | per GB, $125 free credit | CME, equities, OPRA, ICE… | historical only | REST/batch | L0–L3 | pay-go | — |
| Databento Standard (per dataset) | 199 | CME Globex | live | raw TCP stream | L1, MBP-10, MBO | L1 12mo, L2/L3 1mo, OHLCV 16y | personal, 2 devices, license incl. |
| Databento Standard | 199 | US Equities Mini | live | stream | L1 only | 8y L0 | no license fees |
| Databento Standard | 199 | OPRA | live | stream | L1 | 13y L0 | license incl. (docs: $1.25/device — conflict) |
| Massive Stocks Starter / Developer | 29 / 79 | stocks | 15-min delayed | REST+WS | aggs / +trades | 5 / 10y | — |
| Massive Stocks Advanced | 199 · ~159 | stocks | real-time | REST+WS | trades+quotes | 20y | non-pro |
| Massive Options Advanced | 199 | OPRA | real-time | REST+WS | trades+quotes, greeks | 5y | non-pro |
| Massive Indices Advanced | 99 | indices | real-time | WS | aggs | 1y | non-pro |
| Massive Currencies Starter | 49 | FX + crypto | real-time | WS | trades, quotes | 10y | — |
| Massive Futures Starter / Developer | 29 / 79 | CME group | 10-min delayed | WS | / +trades, TOB | 2/5y | — |
| Massive Futures Advanced | 199 | CME group | real-time | WS | L1 | 7y | non-pro |
| Alpaca Basic | 0 | stocks (IEX), options indicative | IEX real-time | REST+WS | L1 IEX | since 2016, last 15m restricted | 30 WS sym |
| **Alpaca Algo Trader Plus** | **99** | stocks SIP + OPRA | real-time, all US exchanges | REST+WS | L1 trades/quotes | since 2016, unrestricted | unlimited stock WS sym, 1,000 option quotes, 10k calls/min; Alpaca account |
| ThetaData Options Value | 40 · 32 | OPRA | real-time | REST snapshot | 1-min | 2020 | 2 concurrent |
| ThetaData Options Standard | 80 · 64 | OPRA | real-time | REST+stream | tick, every NBBO | 2016 | 10k quote / 15k trade streams |
| ThetaData Stocks Standard | 80 · 64 | stocks | real-time Nasdaq Basic (not SIP) | REST+stream | trades+quotes | 2016/2020 | 1k streams |
| ThetaData Options/Stocks Pro | 160 · 128 | — | — | full stream | tick | 2012 | — |

Sources: databento.com/pricing, databento.com/docs/portal/live-data.md, massive.com/pricing,
docs.alpaca.markets/docs/about-market-data-api, thetadata.net/pricing (+docs Subscriptions).
Massive annual = 20% off (computed, toggle didn't render). ThetaData code BF2026 15% off until Dec 1.
