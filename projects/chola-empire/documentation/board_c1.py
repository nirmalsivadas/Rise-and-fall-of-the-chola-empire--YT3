from pathlib import Path as P
import json,csv,re
def read(f):return P(f).read_text(encoding='utf8')
def write(f,t):P(f).write_text(t,encoding='utf8')
def table(f,rs):
 with open(f,'w',encoding='utf-8-sig',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def tc(f):return '%02d:%02d:%02d'%(f//1800,f//30%60,f%30)
m=json.loads(read('checkpoints/000004.json'))
ns=list(csv.DictReader(read('development/timing.csv').splitlines()))
chapters=[(1,'The early Cholas','Introduce the name, the river and the limits of the early evidence.'),(6,'Thanjavur and the setback at Takkolam','Follow the delta base north and south before the defeat of 949.'),(12,'Rajaraja and the great temple','Connect political reach with administration and the scale of the sanctuary.'),(17,'Rajendra across land and sea','Separate the Ganges expedition, the capital and the maritime world.'),(23,'Fields, temples and bronze','Follow water into the fields, then landholding, guilds and sculpture.'),(28,'Rival powers and recovery','Distinguish the Vengi wars, Kulottunga’s consolidation and Vijayabahu’s recovery.'),(33,'The Pandyas and the Chola legacy','Trace the loss of sovereignty and return to the living landscape.')]
rows=[];q=[];ch=[];left=''
for line in read('development/board-source.psv').splitlines():
 ref,claims,k,name,desc,fx,label,guard=line.split('|')
 n,*split=ref.split('/'); n=int(n); seg=ns[n-1]
 if not split:
  start=int(seg['frame_in']); cue=re.sub(r'\[.*?\] |# ','',seg['verbatim'])
 else:
  start=round(float(split[0])*30); prev=rows[-1]; pos=prev['cue'].index(' '+split[1])
  cue=prev['cue'][pos+1:];prev['cue']=prev['cue'][:pos]
 i=len(rows)+1; sid=f'CH{i:03}'; mid=k=='M'; aid=('MAP' if mid else 'ART')+sid[2:]
 if n in [x[0] for x in chapters] and not split:
  _,title,purpose=chapters[len(ch)]
  ch.append(dict(id=f'K{len(ch)+1:02}',title=title,purpose=purpose,start=start,first=sid))
 fade=sid==ch[-1]['first'] and n in (1,6,12,28,33)
 cid=' '.join('C'+x.zfill(2) for x in claims.split(','))
 typ='QGIS historical map' if mid else 'Original Nano Banana illustration'
 cam='Centred push 100% to 105%' if k=='P' else 'Locked 100% throughout'
 trans='Fade in over 10 frames' if fade else 'Cut'
 rows.append(dict(shot=sid,chapter=ch[-1]['id'],segment=seg['id'],start=start,cue=cue,title=name,asset=aid,type=typ,composition=desc,camera=cam,entry=trans,suggestion=fx,overlay=label,claims=cid,check=guard))
 req='Registered relief, hydrography, period evidence, separate symbols and label key' if mid else 'One text-free wide painting, distinct near, subject and distance planes, 5% safe crop'
 q.append(dict(asset=aid,shot=sid,provider=typ,batch='Atlas' if mid else 'Painting',status='Planned only',subject=name,brief=desc,requirements=req,overlay=label,claims=cid,reference=' / '.join(sorted({c['source']+' '+c['locator'] for v in cid.split() for c in m['claims'][v]['citations']})),restriction=guard))
board="""# The Chola Empire · Storyboard C1

[Chapters](CHAPTERS.md) · [Style](VISUAL_STYLE_GUIDE.md) · [Queue](ASSET_QUEUE.csv) · [Evidence](HISTORICAL_CHECKS.md)

Read each interval as minutes, seconds and frames at 30 fps. The out point belongs to the next shot. All fades occur inside the incoming shot. The quoted line is the spoken cue. The locked script retains directions. Titles and labels are separate overlays. Camera and entry are manifest values. Action notes describe possible later animation only.
"""
index='# Chapters · The Chola Empire\n\nThe section names are editorial navigation. Transitions use the preceding picture and the incoming spoken cue without added title cards. Times use MM:SS:FF.\n'
for j,c in enumerate(ch):
 end=ch[j+1]['start'] if j+1<len(ch) else 8068
 group=[r for r in rows if r['chapter']==c['id']]
 c.update(end=end,last=group[-1]['shot'])
 index+=f"\n## {c['id']} · {c['title']}\n\n{tc(c['start'])} – {tc(end)} · {(end-c['start'])/30:.2f} s · {c['first']}–{c['last']} · {group[0]['segment']}–{group[-1]['segment']}\n\n{c['purpose']} Open on “{group[0]['title']}”. {group[0]['entry']}.\n"
for i,r in enumerate(rows):
 s=r['start']; e=rows[i+1]['start'] if i+1<len(rows) else 8068
 r.update(end_exclusive=e,frames=e-s,in_tc=tc(s),out_tc=tc(e),duration_tc=tc(e-s),seconds=round((e-s)/30,6))
 sid=r['shot']; c=ch[int(r['chapter'][1:])-1]
 if sid==c['first']:board+=f"\n## {c['id']} · {c['title']}\n\n{c['purpose']}\n"
 board+=f"""
### {sid} · {r['title']}

**{tc(s)} – {tc(e)}** · [{s}, {e}) · {e-s} frames · {r['segment']} · {r['asset']} · {r['type']}

> {r['cue']}

{r['composition']}

**Direction** · {r['entry']}. {r['camera']}. {r['suggestion']}

**Screen text** · {r['overlay']}  
**Evidence** · {r['claims']} · {r['check']}
"""
 m['order'].append(sid)
 m['shots'][sid]=dict(frames=e-s,asset=r['asset'],layers=[],caption=r['cue'],board=' | '.join(r[x] for x in ('segment','title','composition','suggestion','overlay','claims','check')),motion='push' if r['camera'].startswith('Centred') else 'still',transition='fade' if r['entry'].startswith('Fade') else 'cut',trim=0,engine='local')
m['durationFrames']=8068
m['editorial']['hook']=ns[1]['verbatim'].replace('[short pause] ','')
m['editorial']['structure']=' / '.join(c['title'] for c in ch)
m['audio']['lead']=dict(role='voice',asset='narration',anchor='CH001',offset=0,trim=0,gain=1)
write('development/CHAPTERS.md',index)
write('development/STORYBOARD.md',board)
table('development/SHOT_MANIFEST.csv',rows);table('development/ASSET_QUEUE.csv',q)
write('development/gate-c-input.json',json.dumps(m,indent=2,ensure_ascii=False))
hist='# Gate A evidence cross-check\n\n[Register](../research/CLAIMS.md) · [Source key](../research/BIBLIOGRAPHY.md) · [Geography](../research/GEOGRAPHY.md)\n\nEditorial review of planned content. References constrain the historical assertion. Individual costumes, object profiles, architecture and geographic data require later visual evidence before use. No human decisions recorded.\n'
for key,v in m['claims'].items():
 targets=[r for r in rows if key in r['claims'].split()]
 assert targets,key
 hist+=f"\n## {key} · {v['text'].split(' — ')[0]}\n\n{v['uncertainty']}\n\n"+''.join(f"- {r['shot']} · {r['check']}\n" for r in targets)
write('development/HISTORICAL_CHECKS.md',hist)
print(len(rows),sum(r['asset'].startswith('MAP') for r in rows))
for r in rows:print(r['shot'],r['frames'],r['title'],r['cue'][:16])
