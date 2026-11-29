#!/usr/bin/env python3
"""Pick the best market-data stack under a budget. All math goes through bento-calc.

1. Each plan's monthly cost (an exact expression like "50/12") -> bento-calc eval (exact rational).
2. Coverage problem -> bento-calc linear (binary MILP):
     maximize  sum_c w_c*y_c - eps*sum_p cost_p*x_p
     s.t.      y_c <= sum_{p covers c} x_p     (a capability counts only if some chosen plan has it)
               sum_p cost_p*x_p <= budget
               x_p <= x_req(p)                  (IBKR add-ons need their base bundle)
3. The chosen stack's total -> bento-calc eval again, exactly.
"""
import ast, json, os, subprocess, sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(HERE, ".bento-store")
ENV = dict(os.environ, BENTO_CALC_STORE=STORE, BENTO_CALC_LOG="1")


def calc(cmd, req):
    out = subprocess.run(["bento-calc", cmd], input=json.dumps(req), capture_output=True,
                         text=True, env=ENV, check=True).stdout
    res = json.loads(out)
    assert res["status"] in ("solved", "optimal"), res
    return res


def to_expr(node):
    """Python arithmetic AST -> bento-calc expression JSON."""
    if isinstance(node, ast.Expression):
        return to_expr(node.body)
    if isinstance(node, ast.Constant):
        f = Fraction(str(node.value))
        if f.denominator == 1:
            return {"kind": "integer", "value": str(f.numerator)}
        return {"kind": "rational", "numerator": str(f.numerator), "denominator": str(f.denominator)}
    if isinstance(node, ast.BinOp):
        op = {ast.Add: "add", ast.Sub: "sub", ast.Mult: "mul", ast.Div: "div"}[type(node.op)]
        return {"kind": op, "left": to_expr(node.left), "right": to_expr(node.right)}
    raise ValueError(ast.dump(node))


def exact(expr_src):
    res = calc("eval", {"expr": to_expr(ast.parse(expr_src, mode="eval"))})
    return Fraction(int(res["exact"]["numerator"]), int(res["exact"]["denominator"]))


def solve(data, budget, overrides=None, exclude=()):
    caps = list(data["capabilities"])
    plans = [p for p in data["plans"] if p["id"] not in exclude]
    overrides = overrides or {}
    cost = {p["id"]: exact(overrides.get(p["id"], p["cost"])) for p in plans}
    n_p, n_c = len(plans), len(caps)
    idx = {p["id"]: i for i, p in enumerate(plans)}
    eps = 1e-3
    obj = [-eps * float(cost[p["id"]]) for p in plans] + [data["capabilities"][c]["w"] for c in caps]
    cons = []
    for j, c in enumerate(caps):                       # y_c - sum x_p <= 0
        row = [(-1.0 if c in p["caps"] else 0.0) for p in plans] + [0.0] * n_c
        row[n_p + j] = 1.0
        cons.append({"coefficients": row, "relation": "le", "rhs": 0})
    cons.append({"coefficients": [float(cost[p["id"]]) for p in plans] + [0.0] * n_c,
                 "relation": "le", "rhs": budget})
    for p in plans:                                    # x_p - x_req <= 0
        if p.get("requires") in idx:
            row = [0.0] * (n_p + n_c)
            row[idx[p["id"]]], row[idx[p["requires"]]] = 1.0, -1.0
            cons.append({"coefficients": row, "relation": "le", "rhs": 0})
        elif p.get("requires"):
            row = [0.0] * (n_p + n_c); row[idx[p["id"]]] = 1.0
            cons.append({"coefficients": row, "relation": "le", "rhs": 0})
    res = calc("linear", {"intent": "solve_lp", "direction": "maximize", "objective": obj,
                          "variables": [{"kind": "binary"}] * (n_p + n_c),
                          "constraints": cons, "max_nodes": 100000})
    x = res["variables"]
    chosen = [p for i, p in enumerate(plans) if x[i] > 0.5 and (cost[p["id"]] > 0 or p["caps"])]
    covered = [c for j, c in enumerate(caps) if x[n_p + j] > 0.5]
    # prune free plans that add nothing beyond the paid ones (cosmetic)
    total_src = "+".join(f"({overrides.get(p['id'], p['cost'])})" for p in chosen) or "0"
    total = exact(total_src)
    score = sum(data["capabilities"][c]["w"] for c in covered)
    return chosen, covered, total, score, cost


SCENARIOS = [
    ("S1 worst case: no IBKR commission waivers, Databento credit available", {}, ()),
    ("S2 active trader: IBKR fees waived (>= $30/mo commissions)", {"ibkr_base": "0", "ibkr_cme_l1": "0"}, ()),
    ("S3 steady state after 6 months: no Databento free credit, no waivers", {}, ("databento_credit",)),
    ("S5 S1 + ThetaData BF2026 code (15% off, expires 2026-12-01)", {"theta_opt_std": "64*85/100", "theta_opt_value": "32*85/100"}, ()),
    ("S4 one-vendor-for-stocks: no Tradier (single brokerage elsewhere)", {}, ("tradier",)),
]

if __name__ == "__main__":
    data = json.load(open(os.path.join(HERE, "plans.json")))
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else 100
    max_score = sum(c["w"] for c in data["capabilities"].values())
    report = []
    for title, ov, ex in SCENARIOS:
        chosen, covered, total, score, cost = solve(data, budget, ov, ex)
        missing = [c for c in data["capabilities"] if c not in covered]
        lines = [f"## {title}", f"budget ${budget:g}  ->  total ${float(total):.2f}/mo (exact {total})  "
                 f"score {score}/{max_score}", ""]
        lines += [f"- {p['name']}: ${float(cost[p['id']]):.2f}  [{', '.join(p['caps'])}]" for p in chosen]
        lines += ["", f"missing: {', '.join(missing) or 'none'}", ""]
        report.append("\n".join(lines))
    print("\n".join(report))
