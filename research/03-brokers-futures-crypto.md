# Brokers, futures, crypto — fetched 2026-11-28

| Product | $/mo non-pro | Conditions | Freshness | Depth |
|---|---|---|---|---|
| IBKR US Securities Snapshot & Futures Value Bundle | 10 (+$0.01/snapshot) | waived at ≥$30 commissions/mo; $500 equity; not on Lite | stock snapshots; CME-group top of book streaming 250ms | L1 |
| IBKR US Equity & Options Add-On Streaming | 4.50 | needs $10 bundle | stocks 250ms, options 100ms aggregated | L1 |
| IBKR NASDAQ TotalView | 16.50 | needs networks A/B/C | unsampled | full book, 3 depth reqs |
| IBKR OPRA standalone | 1.50 | waived >$20 commissions | 100ms | L1 |
| IBKR CME/CBOT/NYMEX/COMEX L1 | 1.55 each | waived >$20 | 250ms | L1 |
| IBKR CME-group L2 | 12.10 each | | unsampled | L2 |
| IBKR US Futures Value Bundle PLUS | 5 | needs $10 bundle | unsampled | L2 all 4 CME exch |
| IBKR tick-by-tick | — | 5% of lines (5 at 100 lines), no options | true tick | — |
| IBKR forex | 0 | | 5ms | — |
| Schwab Trader API | 0 (UNVERIFIED, docs behind login) | account | snapshots | L1 + NASDAQ/NYSE book |
| Tradier brokerage API | 0 | account, $0 min, $50/yr inactivity | real-time consolidated, tick events | L1 only, 1 session |
| Tastytrade DXLink | non-pro believed 0 (UNVERIFIED) | funded account | configurable aggregation | L1 + T&S |
| AMP CQG/Rithmic CME L2 / L1 bundle | 45 / 15 | ≥$100 equity | tick | L2/L1 |
| AMP Rithmic R\|API+ | 125 flat + data | | µs | — |
| NinjaTrader CME L1 / L2 | 12 (free if funded) / 48 | API cost not checked | | |
| CME base fee (June 2026 list) | L1 1.55/exch (4.65 bundle), L2 12.10/exch (36.50 bundle) | Jan 2027 ~+3.5% | | |
| CME non-display Cat A | 457/licensee | whether retail FCMs pass this to API algos is UNVERIFIED | | |
| Coinbase Advanced / Exchange WS | 0 | level2_batch 50ms no auth; full level2/level3 need auth | | L2/L3 |
| Kraken WS v2 | 0 | public | streaming | L2 to 1000, L3 auth |
| Binance.US | 0 | public | trades RT, depth 100ms | L2 |
| Kalshi WS | no fee published | auth required | snapshot + deltas | full book |

Sources: interactivebrokers.com/en/pricing/market-data-pricing.php + TWS API docs; cmegroup.com june-2026-market-data-fee-list.pdf;
ampfutures.com exchange-data-fees, r-api-plus; ninjatrader.com/pricing/account-fees; docs.tradier.com; developer.tastytrade.com;
docs.cdp.coinbase.com; docs.kraken.com; docs.binance.us; docs.kalshi.com.
