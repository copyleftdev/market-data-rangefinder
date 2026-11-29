# Results: Jev link walker, round 1 (2026-11-29)

Pre-registration: `PREREG-walker.md`. Raw trails: `walk-eval.json`. One run, no tuning.

| | Keyword baseline | Jev (`jev-1.14.0`) |
|---|---|---|
| Hits out of 15 eligible | 4 | 4 |
| Sources hit | tradier-pricing, alpaca-data, finnhub, kalshi | tradier-pricing, massive-stocks, databento, amp-data |
| Jev calls / input tokens / cost | — | 25 / 42,519 / $0.0018 |

| Gate | Needed | Result |
|---|---|---|
| W1 | Jev ≥ 8 of 15 | 4: **FAIL** |
| W2 | Jev > keyword | 4 = 4: **FAIL** |
| W3 | cost < $0.05 | $0.0018: pass |

**Decision:** Jev is not the deployed walker. The workflow defaults to `keyword`. Jev can be
switched on with the repo variable `CRAWL_WALKER=jev`; the key is stored as the
`TYPESAFE_API_KEY` Actions secret.

Notes, not used to change the decision:
- The two walkers hit different sources, with only one in common, so together they found 7.
  A keyword-first walker with Jev as fallback would need its own pre-registration.
- Three sources are hard for any walker in this harness. ThetaData's stock prices need a tab click
  that walks don't perform. Massive's product pages differ only by query string. IBKR's homepage has
  more than 63 same-site links, so the cut-off may drop the pricing link.
