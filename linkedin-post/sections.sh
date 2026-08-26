#!/usr/bin/env bash
# Prints each section's top/bottom plus the gap left above the footer.
set -euo pipefail
OUT=$(cd "$(dirname "$0")" && pwd)
python3 - "$OUT" <<'PY'
import sys,os
o=sys.argv[1]; s=open(os.path.join(o,'card.html')).read()
s=s.replace("</body>","""<script>
const sel=['.eyebrow','h1','.method','.dcap','.swot','.findings','.takeaway','footer'];
const L=sel.map(q=>{const r=document.querySelector(q).getBoundingClientRect();
return q+' '+Math.round(r.top)+'-'+Math.round(r.bottom);});
const t=document.querySelector('.takeaway').getBoundingClientRect().bottom;
const f=document.querySelector('footer').getBoundingClientRect();
L.push('GAP-above-footer='+Math.round(f.top-t));
L.push('footerBottom='+Math.round(f.bottom)+' limit=1302');
document.title=L.join(' @@ ');</script></body>""")
open(os.path.join(o,'.sec.html'),'w').write(s)
PY
/opt/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell --headless --disable-gpu \
  --no-sandbox --hide-scrollbars --force-device-scale-factor=2 --window-size=1080,1350 \
  --virtual-time-budget=4000 --dump-dom "file://$OUT/.sec.html" 2>/dev/null \
  | grep -o '<title>[^<]*</title>' | sed 's/<[^>]*>//g' | sed 's/ @@ /\n/g'
rm -f "$OUT/.sec.html"
