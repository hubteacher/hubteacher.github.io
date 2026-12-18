#!/usr/bin/env python3
"""
HubTeacher page builder — run after adding resources to script.js:

    python3 build.py

It reads the RESOURCES list from script.js and writes, for search engines:
  • one page per level        e.g. /primary/
  • one page per resource     e.g. /library/p7-integrated-science-notes-full-year/
  • static resource cards inside index.html (so Google sees them without JavaScript)
  • sitemap.xml with every page

Needs Python 3 and Node.js (Node only reads the list from script.js).
"""
import html
import json
import re
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://hubteacher.github.io"
TODAY = date.today().isoformat()

# ── Read RESOURCES from script.js ────────────────────────────────────────────
src = (ROOT / "script.js").read_text(encoding="utf-8")
start = src.index("const RESOURCES = [")
end = src.index("];", start) + 2
resources = json.loads(
    subprocess.check_output(
        ["node", "-e", src[start:end] + "\nprocess.stdout.write(JSON.stringify(RESOURCES));"],
        text=True,
    )
)
resources.sort(key=lambda r: r.get("added", ""), reverse=True)

# ── Level pages: unique wording for each, written for how people search ──────
LEVELS = [
    {
        "name": "Nursery", "id": "nursery", "slug": "nursery", "icon": "🧸",
        "classes": ["Baby Class", "Middle Class", "Top Class"],
        "title": "Free Nursery Lesson Plans & Notes (Baby, Middle, Top Class) | HubTeacher",
        "h1": "Free Nursery Lesson Plans and Notes",
        "desc": "Free nursery (ECD) lesson plans, schemes of work and learning activities for Baby Class, Middle Class and Top Class in Uganda. View and download PDFs on HubTeacher.",
        "intro": "Ready-to-use early childhood resources for Ugandan nursery teachers and parents: lesson plans, schemes of work and activities for literacy, numeracy and learning areas in Baby Class, Middle Class and Top Class.",
    },
    {
        "name": "Primary", "id": "primary", "slug": "primary", "icon": "📘",
        "classes": ["P.1", "P.2", "P.3", "P.4", "P.5", "P.6", "P.7"],
        "title": "Free Primary Notes, Lesson Plans & PLE Past Papers (P.1–P.7) | HubTeacher",
        "h1": "Free Primary School Notes, Lesson Plans and PLE Past Papers",
        "desc": "Free Ugandan primary school notes, lesson plans, schemes of work and PLE past papers for P.1 to P.7: English, Mathematics, Science and Social Studies. Download PDFs on HubTeacher.",
        "intro": "Notes, lesson plans and revision material for every primary class from P.1 to P.7, following the Ugandan curriculum. P.7 learners will find PLE revision questions and past papers for English, Mathematics, Science and Social Studies (SST).",
    },
    {
        "name": "O-Level", "id": "olevel", "slug": "o-level", "icon": "🔬",
        "classes": ["S.1", "S.2", "S.3", "S.4"],
        "title": "Free O-Level Notes, Scenario Questions & UCE Past Papers (S.1–S.4) | HubTeacher",
        "h1": "Free O-Level Notes, Scenario Questions and UCE Past Papers",
        "desc": "Free O-Level notes, competency-based scenario questions, lesson plans and UCE past papers for S.1 to S.4 under Uganda's new lower secondary curriculum. Download PDFs on HubTeacher.",
        "intro": "Resources for S.1 to S.4 under Uganda's new competency-based lower secondary curriculum (NLSC): subject notes, scenario-based questions with guided answers, lesson plans and UCE revision for Biology, Chemistry, Physics, Mathematics and more.",
    },
    {
        "name": "A-Level", "id": "alevel", "slug": "a-level", "icon": "🎓",
        "classes": ["S.5", "S.6"],
        "title": "Free A-Level Notes & UACE Past Papers (S.5–S.6) | HubTeacher",
        "h1": "Free A-Level Notes and UACE Past Papers",
        "desc": "Free A-Level notes and UACE past papers for S.5 and S.6 in Uganda: Mathematics, Sciences, Arts and General Paper. Download PDFs on HubTeacher.",
        "intro": "Revision notes and UACE past papers for S.5 and S.6 learners in Uganda, covering Pure Mathematics, the sciences, arts subjects and General Paper.",
    },
]
LEVEL_BY_NAME = {l["name"]: l for l in LEVELS}


def esc(s):
    return html.escape(str(s), quote=True)


def slugify(text):
    text = text.lower().replace("&", " and ")
    text = re.sub(r"\b([ps])\.(\d)", r"\1\2", text)  # "P.7" -> "p7"
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


for r in resources:
    r["slug"] = slugify(r["title"])
    r["url"] = f"/library/{r['slug']}/"
    r["fileUrl"] = r["file"] if r["file"].startswith("http") else "/" + r["file"].lstrip("/")

# ── Shared pieces taken from index.html, so every page matches ───────────────
index_path = ROOT / "index.html"
index = index_path.read_text(encoding="utf-8")


def between(text, start_marker, end_marker):
    a = text.index(start_marker)
    b = text.index(end_marker, a) + len(end_marker)
    return text[a:b]


def rootify(fragment):
    """Make '#section' links work from sub-pages."""
    return re.sub(r'href="#(?!top")', 'href="/#', fragment).replace('href="./"', 'href="/"')


HEADER = rootify(between(index, '  <header class="site-header">', "</header>"))
FOOTER = rootify(between(index, '  <footer class="site-footer">', "</footer>"))

ICONS = (
    '<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml" />\n'
    '  <link rel="icon" href="/assets/favicon-48.png" sizes="48x48" type="image/png" />\n'
    '  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" />\n'
    '  <link rel="manifest" href="/site.webmanifest" />'
)

PDF_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 2h8l6 6v12a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2Zm7 1.5V9h5.5L13 3.5Z"/></svg>'
DOWNLOAD_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11 3h2v10.2l3.6-3.6 1.4 1.4-6 6-6-6 1.4-1.4 3.6 3.6V3ZM5 19h14v2H5v-2Z"/></svg>'
VIEW_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5c5 0 9 4.5 10 7-1 2.5-5 7-10 7S3 14.5 2 12c1-2.5 5-7 10-7Zm0 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8Zm0 2a2 2 0 1 1 0 4 2 2 0 0 1 0-4Z"/></svg>'
BADGE = {"Nursery": "badge-nursery", "Primary": "badge-primary", "O-Level": "badge-olevel", "A-Level": "badge-alevel"}


def card(r):
    """Same card as script.js draws, but plain HTML, with the title linking to its own page."""
    meta = [("Class", r["className"]), ("Subject", r["subject"]), ("Type", r["type"])]
    if r.get("pages"):
        meta.append(("Pages", r["pages"]))
    size = f" · {esc(r['size'])}" if r.get("size") else ""
    return f"""<li>
      <article class="card">
        <div class="card-top">
          <span class="badge {BADGE.get(r['level'], '')}">{esc(r['level'])}</span>
          <span class="file-type">{PDF_ICON} PDF{size}</span>
        </div>
        <h3><a class="card-link" href="{r['url']}">{esc(r['title'])}</a></h3>
        <p class="card-desc">{esc(r.get('description', ''))}</p>
        <ul class="meta">{''.join(f'<li>{k}: <strong>{esc(v)}</strong></li>' for k, v in meta)}</ul>
        <div class="card-actions">
          <a class="btn btn-primary" href="{esc(r['fileUrl'])}" target="_blank" rel="noopener">{VIEW_ICON} View</a>
          <a class="btn btn-secondary" href="{esc(r['fileUrl'])}" download aria-label="Download {esc(r['title'])}">{DOWNLOAD_ICON} Download</a>
        </div>
      </article>
    </li>"""


def jsonld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=2) + "\n  </script>"


def breadcrumb_ld(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": SITE + url}
            for i, (name, url) in enumerate(items)
        ],
    }


def breadcrumb_html(items):
    parts = []
    for i, (name, url) in enumerate(items):
        if i == len(items) - 1:
            parts.append(f'<li aria-current="page">{esc(name)}</li>')
        else:
            parts.append(f'<li><a href="{url}">{esc(name)}</a></li>')
    return f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol>{"".join(parts)}</ol></nav>'


def page(title, desc, path, body, ld, og_type="website"):
    url = SITE + path
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#0f6b3f" />
  <link rel="canonical" href="{url}" />
  {ICONS}
  <meta property="og:type" content="{og_type}" />
  <meta property="og:site_name" content="HubTeacher" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{SITE}/assets/og-image.png" />
  <meta property="og:locale" content="en_UG" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="stylesheet" href="/style.css" />
  {jsonld(ld)}
</head>
<body id="top">
  <a class="skip-link" href="#main">Skip to content</a>
{HEADER}
  <main id="main">
{body}
  </main>
{FOOTER}
  <script>document.getElementById("year").textContent = new Date().getFullYear();</script>
</body>
</html>
"""


written = []


def write(path, content):
    out = ROOT / path.lstrip("/") / "index.html" if path.endswith("/") else ROOT / path.lstrip("/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")
    written.append(path)


# ── Level pages ──────────────────────────────────────────────────────────────
for lv in LEVELS:
    items = [r for r in resources if r["level"] == lv["name"]]
    path = f"/{lv['slug']}/"
    crumbs = [("Home", "/"), (lv["name"], path)]
    chips = "".join(
        f'<li><a class="class-chip" href="/?level={lv["id"]}&amp;class={esc(c)}#resources">{esc(c)}'
        f'{f" <span>{n}</span>" if (n := sum(r["className"] == c for r in items)) else ""}</a></li>'
        for c in lv["classes"]
    )
    others = " · ".join(f'<a href="/{o["slug"]}/">{o["name"]}</a>' for o in LEVELS if o is not lv)
    cards = "\n    ".join(card(r) for r in items) or '<li class="empty">New resources for this level are coming soon. Join our WhatsApp group to be told first.</li>'
    body = f"""    <section class="page-hero">
      <div class="container">
        {breadcrumb_html(crumbs)}
        <h1>{lv['icon']} {esc(lv['h1'])}</h1>
        <p class="lead">{esc(lv['intro'])}</p>
        <ul class="class-chips page-chips" aria-label="{esc(lv['name'])} classes">{chips}</ul>
      </div>
    </section>
    <section class="library container" aria-labelledby="list-title">
      <div class="library-head">
        <h2 id="list-title">{esc(lv['name'])} resources</h2>
        <p class="result-count">{len(items)} free {'resource' if len(items) == 1 else 'resources'}</p>
      </div>
      <ul class="grid">
    {cards}
      </ul>
      <p class="page-more"><a class="btn btn-secondary" href="/?level={lv['id']}#resources">Search and filter {esc(lv['name'])} resources →</a></p>
      <p class="page-others">Other levels: {others}</p>
    </section>"""
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": lv["h1"],
                "description": lv["desc"],
                "url": SITE + path,
                "inLanguage": "en-UG",
                "isPartOf": {"@type": "WebSite", "name": "HubTeacher", "url": SITE + "/"},
                "about": {"@type": "Thing", "name": f"{lv['name']} education in Uganda"},
                "mainEntity": {
                    "@type": "ItemList",
                    "numberOfItems": len(items),
                    "itemListElement": [
                        {"@type": "ListItem", "position": i + 1, "url": SITE + r["url"], "name": r["title"]}
                        for i, r in enumerate(items)
                    ],
                },
            },
            breadcrumb_ld(crumbs),
        ],
    }
    write(path, page(lv["title"], lv["desc"], path, body, ld))

# ── Resource pages ───────────────────────────────────────────────────────────
for r in resources:
    lv = LEVEL_BY_NAME[r["level"]]
    crumbs = [("Home", "/"), (lv["name"], f"/{lv['slug']}/"), (r["title"], r["url"])]
    title = f"{r['title']} — Free PDF | HubTeacher"
    desc = f"{r.get('description', '')} Free {r['className']} {r['subject']} {r['type'].lower()} PDF for the Ugandan curriculum. View or download on HubTeacher."
    rows = [("Level", lv["name"]), ("Class", r["className"]), ("Subject", r["subject"]), ("Type", r["type"])]
    if r.get("pages"):
        rows.append(("Pages", r["pages"]))
    if r.get("size"):
        rows.append(("File size", r["size"]))
    rows.append(("Format", "PDF"))
    rows.append(("Added", date.fromisoformat(r["added"]).strftime("%-d %B %Y")))
    related = [x for x in resources if x is not r and (x["className"] == r["className"] or x["subject"] == r["subject"] or x["level"] == r["level"])][:3]
    related_html = (
        f"""<section class="container related" aria-labelledby="related-title">
      <h2 id="related-title">More {esc(lv['name'])} resources</h2>
      <ul class="grid">{''.join(card(x) for x in related)}</ul>
    </section>"""
        if related
        else ""
    )
    tags = ", ".join(r.get("tags", []))
    body = f"""    <section class="page-hero">
      <div class="container">
        {breadcrumb_html(crumbs)}
        <h1>{esc(r['title'])}</h1>
        <p class="lead">{esc(r.get('description', ''))}</p>
        <div class="card-actions page-actions">
          <a class="btn btn-primary" href="{esc(r['fileUrl'])}" target="_blank" rel="noopener">{VIEW_ICON} View PDF</a>
          <a class="btn btn-secondary" href="{esc(r['fileUrl'])}" download>{DOWNLOAD_ICON} Download</a>
        </div>
      </div>
    </section>
    <section class="container resource-details" aria-labelledby="details-title">
      <h2 id="details-title">About this resource</h2>
      <dl class="details">{''.join(f'<div><dt>{k}</dt><dd>{esc(v)}</dd></div>' for k, v in rows)}</dl>
      {f'<p class="tags">Topics: {esc(tags)}</p>' if tags else ''}
    </section>
    {related_html}"""
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "LearningResource",
                "name": r["title"],
                "description": r.get("description", ""),
                "url": SITE + r["url"],
                "learningResourceType": r["type"],
                "educationalLevel": f"{lv['name']} ({r['className']})",
                "about": {"@type": "Thing", "name": r["subject"]},
                "keywords": tags,
                "inLanguage": "en",
                "isAccessibleForFree": True,
                "dateCreated": r["added"],
                "provider": {"@type": "EducationalOrganization", "name": "HubTeacher", "url": SITE + "/"},
                "encoding": {"@type": "MediaObject", "contentUrl": SITE + r["fileUrl"], "encodingFormat": "application/pdf"},
                "audience": {"@type": "EducationalAudience", "educationalRole": "student"},
            },
            breadcrumb_ld(crumbs),
        ],
    }
    write(r["url"], page(title, desc, r["url"], body, ld))

# ── index.html: static cards and level links Google can read without JS ──────
def replace_block(text, name, content):
    pattern = re.compile(rf"<!-- STATIC:{name} -->.*?<!-- /STATIC:{name} -->", re.S)
    block = f"<!-- STATIC:{name} -->\n{content}\n      <!-- /STATIC:{name} -->"
    if pattern.search(text):
        return pattern.sub(lambda _: block, text)
    raise SystemExit(f"Marker STATIC:{name} missing in index.html")


index = replace_block(index, "RESOURCES", "\n".join("    " + card(r) for r in resources))
index = replace_block(
    index,
    "LEVELS",
    "\n".join(
        f'        <li class="level-card level-{l["id"]}"><a class="level-main" href="/{l["slug"]}/">'
        f'<span class="level-icon" aria-hidden="true">{l["icon"]}</span><span class="level-text"><strong>{l["name"]}</strong>'
        f'<span>{esc(", ".join(l["classes"]))}</span></span></a></li>'
        for l in LEVELS
    ),
)
index_path.write_text(index, encoding="utf-8")

# ── sitemap.xml ──────────────────────────────────────────────────────────────
urls = [("/", "weekly", "1.0")] + [(f"/{l['slug']}/", "weekly", "0.9") for l in LEVELS] + [(r["url"], "monthly", "0.7") for r in resources]
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><changefreq>{f}</changefreq><priority>{p}</priority></url>\n" for u, f, p in urls)
    + "</urlset>\n",
    encoding="utf-8",
)

print(f"Built {len(written)} pages + index.html + sitemap.xml ({len(urls)} URLs)")
