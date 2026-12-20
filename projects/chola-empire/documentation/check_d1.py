import csv,io,sys,zipfile,json,re,hashlib
from pathlib import Path as P
sys.path.insert(0,str(P('../..').resolve()))
import model,media,workflow
def read(f):return P(f).read_text(encoding='utf-8-sig')
def csvrows(s):return list(csv.DictReader(io.StringIO(s)))
def dev(n):return csvrows(read('development/'+n+'.csv'))
m=model.load(P('.'))
z=zipfile.ZipFile('reviews/Gate-C.zip')
old=json.loads(z.read('project.json')); assert m['revision']==6
style='Cinematic Painterly 2D Historical Documentary'
assert m['style']==style and m['decisions']==old['decisions']=={}
for k in old.keys()-{'style','shots','revision','history'}:assert old[k]==m[k],k
for k in 'ABC':workflow.STAGES[k](P('.'),m)
for f in ['CHAPTERS.md','NARRATION.txt','SPOKEN.txt','timing.csv','segments.txt','HISTORICAL_CHECKS.md']:
 assert P('development/'+f).read_bytes()==z.read('development/'+f)
a=m['assets']['narration'];assert model.sha(P(a['file']))==a['sha256']
assert model.sha(P('production/references/REF01_scene.png'))=='b26cba73878b97c159421e9c6c091db657ece17ce89a9524726a08eb07174ae9'
assert model.sha(P('production/references/REF02_atlas.png'))=='640df2012d25f1febde30596148162f96fcf1e26cc5b1027dac431bab7ac5946'
q=dev('ASSET_QUEUE');r=dev('SHOT_MANIFEST');ns=dev('timing')
oldr=csvrows(z.read('development/SHOT_MANIFEST.csv').decode('utf-8-sig'))
assert len(r)==len(q)==len(oldr)==len(m['order'])==len(set(x['destination'] for x in q))==len(set(x['brief_file'] for x in q))==63
assert len(set(x['chapter'] for x in r))==7
assert len(list(P('production/nano/prompts').glob('*.txt')))==48 and len(list(P('production/geo/specs').glob('*.md')))==15
story=read('development/STORYBOARD.md')
book=read('production/nano/NANO_BANANA_PROMPTS.md')
atlas=read('production/geo/QGIS_SPECIFICATIONS.md')
bm=json.loads(read('production/geo/bookmarks.json'))['bookmarks'];assert len(bm)==15
gz=zipfile.ZipFile('production/geo/Chola_Atlas_D1.qgz');assert gz.testzip() is None
xml=gz.read('Chola_Atlas_D1.qgs').decode()
assert all(t in xml for t in ('01 Dates and keys','02 Labels and points','03 Trade connections','04 Campaigns','05 Approximate control','06 Water and relief','07 Parchment'))
count=0
for (s,x,t),row,b,prior in zip(media.spans(m),r,q,oldr):
 assert s==row['shot']==b['shot'] and row['asset']==b['asset']==x['asset'] and b['style']==style
 assert all(row[k]==prior[k] for k in prior if k!='composition')
 assert all(x[k]==old['shots'][s][k] for k in x if k!='board')
 assert t==int(row['start']) and t+x['frames']==int(row['end_exclusive']) and t==count
 count+=x['frames']
 assert row['composition']==b['brief'] and b['brief'] in x['board'] and b['brief'] in story
 assert row['check']==b['restriction'] and b['claims']==row['claims']
 assert b['brief_file'] in story and P(b['destination']).parent.is_dir()
 key=s+'_'+x['asset'];path=P(b['brief_file']);f=read(path)
 assert path.stem==key and key in b['destination'] and style in f and b['subject']==row['title']
 if x['asset'].startswith('ART'):
  assert f.startswith(s+' · '+x['asset']+' · '+row['title']) and f.strip() in book
  assert all(v in f for v in ('REF01','Foreground','Midground','Background','Historical limits','Do not include 3D, CGI, photorealism','text','watermarks'))
  assert 'REF02' not in f
 else:
  assert f.startswith('# '+key+' · '+row['title']) and f[2:] in atlas
  assert all(v in f for v in ('REF02','Confidence','Visible qualifier','Period and date','Geographic frame','Location and label','Historical limit',row['check'],b['reference']))
  name=s+' '+x['asset'];j=next(v for v in bm if v['name']==name)
  assert name in xml and name in f and j['crs']=='EPSG:4326'
  assert list(map(float,re.search(r'degrees · ([0-9,.-]+)',f)[1].split(',')))==[j['extent'][v] for v in ('xmin','ymin','xmax','ymax')]
for txt in [story,book,atlas,read('development/VISUAL_STYLE_GUIDE.md'),read('development/ASSET_PLAN.md'),read('development/ASSET_QUEUE.csv'),read('development/SHOT_MANIFEST.csv')]:
 for line in txt.splitlines():
  if re.search(r'\b(3d|cgi|photoreal\w*|game.engine|low.poly|blender)\b',line,re.I):assert line.startswith(('Do not include 3D','Only flat 2D')),line
assert count==8068==m['durationFrames'] and len(ns)==37
for seg in ns:
 g=[v for v in r if v['segment']==seg['id']]
 assert g[0]['start']==seg['frame_in'] and g[-1]['end_exclusive']==seg['frame_out_exclusive']
 assert ' '.join(v['cue'] for v in g)==re.sub(r'\[.*?\] |# ','',seg['verbatim'])
assert len(set(' '.join(b['claims'] for b in q).split()))==24
print('PASS · 7 chapters, 63 matching assets, 48 prompts, 15 QGIS specs and bookmarks, 37 segments, 8068 frames, locks intact')
