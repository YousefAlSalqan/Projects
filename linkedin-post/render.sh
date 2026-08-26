#!/usr/bin/env bash
# Renders card.html to LinkedIn-ready PNGs (1200x1200 @2x) in dark and light.
set -euo pipefail
CHROME=/opt/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell
OUT=$(cd "$(dirname "$0")" && pwd)

render () { # $1=theme  $2=outfile
  local tmp="$OUT/.tmp-${1:-default}.html"
  sed "s/<html lang=\"en\">/<html lang=\"en\" data-theme=\"$1\">/" "$OUT/card.html" > "$tmp"
  "$CHROME" --headless --disable-gpu --no-sandbox --hide-scrollbars \
    --force-device-scale-factor=2 --window-size=1080,1350 \
    --default-background-color=00000000 \
    --virtual-time-budget=4000 \
    --screenshot="$OUT/$2" "file://$tmp" >/dev/null 2>&1
  rm -f "$tmp"
}

render ""    industry5-linkedin-dark.png   # dark is the default palette
render light industry5-linkedin-light.png
