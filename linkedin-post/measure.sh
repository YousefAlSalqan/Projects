#!/usr/bin/env bash
# Reports the card's natural content height vs the 1350px canvas.
set -euo pipefail
OUT=$(cd "$(dirname "$0")" && pwd)
python3 - "$OUT" <<'PY'
import sys,os
o=sys.argv[1]; s=open(os.path.join(o,'card.html')).read()
s=s.replace("</body>","""<script>const c=document.querySelector('.card'),f=document.querySelector('footer');
document.title=JSON.stringify({scroll:c.scrollHeight,client:c.clientHeight,
slack:c.clientHeight-c.scrollHeight,footerBottom:Math.round(f.getBoundingClientRect().bottom)});</script></body>""")
open(os.path.join(o,'.meas.html'),'w').write(s)
PY
/opt/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell --headless --disable-gpu --no-sandbox \
  --hide-scrollbars --force-device-scale-factor=2 --window-size=1080,1350 --virtual-time-budget=4000 \
  --dump-dom "file://$OUT/.meas.html" 2>/dev/null | grep -o '<title>[^<]*</title>' | sed 's/<[^>]*>//g'
rm -f "$OUT/.meas.html"
