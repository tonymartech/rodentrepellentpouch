"""Place inline images from img-src/inline.tsv into their articles (idempotent).

Each row: id, slug, "## heading", scene, alt. The image goes after the first paragraph under that
heading (or right under the heading if the section opens with a list/table). Rows whose
static/img/<id>.jpg does not exist yet are skipped.
Run: .venv/bin/python insert_inline.py
"""
from pathlib import Path

ROOT = Path(__file__).parent

for row in (ROOT / "img-src/inline.tsv").read_text(encoding="utf-8").splitlines():
    cols = row.split("\t")
    if len(cols) < 5:
        continue
    img_id, slug, heading, _scene, alt = cols[:5]
    src = f"/static/img/{img_id}.jpg"
    if not (ROOT / src.lstrip("/")).exists():
        print("skip (no image yet)", img_id)
        continue
    md_path = ROOT / "content" / f"{slug}.md"
    lines = md_path.read_text(encoding="utf-8").split("\n")
    if any(src in ln for ln in lines):
        continue
    try:
        h = lines.index(heading)
    except ValueError:
        print("HEADING NOT FOUND", img_id, heading)
        continue
    i = h + 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    at = h + 1
    if i < len(lines) and lines[i][:1].isalpha():  # plain paragraph: put image after it
        while i < len(lines) and lines[i].strip():
            i += 1
        at = i
    tag = f"![{alt}]({src}){{: .inline loading=lazy width=1200 height=800}}"
    lines[at:at] = ["", tag]
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print("placed", img_id)
