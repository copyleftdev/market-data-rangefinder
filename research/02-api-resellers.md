# API resellers — fetched 2026-11-28 from official pricing pages

Key finding: none of these gives consolidated SIP + NBBO under ~$150/mo; all are single-venue, partial, or REST quote.

| Provider / plan | $/mo monthly · annual-eq | Freshness (US stocks) | Delivery | Depth | Limits |
|---|---|---|---|---|---|
| Finnhub Free | 0 | real-time trades, feed unnamed | WS+REST | trades | 60/min, WS 50 sym |
| Finnhub US Basic | 49.99, billed quarterly | "US Full SIP" per docs title (unverified per tier) | WS+REST | trades only, tick hist 5y | 150/min, WS 250 sym |
| Finnhub US Standard | 129.99 quarterly | same | WS+REST | trades, tick 10y | WS unlimited |
| Twelve Data Grow | 29/49/79 · 24/41/66 | default feed ~5% of volume | REST (WS trial) | price | 55–377 credits/min |
| Twelve Data Pro | 99 · 82 | same ~5% feed | REST+WS | price | WS 500 credits |
| Tiingo Power | 30 · 25 | IEX real-time single venue | REST+WS firehose (IEX+crypto) | IEX | 10k/hr, 40GB/mo |
| FMP Starter/Premium/Ultimate | 29/69/139 · 19/49/99 | "real-time", feed unnamed | REST; WS unverified | quote | 300–3000/min |
| EODHD All-World Extended | 29.99 · 24.99 | WS real-time Cboe EDGX single venue; REST 15–20m delayed | WS+REST | trades + EDGX top of book (not NBBO) | WS 50 sym |
| EODHD All-in-One | 99.99 · 83.33 | same | same | same | 50 sym |
| EODHD US options add-on | +29.99 | not stated | REST | — | — |
| Alpha Vantage Premium | 49.99/99.99/149.99 · 41.6/83.3/125 | realtime via separate entitlement, cost not public | REST only | quotes | 75–300/min |
| Intrinio Individual | 150 | proprietary "EquitiesEdge" | API/WS | tick; OptionsEdge greeks | personal only |

Futures: none. Options: Alpha Vantage (entitlement), Intrinio, EODHD add-on, Twelve Data Pro (ETF only).

URLs: finnhub.io/pricing, twelvedata.com/pricing, tiingo.com/about/pricing,
site.financialmodelingprep.com/pricing-plans, eodhd.com/pricing, alphavantage.co/premium, intrinio.com/pricing
