#!/usr/bin/env python3
"""Checks docs/: internal links, anchors, files, titles, descriptions, headings, alt texts, third-party resources."""
import re, sys, collections, html
from pathlib import Path
O = Path(__file__).parent / "docs"; err = []; titles = collections.Counter(); descs = collections.Counter()
pages = {p: p.read_text("utf-8") for p in O.rglob("*.html")}
for p, t in pages.items():
    n = str(p.relative_to(O))
    if "http-equiv" in t:
        u = re.search(r"url=([^\"]+)", t)[1]
        if not (p.parent / u / "index.html").exists(): err.append(f"{n}: Weiterleitung ins Leere {u}")
        continue
    if "{{" in t: err.append(f"{n}: Platzhalter")
    titles[re.search("<title>(.*?)</title>", t)[1]] += 1
    d = re.search('name="description" content="(.*?)"', t)[1]; descs[d] += 1
    if len(html.unescape(d)) > 162 or len(d) < 30: err.append(f"{n}: Beschreibung {len(d)} Zeichen")
    if len(re.findall("<h1", t)) != 1: err.append(f"{n}: {len(re.findall('<h1', t))} h1")
    ids = re.findall(r'\bid="([^"]+)"', t)
    err += [f"{n}: doppelte id {k}" for k, v in collections.Counter(ids).items() if v > 1]
    err += [f"{n}: Bild ohne alt" for i in re.findall("<img[^>]*>", t) if "alt=" not in i]
    err += [f"{n}: externe Ressource {s}" for s in re.findall(r'<(?:script|img|iframe|link rel="stylesheet")[^>]*(?:src|href)="(https?:[^"]+)', t)]
    for h in re.findall(r'(?:href|src)="([^"]+)"', t):
        h = html.unescape(h)
        if re.match(r"https?:|mailto:|tel:", h): continue
        f, _, a = h.partition("#")
        q = (O / f.lstrip("/")) if f.startswith("/") else (p.parent / f) if f else p
        q = q.resolve()
        if q.is_dir(): q = q / "index.html"
        if not q.exists(): err.append(f"{n}: Link ins Leere {h}")
        elif a and q.suffix == ".html" and f'id="{a}"' not in pages.get(q, q.read_text("utf-8")): err.append(f"{n}: Sprungziel fehlt {h}")
GERMAN = re.compile(r"\b(und|oder|nicht|Ihre?|Sie|für|mit|wir|werden)\b")
for p, t in pages.items():
    n = str(p.relative_to(O))
    if n[:3] in ("en/", "fr/") and "impressum" not in n:
        v = re.sub(r"<script.*?</script>|<[^>]+>", " ", t, flags=re.S).replace("aufschiebende oder auflösende", "")
        err += [f"{n}: deutscher Text: …{html.unescape(v[max(0, m.start() - 30):m.end() + 30]).strip()}…" for m in list(GERMAN.finditer(v))[:1]]
err += [f"Titel doppelt: {k}" for k, v in titles.items() if v > 1] + [f"Beschreibung doppelt: {k}" for k, v in descs.items() if v > 1]
print("\n".join(err) or f"OK: {len(pages)} Dateien geprüft"); sys.exit(bool(err))
