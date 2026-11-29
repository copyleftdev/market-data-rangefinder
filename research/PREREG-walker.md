# Pre-registration: Jev link walker for the freshness crawler

Written 2026-11-29, before any Jev walk was run.

## Question

When a watched pricing page moves, can Jev find it again by choosing links better than a keyword rule?

## Setup

- Watched sources: the 15 in `tools/crawl/watch.json`. **Eligible** means the source's own URL passes all its checks on the day of the run, so a target exists.
- Simulated move: each walk starts at the source's `root` (usually the vendor homepage), not at its URL.
- A walk **hits** if within 2 hops it reaches a page where every check for that source passes.
- Candidates per hop: the first 63 unique same-site links on the page, the same set for both walkers.
- Baseline (`keyword`): pick the link whose text plus URL contains the most of: pricing, price, fees, plans, market data, market-data, subscriptions, faq, websocket. Ties go to the first.
- `jev`: `jev-latest` through `api.typesafe.ai/v1/systemone`, one `choice` question per hop over the 63 links plus `none`.
- One run with no tuning between the two arms. Results go to `research/walk-eval.json`.

## Gates (all three must pass for Jev to be the deployed walker)

- **W1:** Jev hits ≥ 8 of the eligible sources (more than half).
- **W2:** Jev hits strictly more sources than the keyword baseline.
- **W3:** the whole eval costs under $0.05 in Jev input tokens.

If any gate fails, the CD workflow uses the keyword walker and Jev stays off. The secret can still be stored for a later round. Whatever the walker finds is only a suggestion in a review issue; the walker never changes a price.
