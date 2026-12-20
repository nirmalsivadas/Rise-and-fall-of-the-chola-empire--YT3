from pathlib import Path as P
import json,csv,hashlib,sys,shutil
from PIL import Image
sys.path.insert(0,str(P('../..').resolve()))
import model
p=P('.')
f=P('development/ASSET_QUEUE.csv')
q=list(csv.DictReader(f.open(encoding='utf-8-sig')))
def save(name):
 with f.open('w',newline='',encoding='utf-8-sig') as h:
  w=csv.DictWriter(h,fieldnames=list(q[0])); w.writeheader();w.writerows(q)
 shutil.copyfile(f,'reviews/D2/'+name+'_queue.csv')
 shutil.copyfile('project.json','reviews/D2/'+name+'_manifest.json')
groups=['Court and administration|003 020 023 028 048 057','Fields and water|008 013 014 038 037 063','Maritime life|005 031 033 034 041 049 062','Memory and evidence|006 007 010 011 040 058','Conflict and distance|017 019 045 047 052 054','Architecture and community|021 024 039 044 055 056','Sites with reference checks|004 009 025 026 027 030 060','Bronzes with reference checks|042 043 061']
maps=['002 012 015 016 018','022 029 032 035 036','046 050 051 053 059']
if sys.argv[1]=='art':
 m=model.load(p)
 assert m['revision']==8 and m['assets']['ART001']['state']=='approved'
 a=q[0]; assert a['asset']=='ART001'
 assert model.sha(P(a['destination']))==m['assets']['ART001']['sha256']
 a.update(status='Approved',received='Yes',accepted='Yes',version='v01',sha256=m['assets']['ART001']['sha256'],rights='Unverified',notes='Explicit user benchmark approval. 1344 × 756. Lower-right sparkle present. Preserve unchanged.')
 for row in q[1:]:
  row['status']='Pending'
  if row['asset'].startswith('MAP'):row['batch']='M'+str(1+next(i for i,v in enumerate(maps) if row['shot'][2:] in v))
 intro="""Use the unchanged CH001_ART001_v01.png as the primary painting reference for every shot. REF01 in the original text denotes the scene treatment. The earlier Screenshot (458) is a secondary guide for architectural surfaces. Use CH001 for paint handling, atmospheric depth and restrained colour. Follow the individual brief for time, palette, composition and subject. Do not transfer the river, sunrise, palm line or corner sparkle. Keep lettering out of the painting. Attach a verified subject image where required. Work on one shot at a time and keep each original download at its native resolution and extension."""
 home='# Manual generation · 47 pending paintings\n\n'+intro+'\n\n[Approved benchmark](../originals/CH001_ART001_v01.png) · [Live tracker](../../../development/ASSET_QUEUE.csv)\n\n'
 seen=set()
 for i,group in enumerate(groups,1):
  title,ids=group.split('|'); path='B%02d.md'%i
  home+=f'- [B{i:02} · {title}]({path}) · {ids}\n'
  book=f'# B{i:02} · {title}\n\n'+intro+'\n'
  for k in ids.split():
   row=q[int(k)-1];assert row['asset']=='ART'+k and k not in seen
   seen.add(k)
   row.update(batch=f'B{i:02} '+title,guide='CH001 approved painterly benchmark + REF01',notes='Manual generation pending. '+('Verify subject reference before generation.' if i>=7 else 'Use shot-specific lighting.'))
   body=P(row['brief_file']).read_text(encoding='utf8')
   book+=f"\n## {row['shot']} · {row['subject']}\n\n{row['requirements']} · {row['reference']}\n\nSave as {row['destination']}\n\n~~~text\n"+'Use attached CH001 as the painterly reference for REF01. Match its brush texture and depth only. Follow this shot’s own lighting and setting. Omit the reference’s corner sparkle.\n'+body+'~~~\n'
  P('production/nano/batches/'+path).write_text(book,encoding='utf8')
 assert len(seen)==47
 P('production/nano/batches/START.md').write_text(home+'\nUpdate ASSET_QUEUE.csv only against actual files. Pending → Generated after receipt and file inspection → Reviewed after visual QA → Approved only with explicit user acceptance. Never overwrite an approved original.\n',encoding='utf8')
 save('B00')
else:
 n=int(sys.argv[1]);group=maps[n-1].split()
 for k in group:
  row=q[int(k)-1];dest=P(row['destination']);key='MAP'+k
  assert row['asset']==key and dest.exists()
  with Image.open(dest) as im:
   assert im.size==(3840,2160) and im.mode=='RGB';im.verify()
  m=model.load(p)
  if key not in m['assets']:model.register(p,key,dest,'Chola Atlas D1 · '+row['shot']+' · '+row['claims'],'QGIS MCP + Python','Natural Earth public domain. Original atlas design. See production/geo/SOURCES.md. Owner review pending.','unknown')
  assert model.load(p)['assets'][key]['sha256']==model.sha(dest)
  row.update(status='Reviewed',received='Yes',accepted='No',version='v01',sha256=model.sha(dest),rights='Owner review pending',notes='3840 × 2160. Technical and visual QA by Codex. User approval pending.')
 save('M'+str(n))
