#!/usr/bin/env python3
"""plans.json -> site/data.json. Every price is computed exactly by bento-calc.

Prices are stored as integers in units of 1/UNIT dollars, where UNIT is the least
common multiple of every exact price's denominator, so the browser solver adds
whole numbers and never rounds.

Price variants per plan: monthly, annual (or monthly), and each with the
ThetaData promo (x 85/100) for promo plans.
"""
import ast, json, math, os, subprocess
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = dict(os.environ, BENTO_CALC_STORE=os.path.join(ROOT, ".bento-store"), BENTO_CALC_LOG="1")
PROMO = "85/100"


def to_expr(node):
    if isinstance(node, ast.Expression):
        return to_expr(node.body)
    if isinstance(node, ast.Constant):
        f = Fraction(str(node.value))
        return ({"kind": "integer", "value": str(f.numerator)} if f.denominator == 1 else
                {"kind": "rational", "numerator": str(f.numerator), "denominator": str(f.denominator)})
    if isinstance(node, ast.BinOp):
        op = {ast.Add: "add", ast.Sub: "sub", ast.Mult: "mul", ast.Div: "div"}[type(node.op)]
        return {"kind": op, "left": to_expr(node.left), "right": to_expr(node.right)}
    raise ValueError(ast.dump(node))


def exact(src):
    req = {"expr": to_expr(ast.parse(src, mode="eval"))}
    res = json.loads(subprocess.run(["bento-calc", "eval"], input=json.dumps(req), capture_output=True,
                                    text=True, env=ENV, check=True).stdout)
    assert res["status"] == "solved", res
    return Fraction(int(res["exact"]["numerator"]), int(res["exact"]["denominator"]))


def variants(p):
    m = p["monthly"]
    a = p.get("annual", m)
    v = {"monthly": f"({m})", "annual": f"({a})"}
    if p.get("promo"):
        v["monthly_promo"] = f"({m})*{PROMO}"
        v["annual_promo"] = f"({a})*{PROMO}"
    else:
        v["monthly_promo"], v["annual_promo"] = v["monthly"], v["annual"]
    return v


def main():
    data = json.load(open(os.path.join(ROOT, "plans.json")))
    exacts = {p["id"]: {k: exact(s) for k, s in variants(p).items()} for p in data["plans"]}
    unit = 1
    for v in exacts.values():
        for f in v.values():
            unit = unit * f.denominator // math.gcd(unit, f.denominator)
    plans = []
    for p in data["plans"]:
        q = {k: v for k, v in p.items() if k not in ("monthly", "annual")}
        q["price"] = {}
        for k, f in exacts[p["id"]].items():
            n = f * unit
            assert n.denominator == 1
            q["price"][k] = int(n)
        q["exact"] = {k: str(f) for k, f in exacts[p["id"]].items()}
        plans.append(q)
    out = {"as_of": data["as_of"], "unit": unit, "capabilities": data["capabilities"],
           "plans": plans, "catalogue_only": data["catalogue_only"]}
    path = os.path.join(ROOT, "site", "data.json")
    json.dump(out, open(path, "w"), indent=1)
    print(f"wrote {path}: {len(plans)} plans, unit 1/{unit} dollar")


if __name__ == "__main__":
    main()
