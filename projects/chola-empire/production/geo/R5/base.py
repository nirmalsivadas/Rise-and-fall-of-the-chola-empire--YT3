import sys
from pathlib import Path as P
import json,hashlib
sys.path.insert(0,'production/geo')
import atlas as a
from PIL import Image
d=P('production/geo/R5')
a.n=0
a.w=d/'work'
a.frames=json.loads((a.w/'frames.json').read_text())
for k,(l,b,r,t) in a.frames.items():
 a.n=29 if k=='east' else 0
 a.base(k).resize((1920,1080),Image.Resampling.LANCZOS).save(d/(k+'.png'))
 s=(r-l)/1920
 (d/(k+'.pgw')).write_text('\n'.join(map(str,[s,0,0,-s,l+s/2,t-s/2])))
 print(k,flush=True)
