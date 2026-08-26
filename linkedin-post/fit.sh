#!/usr/bin/env bash
# Renders, then reports (from the actual pixels) the dead band between the
# takeaway panel and the footer. Target: ~40px.
set -euo pipefail
OUT=$(cd "$(dirname "$0")" && pwd)
"$OUT/render.sh"
python3 - "$OUT" <<'PY'
import sys,os
o=sys.argv[1]
exec(open(os.path.join(o,'.probe.py')).read().split("w,h,nch,rows=rows_of")[0])
w,h,nch,rows=rows_of(os.path.join(o,'industry5-linkedin-dark.png'))
PANEL,BG=(16,24,39),(8,13,24)
def at(y,x): r=rows[y]; return tuple(r[x*nch:x*nch+3])
def near(p,q,t=5): return all(abs(a-b)<=t for a,b in zip(p,q))
panel=[y for y in range(h) if near(at(y,1200),PANEL)]
tb=panel[-1]//2 if panel else -1
ink=[y for y in range(tb*2+6,h) if any(not near(at(y,x),BG,10) for x in range(140,2040,3))]
ft=ink[0]//2 if ink else -1
print(f"takeaway bottom={tb}  footer ink starts={ft}  DEAD BAND={ft-tb}px  (target ~40)")
print(f"last ink row={max(ink)//2 if ink else '-'} / 1350")
PY
