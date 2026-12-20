"""Review cut only. Run from the Chola project. No mutations of project.json or approvals."""
from pathlib import Path as P
import csv, json, math, sys, os, re, subprocess as sp, time, zipfile, hashlib
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import cv2 as cv
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,str(P('../..').resolve()))
import model,media,workflow
cv.setNumThreads(2)
D=P('.');A=P('production/assembly01');C=P('cache/assembly01')
R=P('reviews/assembly01');Q=P('reports/assembly01')
m=model.load(D)
base=model.read(P('checkpoints/000024.json'))
for field in ('order','shots','editorial','profile','durationFrames','audio','id'):
 assert m[field]==base[field],field
def rows(f):return list(csv.DictReader(P(f).open(encoding='utf-8-sig',newline='')))
def read(f):return P(f).read_text(encoding='utf-8-sig')
def write(f,s):P(f).write_text(s,encoding='utf8')
def table(f,rs):
 with P(f).open('w',encoding='utf-8-sig',newline='') as o:
  w=csv.DictWriter(o,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
plans=rows('development/SHOT_MANIFEST.csv');queue=rows('development/ASSET_QUEUE.csv')
segments=rows('development/timing.csv')
names=dict(re.findall('^## (K..) · (.+)$',read('development/CHAPTERS.md'),re.M))
assert len(plans)==len(queue)==len(m['order'])==63 and len(names)==7 and len(segments)==37
starts={};parts={}; shots={};inputs={};maps={}
W,H,F=1920,1080,30
assert m['durationFrames']==8068
cards={k:(h,note) for k,h,note in (s.split('|') for s in read(A/'cards.psv').splitlines())}
reviewed=model.read(P('reviews/D2/M3_manifest.json'))['assets']
reg=m['assets']
assert m['audio']==dict(lead=dict(role='voice',asset='narration',anchor='CH001',offset=0,trim=0,gain=1))
original=reg['narration'];audio=P(original['file'])
assert model.sha(audio)==base['assets']['narration']['sha256']==original['sha256']
for (sid,x,t),plan,q in zip(media.spans(m),plans,queue):
 k=sid[2:];key=x['asset'];s=int(plan['start']);e=int(plan['end_exclusive'])
 assert s==t and e==s+x['frames'] and plan['shot']==q['shot']==sid and key==plan['asset']==q['asset']
 assert plan['cue']==x['caption'] and not x['layers']
 ch=plan['chapter'];starts.setdefault(ch,t)
 a=reg.get(key)
 if key.startswith('MAP'):
  assert a and a['sha256']==q['sha256']==reviewed[key]['sha256'] and q['status'] in ('Reviewed','Approved')
  xy=model.read(P('production/geo/work')/(k+'.json'))
  assert not xy['issues']
  maps[k]=xy;kind='Map'
 elif a and a['state'] in ('approved','final'):
  kind='Illustration'
 else:
  assert k in cards;kind='Placeholder'
 if kind!='Placeholder':
  path=P(a['file']);assert model.sha(path)==a['sha256']
  with Image.open(path) as im:
   assert im.format in ('PNG','JPEG','WEBP') and (im.width*9==im.height*16 or (k=='013' and im.size==(864,1152) and a['sha256']=='78f40c249b5d78299b12058ce8cc2a1c2b769e38077ffdc29e195cc1f86c2923'))
   if kind=='Map': assert im.size==(3840,2160)
   im.verify()
  inputs[k]=path
 shots[k]=dict(sid=sid,kind=kind,asset=key,chapter=ch,chapter_title=names[ch],start=s,end=e,
   title=plan['title'],caption=x['caption'],motion=x['motion'],entry=x['transition'],overlay=plan['overlay'],
   card=cards[k] if kind=='Placeholder' else None,source_hash=a['sha256'] if kind!='Placeholder' else '')
assert len(maps)==15
# Pin approved, captioned R6 video separately from the original static D2 plates.
locked={}
def use_locked_maps():
 manifest=P('production/geo/R6/locked/MAP_LOCK.json')
 if model.sha(manifest)!='649393fca904af5b04c5707749a51a32152f1d7675c8b3d4083e9ae9c0cd80eb':
  raise ValueError('The approved map manifest has changed')
 items=model.read(manifest)['shots']
 if set(items)!=set(maps):raise ValueError('R6 map IDs changed')
 for k,item in items.items():
  if any(item[x]!=shots[k][x] for x in ('asset','start','end')) or model.sha(P(item['file']))!=item['sha256']:
   raise ValueError(f'CH{k} no longer matches the approved R6 map')
 for k,item in items.items():
  inputs[k]=P(item['file'])
  shots[k]['source_hash']=item['sha256']
 locked.update(items)

def stamp(f):return workflow.stamp(f,F)
def tc(f):return f'{f//1800:02}:{f//30%60:02}:{f%30:02}'
def balance(text):
 if len(text)<=43:return [text]
 words=text.split()
 def cost(i):
  a=' '.join(words[:i]);b=' '.join(words[i:])
  return abs(len(a)-len(b))+(20 if words[i-1].lower() in ('and','the','of','a','to','in','at','an','from','with','his','their','for','its','one') else 0)-(9 if a.endswith(',') else 0)
 j=min(range(1,len(words)),key=cost)
 return [' '.join(words[:j]),' '.join(words[j:])]
cuts={}
for row in read(A/'splits.txt').splitlines():
 if row.startswith('#') or not row.strip(): continue
 k,t,s=row.split(' ',2);cuts.setdefault(k,[]).append((round(float(t)*F),s))
cues=[]
for k,shot in shots.items():
 val=shot['caption'];start=shot['start']
 if k in ('044','060'):start=round(float(segments[27 if k=='044' else 35]['speech_in_s'])*F)
 tt=[]
 for loc,head in cuts.get(k,[])+[(shot['end'],None)]:
  mid=val.index(' '+head) if head else len(val)
  phrase=val[:mid];val=val[mid+1:];assert loc>start
  tt.append((start,loc,balance(phrase)));cues.append((start,loc,phrase,k))
  start=loc
 shot['cues']=tt
assert ' '.join(v for a,b,v,k in cues)==m['editorial']['narration']==read('development/SPOKEN.txt').strip()
for seg in segments:
 match=[r for r in plans if r['segment']==seg['id']]
 assert match[0]['start']==seg['frame_in'] and match[-1]['end_exclusive']==seg['frame_out_exclusive']
 assert ' '.join(r['cue'] for r in match)==re.sub(r'\[.*?\] |# ','',seg['verbatim'])
if __name__=='__main__' and 'timing' in sys.argv:
 for s,e,v,k in cues:
  print(k,'%6.2f %4.2f %4.1f'%(s/F,(e-s)/F,len(v)*F/(e-s)),v)
 sys.exit()
# 2D picture design. All drawing on a pending shot is typography or simple rules.
gold='#dfb979'; pale='#f9ecd0'; white='#fffaf2'; ink='#101f27'
fonts={'title':'BASKVILL.TTF','body':'georgia.ttf','italic':'georgiai.ttf','caps':'seguisb.ttf','roman':'pala.ttf'}
@lru_cache(maxsize=120)
def font(k,sz):
 return ImageFont.truetype('C:/Windows/Fonts/'+fonts[k],sz)
def length(s,f,gap=0):
 if not gap:return f.getlength(s)
 return sum(f.getlength(c) for c in s)+gap*(len(s)-1)
def text(d,x,y,s,k,size,col,align='m',spacing=0,maxw=1800,stroke=0):
 f=font(k,size)
 while length(s,f,spacing)>maxw:
  size-=1;f=font(k,size)
 width=length(s,f,spacing)
 left=round(x-{'m':.5,'l':0,'r':1}[align]*width)
 assert left>=0 and left+width<=W+1,(s,left,width)
 if spacing:
  run=0
  for c in s:
   d.text((left+round(run),y),c,font=f,fill=col,anchor='lm',stroke_width=stroke,stroke_fill='#271d18')
   run+=f.getlength(c)+spacing
 else:d.text((left,y),s,font=f,fill=col,anchor='lm',stroke_width=stroke,stroke_fill='#271d18')
def rule(d,y,w,colour,x=960):
 d.line((x-w,y,x-19,y),colour,2);d.line((x+19,y,x+w,y),colour,2)
 d.polygon([(x,y-7),(x+7,y),(x,y+7),(x-7,y)],fill=colour)
def smooth(x):return min(1.,max(0.,x))**2*(3-2*min(1.,max(0.,x)))
def fade(a,b,t):
 if t>=1:return b
 if t<=0:return a
 return cv.addWeighted(a,1-t,b,t,0)
@lru_cache(maxsize=1)
def paper():
 y,x=np.ogrid[:H,:W]
 glow=np.exp(-(((x-946)/953)**2+((y-372)/680)**2))
 grad=(np.array([10,20,28])+glow[:,:,None]*np.array([18,34,35])).astype(np.uint8)
 return Image.fromarray(grad)
def card(k,s):
 im=paper().copy();d=ImageDraw.Draw(im)
 text(d,129,107,'CHAPTER  '+s['chapter'][1:],'caps',27,gold,'l',4)
 d.line((381,85,381,129),'#8b8b72',2)
 text(d,414,106,s['chapter_title'],'italic',37,pale,'l',maxw=1120)
 text(d,1790,107,s['sid'],'caps',35,gold,'r',3)
 d.line((130,163,1790,163),'#617275',1)
 text(d,960,699,'ILLUSTRATION PENDING','caps',25,'#b4c5c7',spacing=6)
 rule(d,636,165,gold)
 bg=np.array(im)
 t,extra=s['card']
 text(d,960,427 if extra else 470,t,'title',111,white,maxw=1554)
 if extra:text(d,960,541,extra,'italic',47,gold,maxw=1510)
 return bg,np.array(im)
def hero():
 im=Image.open(inputs['001']).convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
 img=np.array(im);yy=np.arange(H,dtype=np.float32)/H
 amount=(.72*(1-np.clip((yy-.1)/.49,0,1))**1.15+.08)[:,None,None]
 base=((1-amount)*img+amount*np.array([12,22,29])).astype('uint8')
 im=Image.fromarray(base);d=ImageDraw.Draw(im)
 text(d,960,210,'THE CHOLA EMPIRE','title',125,white,spacing=12,maxw=1670)
 rule(d,308,318,'#ffe2a5')
 first=np.array(im)
 text(d,960,378,'From Early Kings to Its Fall','italic',60,white,stroke=1)
 return base,first,np.array(im)
def banner(s):
 # Preserve the separate locator inset and date cartouche.
 im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
 x=339 if s['sid']=='CH012' else 72
 title=s['chapter_title']
 wid=math.ceil(length(title,font('body',37)))+84
 assert x+wid<1364
 d.rectangle((x,55,x+wid,189),fill=(14,30,38,237))
 d.rectangle((x,55,x+5,189),fill=gold)
 text(d,x+40,92,'CHAPTER  '+s['chapter'][1:],'caps',21,gold,'l',4)
 text(d,x+39,144,title,'body',37,white,'l')
 return im
def composite(frame,tile,loc):
 # Both arrays are RGB.
 x,y,w,h=loc;frame[y:y+h,x:x+w]=tile
def labeltile(lines,is_map):
 size=46 if not is_map else 44
 f=font('caps',size)
 width=math.ceil(max(f.getlength(t) for t in lines))+62
 step=58 if not is_map else 55
 h=step*len(lines)+22
 im=Image.new('RGBA',(width,h))
 d=ImageDraw.Draw(im)
 if is_map:d.rounded_rectangle((0,0,width-1,h-1),radius=9,fill=(10,22,30,233))
 for i,t in enumerate(lines):
  d.text((width//2,9+step*i+step//2-1),t,fill='#ffffff',anchor='mm',font=f)
 return im
def stamp_image(frame,im,x,y,amt=1):
 box=frame[y:y+im.shape[0],x:x+im.shape[1]]
 a=im[:,:,3:4].astype('float32')*(amt/255)
 box[:]=box*(1-a)+im[:,:,:3]*a
def subtitle(k,data):
 res=[]
 if k=='001':return res
 for a,b,lines in data['cues']:
  is_map=k in maps
  if is_map and length(' '.join(lines),font('caps',44))<1210: lines=[' '.join(lines)]
  tile=labeltile(lines,is_map)
  x=(W-tile.width)//2;y=(1010 if is_map else 988)-tile.height
  if is_map:
   side=math.ceil(maps[k]['labels'][-1][1][2]/2)+61
   x=max(x,side)
   assert x+tile.width<W-69,(k,lines,x,tile.width)
   for name,box in maps[k]['labels'][:-1]:
    assert y>box[3]/2+20,(k,name,box,y)
  res.append((a-data['start'],b-data['start'],np.array(tile),x,y))
 return res
def intro_frame(t,h):
 a,b,c=h
 return fade(a,fade(b,c,smooth((t-43)/13)),smooth((t+2)/14))
# Small controlled moves. The label coordinates and every overlay transform together.
focus={'002':(.41,.54),'012':(.47,.54),'015':(.39,.4),'016':(.4,.61),'018':(.48,.32),'022':(.57,.58),'029':(.47,.4),'032':(.63,.5),'035':(.51,.54),'036':(.57,.60),'046':(.4,.51),'050':(.54,.61),'051':(.48,.52),'053':(.38,.5),'059':(.52,.51)}
def matrix(k,t):
 x,y=focus[k];out=k in ('016','035','036','050','059')
 zoom=1+.021*(1-t if out else t)
 xx=(1-zoom)*x*W;yy=(1-zoom)*y*H
 return np.array([[zoom/2,0,xx],[0,zoom/2,yy]],np.float64)
def validate_map(k):
 for t in (0,1):
  mtx=matrix(k,t)
  for name,(x,y,X,Y) in maps[k]['labels']:
   u,v=mtx@[x,y,1];u1,v1=mtx@[X,Y,1]
   assert u>36 and v>36 and u1<1880 and v1<1040,(k,name,u,v,u1,v1)
   for _,_,tile,tx,ty in subtitle(k,shots[k]):
    assert u1<tx-6 or u>tx+tile.shape[1]+6 or v1<ty-6 or v>ty+tile.shape[0]+6,(k,name,'caption')
def waves(k,t):
 # Underlying marks stay visible. No inferred routes or expansion of shaded areas.
 pts=maps[k]['points']
 targets={'012':['Thanjavur'],'015':['Thanjavur'],'016':['Madurai'],'018':['Takkolam'],'022':['Madurai','Anuradhapura'],'035':['Anuradhapura'],'036':['Barus'],'051':['Anuradhapura','Polonnaruwa'],'053':['Madurai'],'059':['Thanjavur','Madurai']}.get(k,[])
 for i,name in enumerate(targets):
  frac=(t-.14-.31*i)/.4
  if 0<frac<1:yield pts[name],frac
def renderframes(k,s,indices=None):
 if k in locked:
  cap=cv.VideoCapture(str(inputs[k]))
  try:
   for j in (range(s['end']-s['start']) if indices is None else indices):
    if int(cap.get(cv.CAP_PROP_POS_FRAMES))!=j:cap.set(cv.CAP_PROP_POS_FRAMES,j)
    ok,img=cap.read()
    if not ok:raise ValueError(f'Cannot read R6 map {k}, frame {j}')
    yield cv.cvtColor(img,cv.COLOR_BGR2RGB)
  finally:cap.release()
  return
 n=s['end']-s['start'];kind=s['kind'];tiles=subtitle(k,s)
 if kind=='Placeholder':
  no,body=card(k,s)
 elif k=='001':h=hero()
 elif kind=='Map':
  validate_map(k)
  src=cv.GaussianBlur(np.array(Image.open(inputs[k]).convert('RGB')),(5,5),.78)
  if k in ('002','012','053'):
   im=banner(s);x,y,X,Y=im.getbbox();badge=(np.array(im.crop((x,y,X,Y))),x,y)
 else:
  src=np.array(Image.open(inputs[k]).convert('RGB'))
  if k=='013':src=src[315:801]
  im=Image.new('RGBA',(W,H))
  if s['overlay']!='—':
   d=ImageDraw.Draw(im);text(d,126,130,s['overlay'],'body',46,white,'l',maxw=1620,stroke=2)
  if starts[s['chapter']]==s['start']:im.alpha_composite(banner(s),(0,158))
  badges=np.array(im)
 for j in (range(n) if indices is None else indices):
  t=j/(n-1);f=smooth(t)
  if kind=='Placeholder':
   frame=body.copy()
   if j<9:frame[250:608]=fade(no[250:608],body[250:608],smooth((j+3)/11))
   cv.line(frame,(130,163),(130+round(1660*t),163),(214,175,113),2,cv.LINE_AA)
  elif k=='001':frame=intro_frame(j,h).copy()
  elif kind=='Map':
   mat=matrix(k,f)
   frame=cv.warpAffine(src,mat,(W,H),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
   for (u,v),r in waves(k,t):
    cx,cy=map(round,mat@[2*u,2*v,1])
    tint=frame[cy-50:cy+50,cx-50:cx+50]
    ring=tint.copy();rad=round(18+21*r)
    cv.circle(ring,(50,50),rad,(100,57,31),4,cv.LINE_AA)
    cv.circle(ring,(50,50),rad,(255,239,181),2,cv.LINE_AA)
    tint[:]=fade(tint,ring,.86*math.sin(math.pi*r))
   if k in ('002','012','053'):stamp_image(frame,*badge,smooth((j+2)/9))
  else:
   z=1+.05*t if s['motion']=='push' else 1
   frame=cv.warpAffine(src,np.float32([[z*W/src.shape[1],0,(1-z)*960],[0,z*H/src.shape[0],(1-z)*540]]),(W,H),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
   stamp_image(frame,badges,0,0)
  if s['entry']=='fade' and j<10:
   amt=smooth((j+1)/10);frame=cv.convertScaleAbs(frame,alpha=amt,beta=22*(1-amt))
  for a,b,tile,x,y in tiles:
   if a<=j<b:stamp_image(frame,tile,x,y)
  if k=='063' and j>=n-8:
   amt=smooth((n-1-j)/8);frame=cv.convertScaleAbs(frame,alpha=amt,beta=21*(1-amt))
  yield frame
def test():
 for k,s in shots.items():
  if k in maps:validate_map(k)
  j=(s['end']-s['start'])//2
  img=next(renderframes(k,s,[j]))
  Image.fromarray(img).resize((800,450),Image.Resampling.LANCZOS).save(C/(k+'.jpg'),quality=94)
 print('Screen proofs',len(shots))
if __name__=='__main__' and 'proof' in sys.argv:use_locked_maps();test();sys.exit()
# Cache a silent clip per shot via the existing pipeline's content-addressed media cache.
def version():
 return model.digest([model.sha(P(__file__)),[model.sha(P('C:/Windows/Fonts')/f) for f in fonts.values()],
    media.run('ffmpeg','-version')[0].splitlines()[0],m['profile']])
def encode(path,k,s,frames=None):
 n=s['end']-s['start']
 args=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-f','rawvideo','-pix_fmt','rgb24','-r','30','-s:v','1920x1080','-i','pipe:0','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709:flags=accurate_rnd,format=yuv420p,setsar=1','-c:v','libx264','-threads','3','-crf','17','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-bf','0','-g','90','-video_track_timescale','30000','-movie_timescale','30000',str(path)]
 proc=sp.Popen(args,stdin=sp.PIPE)
 try:
  for frame in (frames or renderframes)(k,s):proc.stdin.write(memoryview(frame))
 finally:
  proc.stdin.close();code=proc.wait()
 assert code==0 and int(media.stream(media.probe(path),'video')['nb_frames'])==n
def clip(k):
 s=shots[k]
 if k in locked:
  import shutil
  out=C/('CH'+k+'_locked_R6_'+s['source_hash'][:16]+'.mp4')
  reuse=media.cached(out)
  media.produce(out,lambda dest:shutil.copyfile(inputs[k],dest))
  if model.sha(out)!=s['source_hash']:raise ValueError('R6 map cache mismatch')
  return out,reuse
 signature=model.digest([rev,s,maps.get(k)])
 out=C/(s['sid']+'_'+signature[:24]+'.mp4')
 reuse=media.cached(out)
 media.produce(out,lambda path:encode(path,k,s))
 if not reuse:print('Encoded',k,flush=True)
 return (out,reuse)
def test_cache():
 # Recalculate a single source change in memory. The other 62 signatures must stay valid.
 before={k:model.digest([rev,s,maps.get(k)]) for k,s in shots.items()}
 changed={k:model.digest([rev,dict(s,source_hash='changed') if k=='003' else s,maps.get(k)]) for k,s in shots.items()}
 assert [k for k in before if before[k]!=changed[k]]==['003']
def srt():
 return ''.join(f"{i}\n{stamp(a)} --> {stamp(b)}\n"+'\n'.join(balance(v))+'\n\n' for i,(a,b,v,k) in enumerate(cues,1))
def build():
 global rev
 use_locked_maps()
 rev=version();test_cache()
 with ThreadPoolExecutor(3) as pool:
  clips=list(pool.map(clip,shots))
 outkey=model.digest([[(p.name,model.sha(p)) for p,u in clips],original['sha256'],starts,names])
 reuse=sum(u for p,u in clips)
 print('Cache hits',reuse,flush=True)
 parts.clear();parts.update(dict(zip(shots,[str(p) for p,_ in clips])))
 # End timestamps are exclusive. Silent parts have no B frames and use 1/30000 s timebases.
 listing=C/(outkey[:18]+'.ffconcat')
 write(listing,'ffconcat version 1.0\n'+''.join(f"file '{p.name}'\nduration {(shots[k]['end']-shots[k]['start'])/30:.9f}\n" for k,(p,_) in zip(shots,clips)))
 chkeys=list(starts)
 tags=C/(outkey[:18]+'.ffmeta')
 meta=';FFMETADATA1\ntitle=The Chola Empire — From Early Kings to Its Fall (Preliminary Assembly)\n'
 for i,key in enumerate(chkeys):
  end=list(starts.values())[i+1] if i<6 else 8068
  meta+=f'[CHAPTER]\nTIMEBASE=1/30\nSTART={starts[key]}\nEND={end}\ntitle={names[key]}\n'
 write(tags,meta)
 out=P('outputs')/('CHOLA_PRELIMINARY_'+outkey[:8]+'.mp4')
 def mux(tmp):
  media.ff('-f','concat','-safe',1,'-i',listing,'-i',audio,'-f','ffmetadata','-i',tags,
   '-map','0:v:0','-map','1:a:0','-map_metadata',2,'-map_chapters',2,
   '-c','copy','-bsf:v','setts=pts=N*1000:dts=N*1000:duration=1000:time_base=1/30000',
   '-metadata:s:a:0','language=eng','-video_track_timescale',30000,'-movie_timescale',30000,'-movflags','+faststart',tmp)
 media.produce(out,mux)
 write(R/'Chola_English.srt',srt())
 model.write(R/'assembly.json',dict(output=out.as_posix(),map_lock='R6',revision=m['revision'],key=outkey,shots=shots,cache=parts,chapters=names,starts=starts,cache_hits=reuse))
 print(out,flush=True)
if __name__=='__main__':build()

