#!/bin/bash
# Gen article images with codex CLI (ChatGPT subscription), JOBS in parallel (default 4). Skips existing.
#   img-src/prompts.tsv  hero:   slug<TAB>scene                       -> static/img/<slug>.jpg
#   img-src/inline.tsv   inline: id<TAB>slug<TAB>## heading<TAB>scene<TAB>alt -> static/img/<id>.jpg
# Inline images are placed in the article by insert_inline.py.
cd "$(dirname "$0")"

gen_one() {
  local id="$1" scene="$2"
  local out="static/img/$id.jpg" png="$PWD/img-src/$id.png" log="img-src/$id.log"
  [ -f "$out" ] && return
  if [ ! -f "$png" ]; then
    echo "gen $id $(date +%T)"
    codex exec --skip-git-repo-check --sandbox workspace-write "Call the built-in image_gen tool exactly once. Do not read any skill files. Generate a photorealistic editorial photo, landscape 3:2: $scene Natural colors, magazine quality. NO text, NO words, NO logos, NO brand names, NO rodents or animals unless the scene explicitly names a pet. After generating, copy the resulting PNG file to the absolute path $png and print that path." < /dev/null > "$log" 2>&1
    # codex often cannot see its own output; it is saved under generated_images/<session id>/
    if [ ! -f "$png" ]; then
      local sid; sid=$(grep -m1 '^session id:' "$log" | awk '{print $3}')
      local new; new=$(ls -t ~/.codex/generated_images/"$sid"/*.png 2>/dev/null | head -1)
      [ -n "$sid" ] && [ -n "$new" ] && cp "$new" "$png"
    fi
  fi
  if [ -f "$png" ]; then
    sips -s format jpeg -s formatOptions 78 --resampleHeightWidth 800 1200 "$png" --out "$out" >/dev/null && echo "ok $id $(du -h "$out" | cut -f1)"
  else
    echo "FAIL $id (see $log)"
  fi
}
export -f gen_one

{ awk -F'\t' 'NF>=2 {print $1"\t"$2}' img-src/prompts.tsv 2>/dev/null
  awk -F'\t' 'NF>=5 {print $1"\t"$4}' img-src/inline.tsv 2>/dev/null; } |
  while IFS=$'\t' read -r id scene; do [ -f "static/img/$id.jpg" ] || printf '%s\0%s\0' "$id" "$scene"; done |
  xargs -0 -n 2 -P "${JOBS:-4}" bash -c 'gen_one "$0" "$1"'
