#!/usr/bin/env python3
"""Builds the static site: content/*.html + pages.json + site.json -> docs/

Needs only Python 3.8+. Run:  python3 build.py
Preview for a subfolder:      python3 build.py --preview wld   -> preview/wld/
  (adds a "draft" bar and noindex, leaves out structured data)
"""
import html, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).parent
PREVIEW = sys.argv[sys.argv.index("--preview") + 1].strip("/") if "--preview" in sys.argv else ""
BASE = f"/{PREVIEW}/" if PREVIEW else "/"
OUT = ROOT / "preview" / PREVIEW if PREVIEW else ROOT / "docs"
SITE = json.loads((ROOT / "site.json").read_text("utf-8"))
PAGES = json.loads((ROOT / "pages.json").read_text("utf-8"))
SIZES = json.loads((ROOT / "images.json").read_text("utf-8"))
ICONS = json.loads((ROOT / "icons.json").read_text("utf-8"))
e = html.escape


def rel(path):
    """Prefix from a page folder back to the site root, so any base URL works."""
    return "" if path == "index" else "../" * (path.count("/") + 1)


def url(path):
    return SITE["base_url"] + "/" + ("" if path == "index" else path + "/")


def href(root, target):
    if not target:
        return root or "./"
    return root + target + ("" if re.search(r"[#?]|\.\w+$", target) else "/")


def icon(name):
    vb, d = ICONS[name]
    return f'<svg class="icon" viewBox="{vb}" aria-hidden="true"><path d="{d}"/></svg>'


def body_of(path):
    return (ROOT / "content" / f"{path}.html").read_text("utf-8")


def plain(t):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))).strip()


def description(path):
    d = PAGES[path]["description"]
    if not d:
        d = next((p for p in map(plain, re.findall(r"<p>(.*?)</p>", body_of(path), re.S)) if len(p) > 60), PAGES[path]["title"])
    return d if len(d) <= 160 else d[:157].rsplit(" ", 1)[0].rstrip(",;:–-. ") + " …"


# ---------------------------------------------------------------- forms
def field(label, name, kind="text", required=False, auto="", wide=False, options=()):
    r = " required" if required else ""
    star = " *" if required else ""
    a = f' autocomplete="{auto}"' if auto else ""
    c = ' class="wide"' if wide else ""
    i = "f-" + re.sub(r"\W+", "-", name.lower())
    if kind == "select":
        o = "".join(f"<option>{e(x)}</option>" for x in options)
        ctl = f'<select id="{i}" name="{e(name)}"{r}><option value="">Bitte auswählen</option>{o}</select>'
    elif kind == "textarea":
        ctl = f'<textarea id="{i}" name="{e(name)}" rows="6"{r}></textarea>'
    elif kind == "checks":
        o = "".join(f'<label class="check"><input type="checkbox" name="{e(name)}" value="{e(x)}"> {e(x)}</label>' for x in options)
        return f'<fieldset class="wide"><legend>{e(label)}</legend>{o}</fieldset>'
    else:
        ctl = f'<input id="{i}" name="{e(name)}" type="{kind}"{r}{a}>'
    return f'<div{c}><label for="{i}">{e(label)}{star}</label>{ctl}</div>'


NAME = [field("Vorname", "Vorname", required=True, auto="given-name"), field("Nachname", "Nachname", required=True, auto="family-name")]
REACH = [field("E-Mail", "E-Mail", "email", True, "email"), field("Telefon", "Telefon", "tel", auto="tel")]
PLACE = [field("PLZ", "PLZ", auto="postal-code"), field("Ort", "Ort", auto="address-level2")]
OWNER = field("Sind Sie Eigentümer oder Mieter?", "Eigentumsverhältnis", "select", options=["Eigentümer", "Mieter"])
WHEN = field("Wann möchten Sie starten?", "Gewünschter Zeitraum", "select", options=["So bald wie möglich", "In den nächsten 6 Monaten", "Später", "Noch offen"])


def msg(label="Nachricht", required=True):
    return field(label, "Nachricht", "textarea", required, wide=True)


FORMS = {
    "kontakt": ("Kontaktanfrage", NAME + REACH + PLACE + [field("Betreff", "Thema", wide=True), msg()]),
    "angebot": ("Angebotsanfrage", [msg("Was können wir für Sie tun?")] + NAME + REACH + PLACE),
    "reparatur": ("Reparaturanfrage", [msg("Was soll repariert werden?")] + NAME + REACH + PLACE),
    "bad": ("Badanfrage", [OWNER, WHEN,
        field("Was planen Sie?", "Vorhaben", "checks", options=["Komplettes Bad", "Teilsanierung", "Barrierefreier Umbau", "Dusche statt Wanne"]),
        msg("Beschreiben Sie Ihr Vorhaben", False)] + NAME + REACH + PLACE),
    "heizung": ("Heizungsanfrage", [OWNER, WHEN,
        field("Womit heizen Sie heute?", "Aktuelle Heizung", "select", options=["Gas", "Öl", "Holz/Pellets", "Strom", "Wärmepumpe", "Neubau", "Weiß ich nicht"]),
        field("Baujahr des Gebäudes (ungefähr)", "Baujahr"),
        field("Wofür interessieren Sie sich?", "Interesse", "checks", options=["Wärmepumpe", "Hybridheizung", "Photovoltaik", "Stromspeicher", "Beratung zur Förderung"]),
        msg("Beschreiben Sie Ihr Vorhaben", False)] + NAME + REACH + PLACE),
    "bewerbung": ("Bewerbung", [field("Bewerbung als", "Bewerbung als", required=True), field("Abgeschlossene Ausbildung als", "Ausbildung", required=True),
        field("Berufserfahrung im Aufgabengebiet", "Erfahrung", "select", True, options=["Keine Erfahrung bisher", "Unter 5 Jahre", "5 bis 10 Jahre", "Mehr als 10 Jahre"]),
        field("Gewünschter Arbeitsbeginn", "Arbeitsbeginn", "select", True, options=["Sofort", "In 1 Monat", "In 2 Monaten", "In 3 Monaten", "Kann ich noch nicht sagen"])]
        + NAME + REACH + [msg("Möchten Sie uns noch etwas mitteilen?", False)]),
    "ausbildung": ("Bewerbung Ausbildung", [
        field("Worum geht es?", "Bewerbung für", "select", True, options=["Ausbildung Anlagenmechaniker SHK (m/w/d)", "Praktikum"]),
        field("Aktuelle Schulart", "Schulart", "select", True, options=["Hauptschule/Mittelschule", "Realschule", "Gymnasium", "Berufsfachschule", "Eine andere"]),
        field("Gewünschter Ausbildungsbeginn", "Ausbildungsbeginn", "select", True, options=["Dieses Jahr", "Nächstes Jahr", "Übernächstes Jahr", "Noch nicht entschieden"]),
        field("Das bringe ich mit", "Voraussetzungen", "checks", options=["Handwerkliches Geschick", "Technisches Verständnis", "Sorgfalt", "Verantwortungsbewusstsein", "Logisches Denken", "Gutes Deutsch"])]
        + NAME + REACH + [msg("Möchtest du uns noch etwas mitteilen?", False)]),
}


def form(kind, root):
    subject, fields = FORMS[kind]
    ep = SITE["form_endpoint"]
    action = ep or f'mailto:{SITE["email"]}?subject={subject.replace(" ", "%20")}'
    mode = 'data-mode="post"' if ep else 'data-mode="mail" enctype="text/plain"'
    hint = ("" if ep else '<p class="hint wide">Beim Absenden öffnet sich Ihr E-Mail-Programm mit der fertigen Nachricht. '
            "Dort können Sie Fotos oder Unterlagen anhängen. Öffnet sich nichts? Rufen Sie uns an oder schreiben Sie an "
            f'<a href="mailto:{SITE["email"]}">{SITE["email"]}</a>.</p>')
    return (f'<form class="form" method="post" action="{e(action)}" {mode} data-subject="{e(subject)}" data-email="{SITE["email"]}">'
            + "".join(fields)
            + f'<p class="hint wide">Mit * markierte Felder sind Pflichtangaben. Hinweise zum Umgang mit Ihren Daten finden Sie in der <a href="{root}datenschutz/">Datenschutzerklärung</a>.</p>'
            + hint + f'<div class="wide"><button class="btn" type="submit">{"Absenden" if ep else "E-Mail erstellen"}</button> <span class="status" role="status"></span></div></form>')


# ---------------------------------------------------------------- shared blocks
def contactbox(root):
    h = "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in SITE["hours"])
    em = f'<p><strong>Notfall außerhalb der Zeiten:</strong> <a href="tel:{SITE["emergency_phone"].replace(" ", "")}">{SITE["emergency_phone"]}</a></p>' if SITE["emergency_phone"] else ""
    q = f'{SITE["street"]}, {SITE["zip"]} {SITE["city"]}'
    return (f'<div class="contactbox"><p><strong>{SITE["name"]}</strong><br>{SITE["street"]}<br>{SITE["zip"]} {SITE["city"]}</p>'
            f'<p><a href="tel:{SITE["phone_link"]}">{SITE["phone"]}</a><br><a href="mailto:{SITE["email"]}">{SITE["email"]}</a></p>{em}'
            f'<dl>{h}</dl><p><a href="https://maps.google.com/maps?q={q.replace(" ", "%20")}" target="_blank" rel="noopener">Route planen (Google Maps)</a></p></div>')


NEWS_FIRST = ["news/broetje_waermepumpe_eco1", "news/broetje_kit65", "news/rehau_reguard_wassersicherheitssystem"]


def newslist(which, root):
    allnews = [p for p in PAGES if p.startswith("news/")]
    order = [p for p in NEWS_FIRST if p in allnews] + [p for p in allnews if p not in NEWS_FIRST]
    if which != "all":
        order = order[: int(which)]
    out = ""
    for p in order:
        m = PAGES[p]
        im = f'<img src="{{{{img:{m["banner"]}}}}}" alt="">' if m["banner"] else ""
        out += (f'<a class="card" href="{root}{p}/">{im}<div class="card-body"><h3>{e(m["title"])}</h3>'
                f'<p>{e(description(p))}</p><span class="more">Weiterlesen</span></div></a>\n')
    return f'<div class="cards">\n{out}</div>'


def images(t, root):
    n = 0

    def one(m):
        nonlocal n
        n += 1
        tag, i = m[0], m[1]
        s = SIZES[i]
        extra = f' width="{s["w"]}" height="{s["h"]}"' + (' loading="lazy" decoding="async"')
        if 'alt="Logo' in tag:
            extra += ' class="logo-tile"'
        elif s.get("line"):
            extra += ' class="line"'
        return tag.replace("{{img:" + i + "}}", f'{root}assets/img/{s["file"]}').replace(">", extra + ">", 1) if tag.endswith(">") else tag
    return re.sub(r'<img src="\{\{img:([0-9a-f]{24})\}\}"[^>]*>', one, t)


def nav(path, root):
    out = ""
    for n, (label, target, subs) in enumerate(SITE["nav"]):
        here = path == target or any(path == s for _, s in subs)
        c = ' class="here"' if here else ""
        cur = ' aria-current="page"' if path == target else ""
        li = "".join(f'<li><a href="{root}{s}/"{chr(32) + "aria-current=" + chr(34) + "page" + chr(34) if path == s else ""}>{e(l)}</a></li>' for l, s in subs)
        out += (f'<li{c}><a href="{root}{target}/"{cur}>{e(label)}</a>'
                f'<button type="button" class="sub" aria-expanded="false" aria-controls="sub{n}" aria-label="Untermenü {e(label)}">{icon("chevron-down")}</button>'
                f'<ul id="sub{n}">{li}</ul></li>')
    return out


def crumbs(path):
    """Ancestors that exist as pages, for breadcrumbs."""
    parts, out = path.split("/"), []
    for i in range(1, len(parts)):
        p = "/".join(parts[:i])
        if p in PAGES:
            out.append(p)
    return out


def short(p):
    return re.sub(r" (in|im) (Kempten|SHK).*$", "", PAGES[p]["title"].split(":")[0])


def jsonld(path):
    if PREVIEW:
        return '<meta name="robots" content="noindex, nofollow">\n'
    days = [("Monday Tuesday Wednesday Thursday".split(), "07:00", "16:00"), (["Friday"], "07:00", "12:00")]
    org = {"@context": "https://schema.org", "@type": "HVACBusiness", "@id": SITE["base_url"] + "/#business", "name": SITE["name"],
           "url": SITE["base_url"] + "/", "logo": SITE["base_url"] + "/assets/img/logo.png", "image": SITE["base_url"] + "/assets/img/og.jpg",
           "telephone": SITE["phone_link"], "email": SITE["email"],
           "address": {"@type": "PostalAddress", "streetAddress": SITE["street"], "postalCode": SITE["zip"], "addressLocality": SITE["city"], "addressRegion": "Bayern", "addressCountry": "DE"},
           "areaServed": [{"@type": "City", "name": a} for a in SITE["area"]], "sameAs": [SITE["instagram"]],
           "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": d, "opens": o, "closes": c} for d, o, c in days]}
    data = [org] if path in ("index", "kontakt") else []
    cr = crumbs(path)
    if path != "index":
        items = [("Startseite", "index")] + [(short(p), p) for p in cr] + [(short(path), path)]
        data.append({"@context": "https://schema.org", "@type": "BreadcrumbList",
                     "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": url(p)} for i, (n, p) in enumerate(items)]})
    job = PAGES[path].get("job")
    if job:
        body = body_of(path)
        title = plain(re.search(r"<h1>(.*?)</h1>", body, re.S)[1])
        desc = re.sub(r"\s*\n\s*", "", "".join(re.findall(r"<h3>.*?</h3>\s*<ul>.*?</ul>", body, re.S)))
        data.append({"@context": "https://schema.org", "@type": "JobPosting", "title": title, **job, "description": desc, "employmentType": "FULL_TIME", "directApply": True,
                     "hiringOrganization": {"@type": "Organization", "name": SITE["name"], "sameAs": SITE["base_url"]},
                     "jobLocation": {"@type": "Place", "address": org["address"]}})
    return "".join('<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + "</script>\n" for d in data)


def hero(root):
    s = SIZES["6b1fee81d80369da2bca43dc"]
    return f'''<section class="hero">
<img src="{root}assets/img/{s["file"]}" alt="" width="{s["w"]}" height="{s["h"]}" fetchpriority="high">
<div class="wrap"><p class="kicker">Ihre Wärme. Unsere Kompetenz.</p>
<h1>Ihr Fachbetrieb aus Kempten für erneuerbare Energien</h1>
<p>Wärmepumpe, Photovoltaik, Heizung und Bad aus einer Hand. Im ganzen Allgäu, von Memmingen bis Füssen.</p>
<p class="actions"><a class="btn" href="{root}leistungen/planungshilfen/heizungsanfrage-assistent/">Wärmepumpe anfragen</a>
<a class="btn ghost" href="tel:{SITE["phone_link"]}">{icon("phone")} {SITE["phone"]}</a></p></div>
</section>
'''


def banner(path, root):
    m = PAGES[path]
    if not m["banner"]:
        return ""
    s = SIZES[m["banner"]]
    cr = f'<p class="wrap">{e(m["credit"])}</p>' if m["credit"] else ""
    return f'<div class="banner"><img src="{root}assets/img/{s["file"]}" alt="" width="{s["w"]}" height="{s["h"]}" fetchpriority="high">{cr}</div>\n'


def cta(path, root):
    if path in ("kontakt", "impressum", "datenschutz", "barrierefreiheitserklaerung") or "{{form" in body_of(path):
        return ""
    return f'''<section class="cta"><div class="wrap"><h2>Sprechen Sie mit uns</h2>
<p>Wir beraten Sie persönlich in Kempten und im Allgäu.</p>
<p class="actions"><a class="btn" href="{root}kontakt/">Anfrage senden</a> <a class="btn ghost" href="tel:{SITE["phone_link"]}">{icon("phone")} {SITE["phone"]}</a></p></div></section>
'''


def render(path):
    root, m = rel(path), PAGES[path]
    t = body_of(path)
    t = re.sub(r"\{\{newslist:(\w+)\}\}", lambda x: newslist(x[1], root), t)
    t = re.sub(r"\{\{form:(\w+)\}\}", lambda x: form(x[1], root), t)
    t = t.replace("{{contactbox}}", contactbox(root))
    t = re.sub(r"\{\{icon:([\w-]+)\}\}", lambda x: icon(x[1]), t)
    t = images(t, root)
    t = re.sub(r'href="\{\{root\}\}([^"]*)"', lambda x: f'href="{href(root, x[1])}"', t)
    title = m["title"] + (" | WLD GmbH" if "WLD" not in m["title"] else "")
    desc = description(path)
    og = SIZES[m["banner"]]["file"] if m["banner"] else "og.jpg"
    crumb = ""
    if path != "index":
        links = "".join(f'<li><a href="{root}{p}/">{e(short(p))}</a></li>' for p in crumbs(path))
        crumb = f'<nav class="crumbs wrap" aria-label="Brotkrumen"><ol><li><a href="{root}">Startseite</a></li>{links}<li aria-current="page">{e(short(path))}</li></ol></nav>\n'
    n = SITE["notice"]
    note = f'<div class="notice" data-from="{n["from"]}" data-until="{n["until"]}" hidden><p class="wrap">{e(n["text"])}' + (f' <a href="tel:{SITE["emergency_phone"].replace(" ", "")}">{SITE["emergency_phone"]}</a>' if SITE["emergency_phone"] else "") + "</p></div>\n" if n.get("text") else ""
    if PREVIEW:
        note = f'<div class="draft"><p class="wrap">Entwurf: unverbindliche Vorschau, nicht die offizielle Website. Offiziell: <a href="{SITE["base_url"]}/">wld-energy.de</a></p></div>\n' + note
    home = root or "./"
    return f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url(path)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="de_DE">
<meta property="og:site_name" content="WLD GmbH">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url(path)}">
<meta property="og:image" content="{SITE["base_url"]}/assets/img/{og}">
<meta name="theme-color" content="#262626">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{root}assets/fonts/open-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/site.css">
{jsonld(path)}</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
{note}<header class="top">
<div class="wrap bar">
<a class="logo" href="{home}"><img src="{root}assets/img/logo.png" alt="WLD GmbH, Startseite" width="480" height="209"></a>
<button type="button" class="burger" aria-expanded="false" aria-controls="nav">{icon("bars")}<span>Menü</span></button>
<nav id="nav" aria-label="Hauptmenü"><ul>{nav(path, root)}<li class="contact"><a class="btn" href="{root}kontakt/">Kontakt</a></li></ul></nav>
</div>
</header>
<main id="inhalt">
{hero(root) if path == "index" else banner(path, root)}{crumb}{t}{cta(path, root)}</main>
<footer>
<div class="wrap cols">
<div class="w5"><h2>Kontakt</h2>{contactbox(root)}</div>
<div class="w4"><h2>Anfragen</h2><ul><li><a href="{root}leistungen/planungshilfen/heizungsanfrage-assistent/">Heizung und Wärmepumpe</a></li><li><a href="{root}leistungen/planungshilfen/badanfrage-assistent/">Bad</a></li><li><a href="{root}leistungen/service/angebotsanfrage/">Angebot</a></li><li><a href="{root}leistungen/service/reparaturauftrag/">Reparatur</a></li><li><a href="{root}leistungen/">Alle Leistungen</a></li></ul></div>
<div class="w3"><h2>WLD GmbH</h2><ul><li><a href="{SITE["instagram"]}" target="_blank" rel="noopener">Instagram</a></li><li><a href="{root}impressum/">Impressum</a></li><li><a href="{root}datenschutz/">Datenschutz</a></li><li><a href="{root}barrierefreiheitserklaerung/">Barrierefreiheit</a></li></ul></div>
</div>
</footer>
<nav class="quick" aria-label="Schnellkontakt"><a href="tel:{SITE["phone_link"]}">{icon("phone")} Anrufen</a><a href="{root}kontakt/">{icon("envelope")} Anfragen</a></nav>
<script src="{root}assets/site.js" defer></script>
</body>
</html>
'''


def main():
    if PREVIEW:
        shutil.rmtree(OUT, ignore_errors=True)
        shutil.copytree(ROOT / "docs" / "assets", OUT / "assets")
    for p in OUT.iterdir():                       # keep assets, rebuild everything else
        if p.name not in ("assets", "CNAME", ".nojekyll"):
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    for path in PAGES:
        d = OUT if path == "index" else OUT / path
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(render(path), "utf-8")
    for old, new in SITE["redirects"].items():
        d = OUT / old
        d.mkdir(parents=True, exist_ok=True)
        t = rel(old) + new + "/"
        (d / "index.html").write_text(f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Weiterleitung</title><link rel="canonical" href="{url(new)}"><meta http-equiv="refresh" content="0; url={t}"></head><body><p><a href="{t}">Weiter zur Seite</a></p></body></html>\n', "utf-8")
    # 404 pages are served from any depth, so they use absolute paths
    PAGES["404"] = {"title": "Seite nicht gefunden", "description": "Diese Seite gibt es auf wld-energy.de nicht (mehr).", "banner": "", "credit": ""}
    nf = render("404").replace('"../', f'"{BASE}').replace(f'<link rel="canonical" href="{url("404")}">', '<meta name="robots" content="noindex">')
    (OUT / "404.html").write_text(nf, "utf-8")
    del PAGES["404"]
    if PREVIEW:
        (OUT / ".htaccess").write_text(f"ErrorDocument 404 {BASE}404.html\n<IfModule mod_headers.c>\nHeader set X-Robots-Tag \"noindex, nofollow\"\n</IfModule>\n", "utf-8")
        print(f"Vorschau: {len(PAGES)} Seiten -> {OUT}")
        return
    urls = "".join(f"<url><loc>{url(p)}</loc></url>\n" for p in PAGES)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', "utf-8")
    (OUT / "robots.txt").write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE["base_url"]}/sitemap.xml\n', "utf-8")
    (OUT / ".nojekyll").touch()
    print(f"{len(PAGES)} Seiten, {len(SITE['redirects'])} Weiterleitungen -> {OUT}")


if __name__ == "__main__":
    main()
