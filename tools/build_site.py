#!/usr/bin/env python3
"""site/template.html + site/solver.js + site/data.json -> docs/index.html (one self-contained page).

The template is a body fragment (the Artifact host adds the document skeleton);
for GitHub Pages we wrap it in a full document here.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
read = lambda *p: open(os.path.join(ROOT, *p), encoding="utf-8").read()

tpl = read("site", "template.html")
solver = read("site", "solver.js")
data = json.dumps(json.loads(read("site", "data.json")), separators=(",", ":")).replace("</", "<\\/")
fresh_path = os.path.join(ROOT, "site", "freshness.json")
fresh = (json.dumps(json.loads(read("site", "freshness.json")), separators=(",", ":")).replace("</", "<\\/")
         if os.path.exists(fresh_path) else "null")
body = tpl.replace("/*SOLVER*/", solver).replace("/*DATA*/", data).replace("/*FRESH*/", fresh)

fragment = os.path.join(ROOT, "site", "index.fragment.html")
open(fragment, "w", encoding="utf-8").write(body)

head = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '<meta name="theme-color" content="#F3F4F1">\n'
        '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E'
        '%3Ccircle cx=%2216%22 cy=%2216%22 r=%2211%22 fill=%22none%22 stroke=%22%231B1E21%22 stroke-width=%222%22/%3E'
        '%3Ccircle cx=%2216%22 cy=%2216%22 r=%223%22 fill=%22%232546C7%22/%3E%3C/svg%3E">\n')
# move <title>/<meta>/<link>/<style> (everything before <header) into <head>
split = body.index('<header class="bar">')
page = head + body[:split] + "</head>\n<body>\n" + body[split:] + "\n</body>\n</html>\n"
os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
open(os.path.join(ROOT, "docs", "index.html"), "w", encoding="utf-8").write(page)
print("wrote site/index.fragment.html (artifact) and docs/index.html (GitHub Pages)")
