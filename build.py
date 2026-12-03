"""Build rodentrepellentpouch.com: content/*.md -> docs/ (GitHub Pages serves main:/docs).

Run: .venv/bin/python build.py
"""
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
SITE = "https://rodentrepellentpouch.com"
SITE_NAME = "Rodent Repellent Pouch Guide"

# Product the CTA sends buyers to. Switch to the pouch (handle botanical-rodent-repellent-pouches)
# once it is ACTIVE on Gardenizi. No utm_content: payroll attributes utm_content to staff pages.
CTA = {
    "url": "https://us.gardenizi.com/products/bioguard-natural-rodent-repellent",
    "name": "BioGuard Natural Rodent Repellent",
    "blurb": "Gardenizi's plant-oil repellent discs, each sealed in its own pouch. Made for garages, cabinets, attics and car engine bays. Place after sealing gaps, replace every 4 to 6 weeks.",
    "img": "/static/bioguard.jpg",
    "button": "See it on Gardenizi",
}


def cta_url(slug: str) -> str:
    return f"{CTA['url']}?utm_source=rodentrepellentpouch&utm_medium=referral&utm_campaign=emd&utm_term={slug}"


def parse(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m:
        raise ValueError(f"{path.name}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    meta.setdefault("slug", path.stem)
    meta["body_md"] = m.group(2)
    for k in ("title", "description", "h1", "type"):
        if not meta.get(k):
            raise ValueError(f"{path.name}: missing {k}")
    return meta


def cta_html(slug: str) -> str:
    return (
        '<aside class="cta">'
        f'<img src="{CTA["img"]}" alt="{html.escape(CTA["name"])}" width="160" height="160" loading="lazy">'
        f'<div><p class="cta-name">{html.escape(CTA["name"])}</p><p>{html.escape(CTA["blurb"])}</p>'
        f'<a class="btn" href="{cta_url(slug)}" rel="noopener">{CTA["button"]}</a></div></aside>'
    )


def render_body(page: dict) -> tuple[str, list[tuple[str, str]]]:
    md = markdown.Markdown(extensions=["tables", "toc", "attr_list", "sane_lists"],
                           extension_configs={"toc": {"toc_depth": "2"}})
    body = md.convert(page["body_md"])
    body = body.replace("<p>[[cta]]</p>", cta_html(page["slug"]))
    body = re.sub(r'<a href="(https?://(?!rodentrepellentpouch\.com)[^"]+)"', r'<a href="\1" rel="noopener" target="_blank"', body)
    body = body.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    toc = [(t["id"], t["name"]) for t in md.toc_tokens]
    return body, toc


def url_of(slug: str) -> str:
    return "/" if slug == "index" else f"/{slug}/"


def jsonld(page: dict, updated: str) -> str:
    org = {"@type": "Organization", "name": "Gardenizi", "url": "https://us.gardenizi.com", "logo": f"{SITE}/static/logo.png",
           "email": "support@gardenizi.com"}
    graph = [org, {"@type": "WebSite", "name": SITE_NAME, "url": SITE + "/", "publisher": org}]
    if page["slug"] != "index":
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": page["h1"], "item": SITE + url_of(page["slug"])}]})
    if page["type"] == "article":
        graph.append({"@type": "Article", "headline": page["h1"], "description": page["description"],
                      "dateModified": updated, "datePublished": page.get("published", updated),
                      "author": org, "publisher": org, "mainEntityOfPage": SITE + url_of(page["slug"])})
        if hero_src(page):
            graph[-1]["image"] = {"@type": "ImageObject", "url": SITE + page["image"], "width": 1200, "height": 800,
                                  "caption": page.get("image_alt", "")}
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def hero_src(page: dict) -> str:
    """Hero image path if the page declares one and the file exists (images are generated separately)."""
    img = page.get("image", "")
    if img and (ROOT / img.lstrip("/")).exists():
        return img
    if img:
        print(f"  no image file yet for {page['slug']}: {img}")
    return ""


def layout(page: dict, body: str, toc: list, nav: list, updated: str) -> str:
    canon = SITE + url_of(page["slug"])
    nav_html = "".join(f'<a href="{url_of(s)}"{" aria-current=page" if s == page["slug"] else ""}>{html.escape(l)}</a>' for s, l in nav)
    toc_html = ""
    if page["type"] == "article" and len(toc) >= 3:
        toc_html = '<nav class="toc" aria-label="On this page"><p>On this page</p><ol>' + "".join(
            f'<li><a href="#{i}">{html.escape(n)}</a></li>' for i, n in toc) + "</ol></nav>"
    hero = hero_src(page)
    hero_html = (f'<figure class="hero"><img src="{hero}" alt="{html.escape(page.get("image_alt", page["h1"]))}" '
                 'width="1200" height="800" fetchpriority="high"></figure>') if hero else ""
    og_img = SITE + (hero or "/static/bioguard.jpg")
    meta_line = f'<p class="meta">By the Gardenizi team · Updated {date.fromisoformat(updated).strftime("%B %-d, %Y")}</p>' if page["type"] == "article" else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(page["title"])}</title>
<meta name="description" content="{html.escape(page["description"])}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="{"article" if page["type"] == "article" else "website"}">
<meta property="og:title" content="{html.escape(page["title"])}">
<meta property="og:description" content="{html.escape(page["description"])}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/static/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Proza+Libre:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/static/style.css">
<script type="application/ld+json">{jsonld(page, updated)}</script>
</head>
<body>
<header class="top"><div class="wrap top-in">
<a class="brand" href="/"><img src="/static/logo.png" alt="Gardenizi" width="120" height="39"><span>{SITE_NAME}</span></a>
<nav class="nav" aria-label="Main">{nav_html}</nav>
</div></header>
<main class="wrap">
<article class="page page-{page["type"]}">
<h1>{html.escape(page["h1"])}</h1>
{meta_line}
{hero_html}
{toc_html}
{body}
</article>
</main>
<footer class="foot"><div class="wrap">
<p><strong>{SITE_NAME}</strong> is published by <a href="https://us.gardenizi.com/?utm_source=rodentrepellentpouch&amp;utm_medium=referral&amp;utm_campaign=emd" rel="noopener">Gardenizi</a>, ZENGREEN LLC, 7901 4th St N Ste 300, St. Petersburg, FL 33702, USA. Contact: <a href="mailto:support@gardenizi.com">support@gardenizi.com</a>.</p>
<p><a href="/about/">About &amp; editorial standards</a> · <a href="/privacy/">Privacy</a></p>
<p class="small">Information here is general guidance, not professional pest-control advice. Always follow the product label.</p>
</div></footer>
</body>
</html>
"""


def main() -> None:
    pages = [parse(p) for p in sorted((ROOT / "content").glob("*.md"))]
    slugs = {p["slug"] for p in pages}
    # Top nav kept short; every guide is linked from the home page "Guides" section.
    nav = [("do-rodent-repellent-pouches-work", "Do they work?"), ("best-rodent-repellent-pouches", "Best pouches"),
           ("rodent-repellent-pouches-for-car-engine", "Car"), ("rodent-repellent-pouches-for-rv-camper", "RV"),
           ("rodent-repellent-pouches-for-boat", "Boat"), ("about", "About")]
    nav = [(s, l) for s, l in nav if s in slugs]

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "static", OUT / "static")
    broken = []
    for p in pages:
        updated = p.get("updated") or date.today().isoformat()
        body, toc = render_body(p)
        for link in re.findall(r'href="(/[^"#?]*)', body):
            target = link.strip("/") or "index"
            if not target.startswith("static") and target not in slugs:
                broken.append((p["slug"], link))
        dest = OUT / "index.html" if p["slug"] == "index" else OUT / p["slug"] / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(layout(p, body, toc, nav, updated), encoding="utf-8")

    (OUT / "404.html").write_text(layout({"slug": "404", "type": "page", "title": "Page not found", "h1": "Page not found",
                                          "description": "This page does not exist."},
                                         '<p>That page does not exist. Start from the <a href="/">guide home</a>.</p>', [], nav,
                                         date.today().isoformat()).replace('<link rel="canonical" href="https://rodentrepellentpouch.com/404/">', '<meta name="robots" content="noindex">'), encoding="utf-8")
    urls = "".join(f"<url><loc>{SITE}{url_of(p['slug'])}</loc><lastmod>{p.get('updated') or date.today().isoformat()}</lastmod></url>" for p in pages)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    (OUT / "CNAME").write_text("rodentrepellentpouch.com", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"built {len(pages)} pages -> {OUT}")
    if broken:
        print("BROKEN internal links:", broken)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
