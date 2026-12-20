"""Chola picture pass. Run from the Chola directory. Timings come exclusively from assembly01."""
from pathlib import Path as P
import sys,math,os,subprocess as sp
sys.path.insert(0,'production/assembly01')
import cut as c
from cut import cv,np,Image,ImageDraw,model,media,smooth,shots,inputs,stamp_image,W,H
from concurrent.futures import ThreadPoolExecutor
c.use_locked_maps()
assert not any(s['kind']=='Placeholder' for s in shots.values())
C=P('cache/gate_e');R=P('reviews/gate_e');Q=P('reports/gate_e');A=P('production/assembly01/gate_e')
cv.setNumThreads(1)
# Screen coordinates for the end of the gentle push. A bias from centre adds a slow pan.
aim={3:(.37,.45),5:(.44,.4),7:(.58,.56),9:(.29,.63),20:(.6,.5),23:(.62,.55),25:(.38,.24),27:(.5,.36),30:(.46,.38),31:(.23,.56),34:(.64,.54),38:(.38,.7),40:(.71,.52),42:(.54,.49),45:(.35,.5),48:(.49,.54),54:(.71,.42),57:(.61,.55),63:(.37,.51)}
# Highlight positions are relative to the projected image.
water={5:(.65,.72),8:(.41,.66),9:(.46,.55),21:(.19,.54),31:(.69,.65),33:(.49,.36),37:(.52,.45),38:(.34,.74),63:(.38,.61)}
def plaque(s,k):
 ch=s['start'] in c.starts.values()
 heading=s['chapter_title'] if ch else s['overlay']
 if heading in ('','—'):return
 extra=('CHAPTER  '+s['chapter'][1:]+('    /    '+s['overlay'] if s['overlay']!='—' else '')) if ch else ''
 sz=39 if ch else 35
 width=math.ceil(max(c.length(heading,c.font('body',sz)),c.length(extra,c.font('caps',23),2)))+74
 assert width<1370
 h=128 if ch else 80
 im=Image.new('RGBA',(width,h));d=ImageDraw.Draw(im)
 d.rectangle((0,0,width-1,h-1),fill=(15,31,35,238),outline='#453620',width=2)
 d.rectangle((5,5,width-6,h-6),outline='#c4a672',width=2)
 if ch:c.text(d,35,37,extra,'caps',23,'#f2cb85','l',2)
 c.text(d,35,83 if ch else 39,heading,'body',sz,'#fff2d3','l')
 return np.asarray(im)
def caption(lines):
 size=43
 while max(c.font('caps',size).getlength(s) for s in lines)>1670:size-=1
 w=math.ceil(max(c.font('caps',size).getlength(s) for s in lines))+62
 h=len(lines)*53+24
 im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
 d.rounded_rectangle((0,0,w-1,h-1),radius=9,fill=(10,22,30,231))
 for j,line in enumerate(lines):c.text(d,w//2,37+53*j,line,'caps',size,'#fffefa')
 return np.asarray(im)
def frames(k,s,indices=None):
 if k in c.locked or k=='001':
  yield from c.renderframes(k,s,indices);return
 i=int(k);n=s['end']-s['start']
 src=np.array(Image.open(inputs[k]).convert('RGB'))
 p=plaque(s,k);delay={44:27,60:25}.get(i,3)
 subs=[(a-s['start'],b-s['start'],caption(lines)) for a,b,lines in s['cues']]
 move=s['motion']=='push'
 if not move:still=cv.resize(src,(W,H),interpolation=cv.INTER_CUBIC)
 if i in water:
  x,y=water[i];rng=np.random.default_rng(370+i)
  glints=[(round(W*x+rng.normal()*104),round(H*y+rng.normal()*22),rng.random(),int(rng.integers(5,22))) for _ in range(34)]
 for j in (range(n) if indices is None else indices):
  u=j/(n-1);t=.45*u+.55*smooth(u)
  if move:
   z=1+.05*t;ax,ay=aim.get(i,(.5,.5));scale=W*z/src.shape[1]
   ty=(1-z)*ay*H if i!=13 else H*.50-scale*(617-88*t)
   mat=np.float32([[scale,0,(1-z)*ax*W],[0,scale,ty]])
   frame=cv.warpAffine(src,mat,(W,H),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  else:frame=still.copy()
  if i in water:
   for gx,gy,ph,w in glints:
    v=(ph+1.38*u)%1
    if v>.5:continue
    x0=gx+int(24*v);y0=gy+int(5*v)
    patch=frame[y0:y0+2,x0:x0+w]
    cv.addWeighted(patch,1.,patch,0,round(33*math.sin(2*math.pi*v)*math.sin(math.pi*u)),dst=patch)
  if i in (61,62):
   point=259.53 if i==61 else 262.08
   mix=smooth(((s['start']+j)/30-point+.24)/.48)
   for patch,dim in [(frame[:,:960],mix),(frame[:,960:],1-mix)]:
    cv.convertScaleAbs(patch,dst=patch,alpha=1-.115*dim,beta=3*dim)
  if p is not None and j>=delay:
   end=min(n,delay+(122 if s['start'] in c.starts.values() else 104))
   amt=smooth((j-delay+1)/9)*smooth((end-j)/10)
   if amt:stamp_image(frame,p,68,56+round(10*(1-amt)),amt)
  for a,b,sub in subs:
   if a<=j<b:stamp_image(frame,sub,(W-sub.shape[1])//2,1007-sub.shape[0])
  if s['entry']=='fade' and j<10:
   amt=smooth((j+1)/10);frame=cv.convertScaleAbs(frame,alpha=amt,beta=22*(1-amt))
  if i==63 and j>=n-8:
   amt=smooth((n-1-j)/8);frame=cv.convertScaleAbs(frame,alpha=amt,beta=21*(1-amt))
  yield frame
rev=model.digest([c.version(),model.sha(P(__file__))])
def build(k):
 s=shots[k]
 if k in c.locked:out,hit=c.clip(k)
 elif k=='001':
  out=P(model.read(P('reviews/maps_R6/QA_R6.json'))['shots'][k])
  if not media.cached(out):out=C/('CH001_'+rev[:16]+'.mp4');media.produce(out,lambda p:c.encode(p,k,s,frames))
  hit=True
 else:
  key=model.digest([rev,s])
  out=C/(s['sid']+'_'+key[:18]+'.mp4')
  hit=media.cached(out)
  media.produce(out,lambda p:c.encode(p,k,s,frames))
 assert media.cached(out)
 if k in c.locked:assert model.sha(out)==s['source_hash']
 row=dict(shot=s['sid'],asset=s['asset'],chapter=s['chapter'],start=s['start'],end=s['end'],entry=s['entry'],movement='R6 locked' if k in c.locked else 'City tilt and push' if k=='013' else s['motion'],source=inputs[k].as_posix(),input_hash=model.sha(inputs[k]),clip=out.as_posix(),digest=model.sha(out))
 model.write(C/(s['sid']+'.json'),row)
 print(k,'reused' if hit else 'encoded',flush=True)
 return row
def main():
 with ThreadPoolExecutor(max_workers=3) as pool:items=list(pool.map(build,shots))
 c.table(Q/'Shot_ledger.csv',items)
 c.write(C/'picture.ffconcat','ffconcat version 1.0\n'+''.join(f"file '{P(a['clip']).resolve().as_posix()}'\nduration {(a['end']-a['start'])/30:.9f}\n" for a in items))
 c.write(R/'Chola_English.srt',c.srt())
 meta=';FFMETADATA1\ntitle=The Chola Empire — From Early Kings to Its Fall\n'
 for (ch,t),end in zip(c.starts.items(),list(c.starts.values())[1:]+[8068]):
  meta+=f'[CHAPTER]\nTIMEBASE=1/30\nSTART={t}\nEND={end}\ntitle={c.names[ch]}\n'
 c.write(C/'chapters.ffmeta',meta)
 model.write(C/'picture.json',dict(clips=items,revision=c.m['revision'],signature=rev))
if __name__=='__main__':main()
