## S1 worst case: no IBKR commission waivers, Databento credit available
budget $100  ->  total $40.17/mo (exact 241/6)  score 65/69

- Tradier brokerage API (Lite): $4.17  [eq_rt, eq_tick, opt_rt]
- IBKR Snapshot & Futures Value Bundle: $10.00  [fut_rt]
- IBKR Equity & Options Streaming Add-On: $4.50  [eq_rt, opt_rt]
- IBKR US Futures Value Bundle PLUS: $5.00  [fut_l2]
- IBKR NASDAQ TotalView: $16.50  [eq_l2]
- IBKR forex: $0.00  [fx_rt]
- Databento historical ($125 one-time credit): $0.00  [fut_hist, eq_hist, opt_hist]
- Coinbase + Kraken public WebSockets: $0.00  [crypto_l2]
- Kalshi WebSocket: $0.00  [kalshi]

missing: opt_tick

## S2 active trader: IBKR fees waived (>= $30/mo commissions)
budget $100  ->  total $94.17/mo (exact 565/6)  score 69/69

- Tradier brokerage API (Lite): $4.17  [eq_rt, eq_tick, opt_rt]
- IBKR Snapshot & Futures Value Bundle: $0.00  [fut_rt]
- IBKR Equity & Options Streaming Add-On: $4.50  [eq_rt, opt_rt]
- IBKR US Futures Value Bundle PLUS: $5.00  [fut_l2]
- IBKR NASDAQ TotalView: $16.50  [eq_l2]
- IBKR forex: $0.00  [fx_rt]
- ThetaData Options Standard (annual): $64.00  [opt_rt, opt_tick, opt_hist]
- Databento historical ($125 one-time credit): $0.00  [fut_hist, eq_hist, opt_hist]
- Coinbase + Kraken public WebSockets: $0.00  [crypto_l2]
- Kalshi WebSocket: $0.00  [kalshi]

missing: none

## S3 steady state after 6 months: no Databento free credit, no waivers
budget $100  ->  total $72.17/mo (exact 433/6)  score 53/69

- Tradier brokerage API (Lite): $4.17  [eq_rt, eq_tick, opt_rt]
- IBKR Snapshot & Futures Value Bundle: $10.00  [fut_rt]
- IBKR Equity & Options Streaming Add-On: $4.50  [eq_rt, opt_rt]
- IBKR US Futures Value Bundle PLUS: $5.00  [fut_l2]
- IBKR NASDAQ TotalView: $16.50  [eq_l2]
- IBKR forex: $0.00  [fx_rt]
- ThetaData Options Value (annual): $32.00  [opt_hist]
- Coinbase + Kraken public WebSockets: $0.00  [crypto_l2]
- Kalshi WebSocket: $0.00  [kalshi]

missing: opt_tick, eq_hist, fut_hist

## S5 S1 + ThetaData BF2026 code (15% off, expires 2026-12-01)
budget $100  ->  total $94.57/mo (exact 2837/30)  score 69/69

- Tradier brokerage API (Lite): $4.17  [eq_rt, eq_tick, opt_rt]
- IBKR Snapshot & Futures Value Bundle: $10.00  [fut_rt]
- IBKR Equity & Options Streaming Add-On: $4.50  [eq_rt, opt_rt]
- IBKR US Futures Value Bundle PLUS: $5.00  [fut_l2]
- IBKR NASDAQ TotalView: $16.50  [eq_l2]
- IBKR forex: $0.00  [fx_rt]
- ThetaData Options Standard (annual): $54.40  [opt_rt, opt_tick, opt_hist]
- Databento historical ($125 one-time credit): $0.00  [fut_hist, eq_hist, opt_hist]
- Coinbase + Kraken public WebSockets: $0.00  [crypto_l2]
- Kalshi WebSocket: $0.00  [kalshi]

missing: none

## S4 one-vendor-for-stocks: no Tradier (single brokerage elsewhere)
budget $100  ->  total $100.00/mo (exact 100)  score 63/69

- IBKR Snapshot & Futures Value Bundle: $10.00  [fut_rt]
- IBKR Equity & Options Streaming Add-On: $4.50  [eq_rt, opt_rt]
- IBKR US Futures Value Bundle PLUS: $5.00  [fut_l2]
- IBKR NASDAQ TotalView: $16.50  [eq_l2]
- IBKR forex: $0.00  [fx_rt]
- ThetaData Options Standard (annual): $64.00  [opt_rt, opt_tick, opt_hist]
- Databento historical ($125 one-time credit): $0.00  [fut_hist, eq_hist, opt_hist]
- Coinbase + Kraken public WebSockets: $0.00  [crypto_l2]
- Kalshi WebSocket: $0.00  [kalshi]

missing: eq_tick

