from pathlib import Path as P
import sys,zipfile,os,csv,shutil
sys.path.insert(0,str(P('../..').resolve()))
import model as m, workflow as wf
from PIL import Image
root=P('.')
qa=P('reports/gate_e');rev=P('reviews/gate_e')
base=m.read(P('checkpoints/000024.json'))
proj=m.load(root)
def table(path):
 with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(path,items):
 tmp=path.with_suffix('.new')
 with tmp.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
 os.replace(tmp,path)
qfile=P('development/ASSET_QUEUE.csv')
old=P('checkpoints/pre_gate_d_visual_approval.zip')
if not old.exists():
 assert proj['revision']==24
 with zipfile.ZipFile(old,'x',zipfile.ZIP_DEFLATED) as f:
  for a in ['project.json',str(qfile),'production/assembly01/cut.py','reviews/illustrations_03/Intake.csv','reviews/APPROVAL_LEDGER_D1.md','production/PRODUCTION_LOG.md','production/geo/R6/locked/MAP_LOCK.json']:f.write(a)
with zipfile.ZipFile(old) as f:assert not f.testzip()
art={x['shot']:x for x in table(P('reviews/illustrations_03/Intake.csv'))}
maps=m.read(P('production/geo/R6/locked/MAP_LOCK.json'))['shots']
queue=table(qfile)
assert len(art)==48 and len(maps)==15 and len(queue)==63
assert [q['shot'] for q in queue]==proj['order']==base['order']
for q in queue:
 sid=q['shot'];k=sid[2:];key=q['asset']
 assert key==base['shots'][sid]['asset']
 if sid in art:
  a=art[sid];p=P(a['copy'])
  assert p.exists() and m.sha(p)==a['sha256']
  with Image.open(p) as im:
   im.load()
   assert im.size==((864,1152) if k=='013' else (1344,756)) and im.getexif().get(274,1)==1 and getattr(im,'n_frames',1)==1
   if 'A' in im.getbands():assert im.getchannel('A').getextrema()==(255,255)
 else:
  r=maps[k];assert m.sha(P(r['file']))==r['sha256'] and r['asset']==key
  assert m.sha(P(q['destination']))==q['sha256']==base['assets'][key]['sha256']
  with Image.open(q['destination']) as im: assert im.size==(3840,2160);im.verify()
print('Preflight passed',flush=True)
qualification='Artistic depiction of military conflict. The burning fortress and banners are accepted. No specific historical emblem is established. Do not present this architecture as an exact reconstruction without evidence for the intended campaign and location.'
log=[]
for q in sorted(queue,key=lambda q:q['shot']!='CH054'):
 sid=q['shot'];k=sid[2:];key=q['asset'];a=proj['assets'].get(key)
 if sid in art:
  item=art[sid];src=P(item['copy'])
  dest=P(q['destination']) if k=='001' else P('production/nano/originals')/(sid+'_'+key+'_v01'+src.suffix)
  if not dest.exists():shutil.copyfile(src,dest)
  assert m.sha(dest)==item['sha256']
  if not a:
   m.register(root,key,dest,f"User delivery {item['source']} via {src.as_posix()} preserved at {dest.as_posix()}",'Google Nano Banana via user','Owner clearance pending','unknown')
  else:assert a['sha256']==item['sha256']
  if k!='001':
   q.update(destination=dest.as_posix(),sha256=item['sha256'],brief_file=item['prompt'],version='v01',rights='Unverified',notes='User approved original as supplied. '+(qualification if k=='054' else 'Full visual approval covers this file.'))
  variant=dest.as_posix();digest=item['sha256']
 else:
  r=maps[k];variant=r['file'];digest=r['sha256']
  q['notes']='Source plate preserved. Approved animation '+variant+' locked to R6. See the visual ledger.'
  q['rights']='Unverified'
 if not a or a['state']=='draft':m.accept(root,key)
 q.update(status='Approved',received='Yes',accepted='Yes')
 log.append(dict(shot=sid,asset=key,decision='Approved visually',source=q['destination'],source_sha256=q['sha256'],assembly_input=variant,input_sha256=digest,scope='Visual approval only',qualification=qualification if k=='054' else q['restriction']))
 if len(log)%10==0:print(len(log),'checked',flush=True)
save(qfile,queue)
save(rev/'Visual_ledger.csv',sorted(log,key=lambda x:x['shot']))
new=m.load(root)
for k in ('order','shots','audio','editorial','profile','durationFrames','decisions','id'):assert base[k]==new[k]
for key,oldrecord in base['assets'].items():
 for k in oldrecord:
  if k!='state':assert new['assets'][key][k]==oldrecord[k]
for q in queue:
 a=new['assets'][q['asset']]
 assert a['state']=='approved' and m.sha(P(a['file']))==q['sha256']==a['sha256']
assert new['assets']['narration']==base['assets']['narration']
m.validate(new)
states={k:wf.current(root,new,k) for k in 'ABCDE'}
for op in (wf.research,wf.editorial,wf.visual,wf.production):op(root,new)
m.write(qa/'Registration.json',dict(revision=new['revision'],illustrations=48,plates=15,locked_clips=15,approved_visuals=63,awaiting_review=0,gate_D_visual='closed',workflow=states,CH054=qualification,inputs_verified=True,registry_sha256=m.sha(P('project.json'))))
print(new['revision'],states)
