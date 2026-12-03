#!/bin/bash
# Gen hero images with codex CLI (ChatGPT subscription), one at a time. Skips existing.
# img-src/prompts.tsv: slug<TAB>scene. Output: static/img/<slug>.jpg (1200x800).
cd "$(dirname "$0")"
while IFS=$'\t' read -r slug scene; do
  [ -z "$slug" ] && continue
  out="static/img/$slug.jpg"; png="$PWD/img-src/$slug.png"
  [ -f "$out" ] && continue
  if [ ! -f "$png" ]; then
    echo "gen $slug $(date +%T)"
    marker=$(mktemp); 
    codex exec --skip-git-repo-check --sandbox workspace-write "Call the built-in image_gen tool exactly once. Do not read any skill files. Generate a photorealistic editorial photo, landscape 3:2: $scene Natural colors, magazine quality. NO text, NO words, NO logos, NO brand names, NO rodents or animals unless the scene explicitly names a pet. After generating, copy the resulting PNG file to the absolute path $png and print that path." < /dev/null > "img-src/$slug.log" 2>&1
    # codex often cannot see its own output; take the newest image it saved after the marker
    if [ ! -f "$png" ]; then
      new=$(find ~/.codex/generated_images -type f -name '*.png' -newer "$marker" -print0 | xargs -0 ls -t 2>/dev/null | head -1)
      [ -n "$new" ] && cp "$new" "$png"
    fi
    rm -f "$marker"
  fi
  if [ -f "$png" ]; then
    sips -s format jpeg -s formatOptions 78 --resampleHeightWidth 800 1200 "$png" --out "$out" >/dev/null && echo "ok $slug $(du -h "$out" | cut -f1)"
  else
    echo "FAIL $slug (see img-src/$slug.log)"
  fi
done < img-src/prompts.tsv
