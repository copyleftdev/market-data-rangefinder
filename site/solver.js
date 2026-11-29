// Exact stack solver shared by the page and tools/check.mjs.
// Prices are integers (units of 1/data.unit dollars). Maximize covered weight,
// then minimize cost, then use fewer plans. Branch and bound over all plans.
(function (root) {
  "use strict";

  function priceOf(p, sc) {
    if (p.credit && !sc.credit) return null;          // plan unavailable
    if (sc.waive && p.waivable) return 0;
    const key = (sc.annual ? "annual" : "monthly") + (sc.promo ? "_promo" : "");
    return p.price[key];
  }

  function solve(data, sc, budgetUnits, weights) {
    const caps = Object.keys(data.capabilities);
    const bit = {};
    caps.forEach((c, i) => { bit[c] = i; });
    const w = caps.map((c) => (weights[c] || 0));
    // candidate plans: available and covering at least one weighted cap
    let cands = [];
    for (const p of data.plans) {
      const cost = priceOf(p, sc);
      if (cost === null) continue;
      const mask = p.caps.reduce((m, c) => (w[bit[c]] > 0 ? m | (1 << bit[c]) : m), 0);
      cands.push({ p, cost, mask, req: p.requires || null });
    }
    // keep prerequisites even if they cover nothing weighted; drop other useless plans
    const needed = new Set();
    const byId = Object.fromEntries(cands.map((c) => [c.p.id, c]));
    for (const c of cands) if (c.mask) { let r = c.req; while (r) { needed.add(r); r = byId[r] ? byId[r].req : null; } }
    cands = cands.filter((c) => c.mask || needed.has(c.p.id));
    cands = cands.filter((c) => !c.req || byId[c.req]);
    // prerequisites first, then by weight covered (descending) for good early incumbents
    const depth = (c) => (c.req ? 1 + depth(byId[c.req]) : 0);
    const maskW = (m) => { let s = 0; for (let i = 0; i < w.length; i++) if (m & (1 << i)) s += w[i]; return s; };
    cands.sort((a, b) => depth(a) - depth(b) || maskW(b.mask) - maskW(a.mask) || a.cost - b.cost);
    const n = cands.length;
    const suffix = new Array(n + 1).fill(0);           // union of masks from i onward
    for (let i = n - 1; i >= 0; i--) suffix[i] = suffix[i + 1] | cands[i].mask;

    let best = { score: -1, cost: Infinity, count: Infinity, pick: [] };
    const pick = [];
    const chosen = new Set();
    function better(s, c, k) {
      return s > best.score || (s === best.score && (c < best.cost || (c === best.cost && k < best.count)));
    }
    function dfs(i, mask, cost) {
      const s = maskW(mask);
      if (better(s, cost, pick.length)) best = { score: s, cost, count: pick.length, pick: pick.slice() };
      if (i === n) return;
      const bound = maskW(mask | suffix[i]);
      if (bound < best.score || (bound === best.score && cost >= best.cost)) return;
      const c = cands[i];
      if (cost + c.cost <= budgetUnits && (!c.req || chosen.has(c.req)) && (c.mask & ~mask || needed.has(c.p.id))) {
        pick.push(c); chosen.add(c.p.id);
        dfs(i + 1, mask | c.mask, cost + c.cost);
        pick.pop(); chosen.delete(c.p.id);
      }
      dfs(i + 1, mask, cost);
    }
    dfs(0, 0, 0);
    // drop prerequisites left without a dependent that is chosen and useful
    const ids = new Set(best.pick.map((c) => c.p.id));
    const covered = caps.filter((c) => best.pick.some((x) => x.mask & (1 << bit[c])));
    return {
      score: best.score, cost: best.cost, plans: best.pick.map((c) => ({ plan: c.p, cost: c.cost })),
      covered, missing: caps.filter((c) => w[bit[c]] > 0 && !covered.includes(c)),
      max: w.reduce((a, b) => a + b, 0), ids,
    };
  }

  root.FeedSolver = { solve, priceOf };
})(typeof globalThis !== "undefined" ? globalThis : this);
