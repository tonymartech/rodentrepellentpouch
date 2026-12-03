# Content contract - rodentrepellentpouch.com

Site: rodentrepellentpouch.com, run by Gardenizi (ZENGREEN LLC, 7901 4th St N Ste 300, St. Petersburg, FL 33702, USA; support@gardenizi.com).
Audience: US homeowners, RV/boat/car owners, people with garages, sheds, barns. Plain, practical American English.
Goal: be the most useful, honest resource on rodent repellent pouches; send buyers to Gardenizi.

## File format
One Markdown file per page in `content/<slug>.md`:

```
---
title: <SEO title, 50-60 chars>
description: <meta description, 140-160 chars>
h1: <on-page H1>
slug: <slug, same as filename; "index" for home>
type: article | page
updated: 2026-12-03
image: /static/img/<slug>.jpg
image_alt: <specific description of the hero photo, 10-20 words>
nav: <optional short label if page belongs in top nav>
---
<markdown body>
```

## Images (required for every article)
- Every article gets 3 photos generated with codex CLI (ChatGPT plan, not a paid API): 1 hero + 2 inline.
  - Hero: add `<slug><TAB><scene>` to `img-src/prompts.tsv` -> `static/img/<slug>.jpg`.
  - Inline: add `<slug>-2` and `<slug>-3` rows to `img-src/inline.tsv` as `id<TAB>slug<TAB>## exact heading<TAB>scene<TAB>alt`, pick sections a photo actually helps (placement, prep, signs, sealing).
  - Run `JOBS=5 ./gen_images.sh` (parallel, about 2 min per image per slot), then `.venv/bin/python insert_inline.py` to place inline images under their headings.
- Scene: realistic editorial photo, no text, no logos, no rodents, no dead animals. Alt text describes what is actually in the photo.
- Add the page to the "Guides" list on `content/index.md`.

## Body rules
- First paragraph answers the search question directly in 2-3 sentences.
- Use H2/H3, short paragraphs, at least one table where comparison fits, a short FAQ (3-5 Qs, as `## FAQ` then `### Question` + answer).
- Length: articles 1,200-1,800 words; comparison pages 1,000-1,500; page type 300-800.
- Cite public sources inline as Markdown links (EPA, university Extension, CDC, manufacturer pages, retailer spec pages). Every number needs a source link or must be clearly framed as a rule of thumb.
- Internal links: link to 2-4 other pages of this site using `/<slug>/` (home is `/`). Valid slugs are listed below.
- Product call-to-action: insert the line `[[cta]]` on its own line where a buying nudge fits (max 2 per page, usually after the "what to buy/how to use" section and near the end). Do not write product links yourself.
- Brand voice: helpful, honest, not hype. It is fine to say pouches are one layer and sealing entry points matters most. Gardenizi is the site owner; mention it naturally at most once outside CTA.

## Hard claim rules (EPA FIFRA 25(b) minimum-risk products)
- Never: kill, kills, lethal, poison, bait, eliminate, exterminate, guarantee/guaranteed, "100% safe", "non-toxic", "chemical-free", "EPA approved/registered/recommended", "clinically proven".
- Do not link rodents to disease (no hantavirus, plague, salmonella talk) in any sentence that is near or about a product. A neutral cleanup-safety line citing CDC is OK only on cleanup topics, far from any CTA.
- Pets/kids: say "keep pouches out of reach of children and pets" and "plant oils can bother cats; ask your vet"; never claim absolute safety.
- No fake testing claims, no invented reviews, no fake author credentials. Say "we compared labels and published specs" rather than "we tested for 8 weeks".
- Competitor brands: describe factually from their public labels/listings; no disparagement.

## Valid slugs (internal links)
- `/` Rodent Repellent Pouches (pillar)
- `/do-rodent-repellent-pouches-work/`
- `/how-long-do-rodent-repellent-pouches-last/`
- `/how-many-rodent-repellent-pouches-do-i-need/`
- `/when-to-put-out-rodent-repellent-pouches/`
- `/rodent-repellent-pouches-for-car-engine/`
- `/rodent-repellent-pouches-for-rv-camper/`
- `/rodent-repellent-pouches-for-boat/`
- `/rodent-repellent-pouches-for-garage-and-shed/`
- `/fresh-cab-vs-grandpa-gus/`
- `/grandpa-gus-vs-mighty-mint/`
- `/best-rodent-repellent-pouches/`
- `/are-rodent-repellent-pouches-safe-for-pets/`
- `/rodent-repellent-pouches-for-lawn-mower-and-tractor/`
- `/rodent-repellent-pouches-for-storage-unit/`
- `/rodent-repellent-pouches-for-attic/`
- `/rodent-repellent-pouches-for-cabin/`
- `/repellent-pouches-vs-ultrasonic-repellers/`
- `/do-dryer-sheets-keep-mice-away/`
- `/homemade-peppermint-mouse-repellent-pouches/`
- `/about/`

## Known facts (verify/cite when used)
- "mouse repellent pouches" ~5,400 US searches/month (Google Keyword Planner).
- Fresh Cab (EarthKind): EPA-registered botanical (balsam fir oil); label: 1 pouch per 125 sq ft for prevention, 1 per 8 sq ft for active problems - https://www.earthkind.com
- Grandpa Gus's: 0.57% peppermint oil + 0.43% cinnamon oil, 25(b) - https://www.tractorsupply.com/tsc/product/grandpa-guss-mouse-repellent-pouches-12-pack-2519435
- Extension view on peppermint/commercial botanical repellents: limited/short-lived effect - https://ask.extension.org/kb/faq.php?id=818750 , NC State Extension.
- EPA 25(b) conditions: https://www.epa.gov/minimum-risk-pesticides/conditions-minimum-risk-pesticides
- Exclusion is the most successful house mouse control (UC IPM): https://ipm.ucanr.edu/home-and-landscape/house-mouse/
