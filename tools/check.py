#!/usr/bin/env python3
"""Gate: the page's solver (site/solver.js) must agree with bento-calc's MILP.

For every scenario (billing x waivers x credit x promo = 16) and budgets $0..$400
step $10, plus 40 seeded random capability subsets at random budgets, compare
(best score, cheapest cost at that score). Oracle is two-stage MILP through
`bento-calc linear`:
  stage 1: maximize sum w_c y_c        s.t. y_c <= sum x_p, cost <= budget, x_p <= x_req
  stage 2: minimize cost               s.t. same, and sum w_c y_c >= stage-1 optimum
Exit 1 on any mismatch.
"""
import itertools, json, os, random, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(ROOT, "site", "data.json")))
CAPS = list(DATA["capabilities"])


def price(p, sc):
    if p.get("credit") and not sc["credit"]:
        return None
    if sc["waive"] and p.get("waivable"):
        return 0
    return p["price"][("annual" if sc["annual"] else "monthly") + ("_promo" if sc["promo"] else "")]


def lp(req):
    r = json.loads(subprocess.run(["bento-calc", "linear"], input=json.dumps(req), capture_output=True,
                                  text=True, check=True).stdout)
    assert r["status"] == "optimal", r
    return r


def oracle(sc, budget, weights):
    plans = [(p, price(p, sc)) for p in DATA["plans"]]
    plans = [(p, c) for p, c in plans if c is not None]
    ids = {p["id"]: i for i, (p, _) in enumerate(plans)}
    n, m = len(plans), len(CAPS)
    w = [weights.get(c, 0) for c in CAPS]
    cons = []
    for j, cap in enumerate(CAPS):
        row = [(-1.0 if cap in p["caps"] else 0.0) for p, _ in plans] + [0.0] * m
        row[n + j] = 1.0
        cons.append({"coefficients": row, "relation": "le", "rhs": 0})
    cost_row = [float(c) for _, c in plans] + [0.0] * m
    cons.append({"coefficients": cost_row, "relation": "le", "rhs": float(budget)})
    for p, _ in plans:
        if p.get("requires"):
            row = [0.0] * (n + m)
            row[ids[p["id"]]] = 1.0
            if p["requires"] in ids:
                row[ids[p["requires"]]] = -1.0
            cons.append({"coefficients": row, "relation": "le", "rhs": 0})
    var = [{"kind": "binary"}] * (n + m)
    s1 = lp({"intent": "solve_lp", "direction": "maximize", "objective": [0.0] * n + [float(x) for x in w],
             "variables": var, "constraints": cons, "max_nodes": 200000})
    score = round(s1["objective_value"])
    cons2 = cons + [{"coefficients": [0.0] * n + [float(x) for x in w], "relation": "ge", "rhs": score}]
    s2 = lp({"intent": "solve_lp", "direction": "minimize", "objective": cost_row,
             "variables": var, "constraints": cons2, "max_nodes": 200000})
    return score, round(s2["objective_value"])


def main():
    unit = DATA["unit"]
    full = {c: v["w"] for c, v in DATA["capabilities"].items()}
    cases = []
    for a, wv, cr, pr in itertools.product([False, True], repeat=4):
        sc = {"annual": a, "waive": wv, "credit": cr, "promo": pr}
        for b in range(0, 401, 10):
            cases.append({"sc": sc, "budget": b * unit, "weights": full})
    rng = random.Random(20261128)
    for _ in range(40):
        sub = {c: v for c, v in full.items() if rng.random() < 0.5}
        sc = {k: rng.random() < 0.5 for k in ("annual", "waive", "credit", "promo")}
        cases.append({"sc": sc, "budget": rng.randrange(0, 400 * unit), "weights": sub})
    js = json.loads(subprocess.run(["node", os.path.join(ROOT, "tools", "js_batch.mjs")],
                                   input=json.dumps(cases), capture_output=True, text=True, check=True).stdout)
    bad = 0
    for c, r in zip(cases, js):
        o = oracle(c["sc"], c["budget"], c["weights"])
        if (r["score"], r["cost"]) != o:
            bad += 1
            print("MISMATCH", c["sc"], c["budget"] / unit, "js", (r["score"], r["cost"] / unit), r["plans"],
                  "milp", (o[0], o[1] / unit))
    print(f"{len(cases)} cases, {bad} mismatches")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
