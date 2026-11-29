// Run site/solver.js on a batch of cases from stdin; print results as JSON.
import fs from "node:fs";
import vm from "node:vm";
const here = new URL(".", import.meta.url).pathname;
vm.runInThisContext(fs.readFileSync(here + "../site/solver.js", "utf8"));
const data = JSON.parse(fs.readFileSync(here + "../site/data.json", "utf8"));
const cases = JSON.parse(fs.readFileSync(0, "utf8"));
const t0 = performance.now();
const out = cases.map((c) => {
  const r = globalThis.FeedSolver.solve(data, c.sc, c.budget, c.weights);
  return { score: r.score, cost: r.cost, plans: r.plans.map((x) => x.plan.id) };
});
process.stderr.write(`js: ${cases.length} solves in ${(performance.now() - t0).toFixed(0)} ms\n`);
process.stdout.write(JSON.stringify(out));
