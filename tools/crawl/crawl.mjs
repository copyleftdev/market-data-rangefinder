// Freshness crawler. Renders each watched pricing page, checks the exact price strings,
// and writes site/freshness.json. When a page fails, a walker looks for where it moved:
// Jev (TypeSafe systemone, a `choice` per hop) or a keyword baseline.
// It never edits prices: drift is reported for a person to review.
//
//   node crawl.mjs                     crawl, write site/freshness.json + drift.md
//   node crawl.mjs --walker keyword    use the baseline walker instead of Jev
//   node crawl.mjs --eval              walk-eval: start every source at its root, both walkers
import fs from "node:fs";
import { chromium } from "playwright-core";

const HERE = new URL(".", import.meta.url).pathname;
const ROOT = HERE + "../../";
const WATCH = JSON.parse(fs.readFileSync(HERE + "watch.json", "utf8"));
const OUT = ROOT + "site/freshness.json";
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args[i + 1]; };
const EVAL = args.includes("--eval");
const WALKER = opt("--walker", process.env.TYPESAFE_API_KEY ? "jev" : "keyword");
const MAX_HOPS = 2, MAX_LINKS = 63;
const today = new Date().toISOString().slice(0, 10);
const UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36";

// ---------- page ----------
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || "/usr/bin/google-chrome", headless: true });
const ctx = await browser.newContext({ userAgent: UA });
const cache = new Map();
async function render(url, clicks = []) {
  const key = url + "|" + clicks.join(",");
  if (cache.has(key)) return cache.get(key);
  const page = await ctx.newPage();
  let res;
  try {
    const r = await page.goto(url, { waitUntil: "load", timeout: 45000 });
    await page.waitForTimeout(5000);
    const got = await page.evaluate(() => ({
      // visible text keeps layout spacing; textContent adds hidden tabs and filtered tables
      text: (document.body.innerText || "").replace(/\s+/g, " ") + " \u241E " + (document.body.textContent || "").replace(/\s+/g, " "),
      title: document.title,
      links: [...document.querySelectorAll("a[href]")].map((a) => ({ text: (a.textContent || "").replace(/\s+/g, " ").trim().slice(0, 80), href: a.href })),
    }));
    for (const label of clicks) {  // tabs whose panels render only after a click
      try {
        await page.getByText(label, { exact: true }).first().click({ timeout: 5000 });
        await page.waitForTimeout(2000);
        got.text += " \u241E " + (await page.evaluate(() => document.body.innerText)).replace(/\s+/g, " ");
      } catch { got.text += " \u241E [click failed: " + label + "]"; }
    }
    res = { ok: !!r && r.status() < 400, status: r ? r.status() : 0, url: page.url(), ...got };
  } catch (e) {
    res = { ok: false, status: 0, url, text: "", title: "", links: [], error: e.message.split("\n")[0] };
  }
  await page.close();
  cache.set(key, res);
  return res;
}

// ---------- checks ----------
function passes(text, c) {
  if (typeof c === "string") return text.includes(c);
  let i = text.indexOf(c.after);
  while (i >= 0) {
    const win = text.slice(i + c.after.length, i + c.after.length + c.within + c.find.length);
    if (win.includes(c.find)) return true;
    i = text.indexOf(c.after, i + 1);
  }
  return false;
}
const label = (c) => (typeof c === "string" ? c : `${c.after} … ${c.find}`);
const evaluate = (pg, src) => src.checks.map((c) => ({ c, ok: pg.ok && passes(pg.text, c) }));

// ---------- walkers ----------
const host = (u) => { try { return new URL(u).hostname.split(".").slice(-2).join("."); } catch { return ""; } };
function candidates(pg) {
  const seen = new Set([pg.url.split("#")[0]]);
  const out = [];
  for (const l of pg.links) {
    const h = l.href.split("#")[0];
    if (!/^https?:/.test(h) || host(h) !== host(pg.url) || seen.has(h) || /\.(pdf|png|jpg|zip)$/i.test(h)) continue;
    seen.add(h); out.push({ text: l.text || "(no text)", href: h });
    if (out.length >= MAX_LINKS) break;
  }
  return out;
}
const goal = (src) => `the page that lists the current monthly price of: ${src.plans.join(", ")} (vendor site ${host(src.url)}). It shows text like: ${src.checks.slice(0, 2).map(label).join(" | ")}`;

const KEYWORDS = ["pricing", "price", "fees", "plans", "market data", "market-data", "subscriptions", "faq", "websocket"];
function keywordPick(src, links) {
  let best = null, bestS = 0;
  for (const l of links) {
    const s = KEYWORDS.reduce((n, k) => n + ((l.text + " " + l.href).toLowerCase().includes(k) ? 1 : 0), 0);
    if (s > bestS) { best = l; bestS = s; }
  }
  return best;
}

const jev = { calls: 0, input_tokens: 0, model: null, errors: 0 };
async function jevPick(src, pg, links) {
  if (!process.env.TYPESAFE_API_KEY) throw new Error("TYPESAFE_API_KEY not set");
  const criteria = { none: "None of these links leads toward that page." };
  links.forEach((l, i) => { criteria["L" + i] = `${l.text} — ${l.href}`; });
  const body = {
    model: "jev-latest",
    state: { goal: goal(src), current_page: { url: pg.url, title: pg.title } },
    questions: { q: { type: "choice", instructions: "Pick the one link most likely to lead to the goal page, directly or in one more click.", criteria } },
  };
  jev.calls++;
  const r = await fetch("https://api.typesafe.ai/v1/systemone", {
    method: "POST",
    headers: { Authorization: `Bearer ${process.env.TYPESAFE_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify(body), signal: AbortSignal.timeout(60000),
  });
  if (!r.ok) { jev.errors++; throw new Error(`jev HTTP ${r.status}`); }
  const v = await r.json();
  jev.input_tokens += v?.usage?.input_tokens || 0;
  jev.model = jev.model || v.model || null;
  const choice = v?.answers?.q?.choice;
  return choice && choice !== "none" ? links[Number(choice.slice(1))] || null : null;
}

async function walk(src, start, walker) {
  const trail = [];
  let pg = await render(start);
  for (let hop = 0; hop <= MAX_HOPS; hop++) {
    const res = evaluate(pg, src);
    trail.push({ url: pg.url, passed: res.filter((x) => x.ok).length });
    if (res.every((x) => x.ok)) return { found: pg.url, trail };
    if (hop === MAX_HOPS) break;
    const links = candidates(pg);
    if (!links.length) break;
    let next = null;
    try { next = walker === "jev" ? await jevPick(src, pg, links) : keywordPick(src, links); }
    catch (e) { trail.push({ error: e.message }); break; }
    if (!next) break;
    pg = await render(next.href);
  }
  return { found: null, trail };
}

// ---------- modes ----------
if (EVAL) {
  const rows = [];
  for (const src of WATCH.sources) {
    const target = evaluate(await render(src.url, src.clicks), src).every((x) => x.ok);
    const row = { id: src.id, target_ok: target };
    for (const w of ["keyword", "jev"]) {
      const r = await walk(src, src.root, w);
      row[w] = { hit: !!r.found, hops: r.trail.length - 1, trail: r.trail };
    }
    rows.push(row);
    console.error(`${src.id}: target ${target ? "ok" : "FAIL"} keyword ${row.keyword.hit} jev ${row.jev.hit}`);
  }
  const usd = (jev.input_tokens / 1e6) * 0.042;
  fs.writeFileSync(ROOT + "research/walk-eval.json", JSON.stringify({ date: today, jev: { ...jev, usd }, rows }, null, 1));
  console.log(JSON.stringify({ jev: { ...jev, usd }, keyword_hits: rows.filter((r) => r.target_ok && r.keyword.hit).length, jev_hits: rows.filter((r) => r.target_ok && r.jev.hit).length, eligible: rows.filter((r) => r.target_ok).length }));
} else {
  const prev = fs.existsSync(OUT) ? JSON.parse(fs.readFileSync(OUT, "utf8")) : { plans: {} };
  const plans = {};
  const drift = [];
  for (const src of WATCH.sources) {
    const pg = await render(src.url, src.clicks);
    const res = evaluate(pg, src);
    let moved = null;
    if (!res.every((x) => x.ok)) {
      const w = await walk(src, pg.ok ? src.url : src.root, WALKER);
      if (w.found && w.found !== src.url) moved = { url: w.found, walker: WALKER, trail: w.trail };
      drift.push({ src, pg, res, moved, trail: w.trail });
    }
    for (const plan of src.plans) {
      const mine = res.filter((x) => !x.c.plan || x.c.plan === plan);
      const ok = mine.every((x) => x.ok);
      const p = plans[plan] || { status: "ok", sources: [] };
      p.sources.push({ id: src.id, url: src.url, http: pg.status, ok, missing: mine.filter((x) => !x.ok).map((x) => label(x.c)), moved_to: moved ? moved.url : undefined });
      if (!ok) p.status = moved ? "moved" : pg.ok ? "changed" : "unreachable";
      plans[plan] = p;
    }
  }
  for (const [id, p] of Object.entries(plans)) {
    p.last_verified = p.status === "ok" ? today : prev.plans?.[id]?.last_verified || null;
    p.checked = today;
  }
  const usd = (jev.input_tokens / 1e6) * 0.042;
  const out = { crawled_at: new Date().toISOString(), walker: WALKER, jev: { ...jev, usd: Number(usd.toFixed(6)) }, plans };
  fs.writeFileSync(OUT, JSON.stringify(out, null, 1) + "\n");
  const md = drift.map((d) => `### ${d.src.id} — ${d.pg.ok ? "price text not found" : `unreachable (${d.pg.status || d.pg.error})`}\n- page: ${d.src.url}\n- plans: ${d.src.plans.join(", ")}\n- missing: ${d.res.filter((x) => !x.ok).map((x) => "`" + label(x.c) + "`").join(", ")}\n${d.moved ? `- ${d.moved.walker} walker found the checks at: ${d.moved.url}\n` : `- walk (${WALKER}): ${d.trail.map((t) => t.url || t.error).join(" → ")}\n`}`).join("\n");
  fs.writeFileSync(ROOT + "drift.md", drift.length ? `Crawl ${today} found ${drift.length} source(s) to review. Prices on the page are unchanged until someone edits plans.json and reruns tools/check.py.\n\n${md}` : "");
  const n = Object.values(plans), ok = n.filter((p) => p.status === "ok").length;
  console.log(`${ok}/${n.length} plans verified, ${drift.length} sources drifted, walker ${WALKER}, jev calls ${jev.calls}`);
}
await browser.close();
