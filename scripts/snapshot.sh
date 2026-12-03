#!/usr/bin/env bash
# Screenshot every SVG in assets/ at its first frame (t = 0), the way GitHub
# Mobile and link previews show it, using headless Chrome. Look through the
# PNGs: nothing should be blank, cut off or overlapping.
#
# Usage:  scripts/snapshot.sh [out-dir]    (default: /tmp/profile-snapshots)
# Needs:  google-chrome or chromium on PATH.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
out="${1:-/tmp/profile-snapshots}"
mkdir -p "$out"

chrome="$(command -v google-chrome || command -v chromium || command -v chromium-browser || true)"
[[ -n "$chrome" ]] || { echo "google-chrome or chromium is required" >&2; exit 1; }

for svg in "$root"/assets/*.svg; do
  name="$(basename "$svg" .svg)"
  read -r w h < <(grep -o -m1 'width="[0-9]*" height="[0-9]*"' "$svg" | tr -dc '0-9 \n' | awk '{print $1, $2}')
  # A wrapper page pins the size. Forcing reduced motion switches every
  # animation off, which leaves exactly the base attributes: the frame a
  # static renderer shows. (--virtual-time-budget=0 would hang on the
  # infinite animations, so it is not used.)
  page="$out/$name.html"
  printf '<html><body style="margin:0;background:#0d1117"><img src="file://%s" width="%s" height="%s"></body></html>' \
    "$svg" "$w" "$h" > "$page"
  "$chrome" --headless=new --disable-gpu --hide-scrollbars --force-prefers-reduced-motion \
    --window-size="$w,$h" --screenshot="$out/$name.png" "file://$page" >/dev/null 2>&1
  rm "$page"
  echo "$out/$name.png  (${w}x${h})"
done
