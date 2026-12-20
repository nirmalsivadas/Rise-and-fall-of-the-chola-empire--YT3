from pathlib import Path as P
import json,csv,hashlib,re,html,zipfile
D=P('production/nano/R3')
R=P('reviews/visuals_R3')
def read(p):return P(p).read_text(encoding='utf-8-sig')
def rows(p):return list(csv.DictReader(P(p).open(encoding='utf-8-sig',newline='')))
def save(p,s):p.write_text(s.strip()+'\n',encoding='utf8')
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def dur(n):return f'{int(n)/30:.2f}'
plan={r['shot'][2:]:r for r in rows('development/SHOT_MANIFEST.csv')}
queue={r['shot'][2:]:r for r in rows('development/ASSET_QUEUE.csv')}
wanted={r['shot'][2:] for r in rows('reports/assembly01/Missing_illustrations.csv')}
refs={k:[t,u,d] for k,t,u,d in [l.split('|') for l in read(D/'sources.psv').splitlines()]}
scenes={}
for f in 'abce':
 for line in read(D/(f+'.psv')).splitlines():
  k,title,body,check,sources=line.split('|')
  assert k not in scenes
  scenes[k]=(title,body.replace('~','\n\n'),check,sources.split())
assert set(scenes)==wanted and len(scenes)==47
order='003 025 031 043 020 017 030 038 023 028 048 057 004 026 027 060 042 061 005 033 034 041 049 062 008 009 013 014 037 063 006 007 010 011 040 058 019 045 047 052 054 021 024 039 044 055 056'.split()
assert set(order)==wanted and len(order)==47
notes={
'003':'Start a fresh generation. Attach only CH001. Keep the rejected palace examples out of the references.',
'020':'Make this the face reference for CH023. Keep the CH003 paint treatment, with a new individual face.',
'023':'Attach the accepted CH020 for Rajaraja’s identity, throne and clothing.',
'057':'Use CH003 for the framing echo only. This is Rajendra III, a different man in a later century.',
'025':'Add a clear whole-tower reference of the Thanjavur sanctuary. Check later additions separately.',
'004':'Use the approved CH025 and a Thanjavur profile reference for the tower.',
'026':'Use CH025 for colour and a Thanjavur plinth detail for the carving scale.',
'027':'Add a clear photograph of one upper Tripurantaka niche. The south-wall diagram identifies the location only.',
'030':'Add a Gangaikondacholapuram temple view. New city reconstruction proposal. Keep the original archaeological option available.',
'060':'Add a current Thanjavur view from the side of the court. Compare CH025 for the tower.',
'009':'Add an identified Grand Anicut overflow view. The image should show existing fabric.',
'043':'Add the unmirrored frontal museum view, Met 39328. Establish the whole bronze before its details.',
'042':'Compare CH043 with the Met 39328 front view. Use both to frame the hand.',
'061':'Use Met 39328 for the ring. Refer to CH040 for the stone texture.',
'017':'Review the elephant silhouette and dust before CH019. Do not stage the death of a named individual.',
'031':'Establish vessel and cloth shapes for CH005, CH033 and CH034. Leave the ship class unresolved.',
'063':'Keep the opening painting available to compare the reflected light. Choose a new river bend.'}
data=[]
for k in order:
 x=plan[k];q=queue[k];sid=x['shot'];asset=q['asset'];b=q['batch'][:3]
 assert x['asset']==asset=='ART'+k and sid==q['shot']=='CH'+k
 assert q['accepted']=='No' and not P(q['destination']).exists()
 title,body,check,src=scenes[k]
 if b=='B01':src=src+['A']
 intro='Paint one original 16:9 landscape frame, ideally 3840 × 2160. Use the attached opening river painting CH001 as the reference for the hand of the painter only. Keep its visible, broken brushwork and natural sense of distance. Invent a new composition for this subject.'
 end='Cinematic Painterly 2D Historical Documentary. Realistic drawing under visible layers of matte paint. Build volume with warm and cool planes and lost edges. Reserve the smallest, sharpest strokes for the focus. Let distant forms merge into air.'
 if b=='B01':
  end+=' Paint individual South Indian adults with natural eyes, asymmetry, convincing bone structure and restrained expressions. Vary ages, hairstyles, skin tones and the way each person carries weight. Give the nearest faces more detail than the jewellery. Keep the entire royal audience indoors. No courtyard, exterior vista, bench, stone ledge, European crown, Mughal arches, fantasy armour, duplicated extras or theatrical posing.'
 elif k in '007 013 021 031 038 039 041 045 049 055 056 060'.split():
  end+=' Give the people varied Tamil faces and natural limb proportions. Convey effort through balance and posture. Keep skin matte and the folds of cloth responsive to gravity. No repeated faces or posed line-up.'
 elif b=='B08':end+=' Preserve the contours of a sculpted object. Do not turn the metalwork into a person.'
 end+=' Protect the outer 8% and keep the lower quarter quiet for captions.'
 if x['overlay']!='—':end+=' Leave a low-detail patch high on the left for later type.'
 end+=' No cartoon outlines, anime, caricature, plastic skin, photography, 3D, CGI, game art, modern interface, lettering, digits, logo, signature, watermark or corner sparkle.'
 prompt=body+'\n\n'+intro+'\n\n'+end
 file=P(q['brief_file']).name
 save(D/'prompts'/file,prompt)
 data.append(dict(id=sid,asset=asset,title=title,batch=b,chapter=q['chapter'],time=x['in_tc'],frames=x['frames'],seconds=dur(x['frames']),cue=x['cue'],file=file,destination=q['destination'],status='Pending',claims=q['claims'],reference=notes.get(k,'Follow this shot’s own lighting and composition. '+('Compare the cloth and vessel silhouettes in CH031.' if k in ['005','033','034'] else '')),check=check,links=src,old=q['brief_file'],prompt=prompt))
assert len({r['prompt'] for r in data})==47
for r in data:
 assert all(v in r['prompt'] for v in ('2D','CH001','16:9','No cartoon','CGI','watermark','3D'))
 assert all(k in refs for k in r['links']) and P(r['old']).is_file()
 assert read(D/'prompts'/r['file']).strip()==r['prompt']
names=['Court and rulers','Delta and river','Maritime world','Evidence and memory','Conflict and distance','People and labour','Temples and capital','Bronze']
with (R/'QUEUE.csv').open('w',encoding='utf-8-sig',newline='') as o:
 w=csv.DictWriter(o,fieldnames=['sequence']+[k for k in data[0] if k not in ['prompt','links']]+['sources','r3_prompt'])
 w.writeheader()
 for i,r in enumerate(data,1):w.writerow(dict(sequence=i,**{k:v for k,v in r.items() if k not in ('links','prompt')},sources=' '.join(r['links']),r3_prompt=(D/'prompts'/r['file']).as_posix()))
md='# The Chola Empire · Illustration prompts R3\n\n[Open the prompt browser](PROMPTS.html) · [Queue](QUEUE.csv) · [Visual research](RESEARCH.md) · [Map pass](MAPS_NEXT.md)\n\nStart with CH003. Attach [CH001](../../production/nano/originals/CH001_ART001_v01.png) for paint handling only. Do not attach the old rejected court tests. Each quoted block is a complete prompt. The shot ID and filenames are production metadata and stay out of the generated image. Keep the downloaded original intact. A visible mark added by the service may persist regardless of wording.\n'
for i,r in enumerate(data,1):
 md+=f"\n## {i:02} · {r['id']} · {r['title']}\n\n{r['batch']} · {r['time']} · {r['seconds']} s · [Copy text](../../{D.as_posix()}/prompts/{r['file']})\n\n{r['reference']}\n\n> "+r['prompt'].replace('\n','\n> ')+'\n\n**Check**  '+r['check']+'\n\n'+f"Expected file \x60{r['destination']}\x60\n"
save(R/'ALL_PROMPTS.md',md)
doc=read(D/'research.md')+'\n\n## Reference notes\n'
for k,(t,u,d) in refs.items():doc+=f'\n### {k} · [{t}]({u})\n\n{d}\n'
save(R/'RESEARCH.md',doc)
page=read(D/'template.html').replace('DATA_ARRAY',json.dumps(data,ensure_ascii=False).replace('</','<\\/')).replace('REF_ARRAY',json.dumps(refs,ensure_ascii=False))
save(R/'PROMPTS.html',page)
assert json.loads(page.split('const shots=')[1].split(';\nconst refs=')[0])==data
assert all((R/path).is_file() for path in re.findall('(?:href|src)="([^"]+)"',page.split('<script>')[0]))
for p in R.glob('*.md'):
 for link in re.findall(r'\]\(([^)]+)\)',read(p)):
  if not link.startswith('https://'):assert (R/link).is_file(),link
with zipfile.ZipFile('checkpoints/before-preliminary-r24.zip') as z:
 baseline=json.loads(z.read('sha256.json'))
 assert all(sha(p)==h for p,h in baseline.items())
assert sha('outputs/CHOLA_PRELIMINARY_6348fb9c.mp4')==json.loads(read('reports/assembly01/pipeline_qa.json'))['sha256']
print('Verified',len(data),'individual R3 prompts, queue, links, 154 original hashes and movie checksum.')

