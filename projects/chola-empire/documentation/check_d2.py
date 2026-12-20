import json,sys,zipfile,csv,hashlib
from pathlib import Path as P
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(P('../..').resolve()))
import model
m=model.load(P('.')); old=model.read(P('checkpoints/000006.json'))
for key in old.keys()-{'history','assets','revision'}:assert old[key]==m[key],key
assert m['assets']['narration']==old['assets']['narration']
assert m['durationFrames']==8068 and len(m['shots'])==63
for a in m['assets'].values(): assert model.sha(P(a['file']))==a['sha256']
q=list(csv.DictReader(open('development/ASSET_QUEUE.csv',encoding='utf-8-sig')))
r=P('reviews/D2');g=P('production/geo')
assert len(q)==63 and len(m['assets'])==17
for name,rev in zip(['B00','M1','M2','M3'],[8,13,18,23]):
 assert model.read(r/(name+'_manifest.json'))==model.read(P(f'checkpoints/{rev:06}.json'))
z=zipfile.ZipFile('reviews/Gate-D-Preparation.zip')
for f in ['timing.csv','NARRATION.txt','STORYBOARD.md','SHOT_MANIFEST.csv','CHAPTERS.md']:
 assert P('development/'+f).read_bytes()==z.read('development/'+f)
assert len(list(csv.DictReader(open('development/timing.csv',encoding='utf8'))))==37
sheet=Image.new('RGB',(2016,2110),'#242321');d=ImageDraw.Draw(sheet)
font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',25)
i=0
dates='3rd century BCE|9th century CE|Late 9th century|Early 10th century|949 CE|From 985 CE|Early 11th century|1025 CE|11th century|11th century|Later 11th century|From 1070 CE|c. 1070 CE|13th century|c. 1279 CE'.split('|')
batches=''.join(f.read_text(encoding='utf8') for f in P('production/nano/batches').glob('B*.md'))
for b in q:
 key=b['asset'];k=key[-3:];shot=b['shot']
 assert m['shots'][shot]['asset']==key and P(b['brief_file']).read_bytes()==z.read(b['brief_file'])
 if b['status']=='Pending':
  assert key not in m['assets'] and batches.count(shot+' · '+key)==1
  continue
 assert model.sha(P(b['destination']))==b['sha256']==m['assets'][key]['sha256']
 if key=='ART001':
  assert b['status']=='Approved' and m['assets'][key]['state']=='approved'
  continue
 assert b['status']=='Reviewed' and m['assets'][key]['state']=='draft'
 im=Image.open(b['destination']);im.load();assert im.size==(3840,2160)
 checks=model.read(g/'work'/(k+'.json'));assert checks['issues']==[]
 assert dates[i] in [x[0] for x in checks['labels']]
 x=16+672*(i%3);y=14+420*(i//3)
 sheet.paste(im.resize((640,360),Image.Resampling.LANCZOS),(x,y))
 d.text((x,y+369),shot+'    '+b['subject'],font=font,fill='#f6d7a5')
 i+=1
assert i==15
sheet.save(r/'MAPS.jpg',quality=94)
files=[p for p in r.glob('*') if p.is_file()]+[P(x) for x in ['reports/VISUAL_QA_D2.md','development/ASSET_QUEUE.csv','development/VISUAL_STYLE_GUIDE.md','production/geo/SOURCES.md','production/geo/QGIS_SPECIFICATIONS.md','research/BIBLIOGRAPHY.md','research/CLAIMS.md','development/timing.csv','production/nano/originals/CH001_ART001_v01.png']]
for folder,pat in [('production/nano/batches','*.md'),('production/nano/prompts','*.txt'),('production/geo/plates','*.png'),('production/references','*.png')]:files+=list(P(folder).glob(pat))
out=P('reviews/Gate-D-Assets-D2.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as archive:
 archive.writestr('START.md','# D2 · Internal review\n\n[Open after extraction](reviews/D2/REVIEW.md). The editable QGIS project, source data, audio and live production ledger remain in the workspace.\n')
 for p in files:archive.write(p)
 archive.writestr('SHA256.txt',''.join(model.sha(p)+'  '+p.as_posix()+'\n' for p in files))
with zipfile.ZipFile(out) as archive:assert archive.testzip() is None
print('PASS',len(files),out.stat().st_size)
