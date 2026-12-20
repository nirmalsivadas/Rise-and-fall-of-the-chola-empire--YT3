from pathlib import Path as P
import csv,json,hashlib,zipfile,os,subprocess
D=P('production/nano/R4');R=P('reviews/visuals_R4');B=P('reviews/visuals_R3')
def txt(p):return P(p).read_text(encoding='utf-8-sig')
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def put(p,s):p.write_text(s.strip()+'\n',encoding='utf8')
style='Premium hand-painted 2D historical documentary illustration. Landscape 16:9, 3840 × 2160. Borrow only the attached painting’s colour and brushwork. Fine broken umber contours, translucent watercolour on warm ivory paper, small opaque gouache highlights. Honey light from upper left, cool blue-grey shadows, ochre earth, muted river blue and olive greens. Distinct foreground, middle distance and soft far planes. Realistic proportions. Quiet lower quarter for captions, 10% crop margin. No cartoon exaggeration, text, symbols, watermark, game interface, photorealism or 3D.'
bank={}
mag=P('../../../The Rise of Magadha Why Did One Kingdom Win/assets/references/shots')
ind=P('../indus-valley')
assets=json.loads(txt(ind/'project.json'))['assets']
for key in ['5','10','13','15','STREET','VILLAGE','FIELD']:
 path=mag/('Shot'+key+'.png') if key.isdigit() else ind/assets[key]['file']
 assert path.exists()
 title='Magadha · Shot '+key if key.isdigit() else 'Indus · '+key.title()
 bank[key]=[title,os.path.relpath(path.resolve(),R.resolve()).replace('\\','/')]
rows=list(csv.DictReader((B/'QUEUE.csv').open(encoding='utf-8-sig')))
scenes={k:[ref,s] for k,ref,s in [line.split('|') for line in txt(D/'scenes.psv').splitlines()]}
ids='017 013 031 003 030 054 025 043'.split()
rows.sort(key=lambda r:ids.index(r['id'][2:]) if r['id'][2:] in ids else 10)
assert len(rows)==len(scenes)==47
info=[]
head='# The Cholas · R4\n\n[Open prompt browser](PROMPTS.html) · [Visual sources](NOTES.md) · [Watch the new map sequence](Maps_R4b.mp4)\n\nNames and timecodes stay outside the text sent to Nano Banana. Use one style reference per painting. For a specific site or object use a separate authorised geometry reference. The old portrait aspect ratio and historical settings belong to the previous films. The new scenes are widescreen.\n'
for i,r in enumerate(rows,1):
 k=r['id'][2:];key,body=scenes[k];label,path=bank[key]
 art=style
 if k in ['042','043','061']:art=art.replace('Honey light from upper left, cool blue-grey shadows, ochre earth, muted river blue and olive greens.','Warm light from upper left, cool shadows and a muted indigo ground.')
 if k in ['063','044','034','058']:art=art.replace('Honey light from upper left','Low side light')
 if k in ['017','054']:art=art.replace('Realistic proportions.','Natural proportions and distinct silhouettes. No repeated identical units, glowing outlines or overhead game view.')
 if r['batch']=='B01':art=art.replace('Realistic proportions.','Realistic Tamil faces with expressive eyes, individual features, naturally weighted hands and draped cloth. No plastic skin or identical faces.')
 prompt=body+'\n\n'+art
 assert len(prompt.split())<210 and len(prompt)<len(txt(P(r['r3_prompt'])))
 put(D/'prompts'/r['file'],prompt)
 extra=r['reference'] if k in ['004','009','023','025','026','027','030','042','043','060','061'] else ''
 extra=extra.replace('Compare CH043 with','Compare the new CH043 with')
 note={'017':'Compare the silhouettes of infantry, riders and elephant before inspecting equipment.','013':'Follow the density of the painted town. Keep the Kaveri plain flat.','003':'Use the warm painted architecture as a guide. Keep the entire court indoors.','031':'Borrow the sense of water and distance. The sail movement comes from maritime references.','063':'Check the angle and colour against CH001. Reverse the foreground weight.'}.get(k,extra)
 new=dict(r,sequence=i,prompt=prompt,links=r['sources'].split(),image=path,style=label,reference=note or 'Use the reference for paint handling only. Keep this scene in the Chola world.',old=r['r3_prompt'],r4_prompt=(D/'prompts'/r['file']).as_posix())
 if k=='017':new['check']='Read foot soldiers, horsemen and elephant at thumbnail size. No exact formation or named death.'
 if k=='003':new['check']='The ruler, throne and minister should read before the palace details.'
 info.append(new)
 head+=f"\n## {r['id']} · {r['title']}\n\n{r['time']} · {r['batch']} · [Style reference · {label}]({path.replace(' ','%20')})\n\n{note}\n\n> "+prompt.replace('\n','\n> ')+f"\n\n**Check**  {new['check']}\n"
put(R/'ALL_PROMPTS.md',head)
with (R/'QUEUE.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=[k for k in info[0] if k not in ['links','prompt']],extrasaction='ignore');w.writeheader();w.writerows(info)
refs={k:[t,u,d] for k,t,u,d in [line.split('|') for line in txt('production/nano/R3/sources.psv').splitlines()]}
t=txt('production/nano/R3/template.html').replace('R3','R4').replace('RESEARCH.md','NOTES.md').replace('MAPS_NEXT.md','Maps_R4b.mp4').replace('Maps next','Watch maps').replace('../assembly01/Review.html','Film_R4b.mp4')
t=t.replace('First four paintings','Army, city, fleet and court').replace('Open CH001 ↗','<span id="sty"></span> ↗').replace('Attach CH001 for brushwork and light','Attach one painting for brushwork and light').replace('alt="CH001 Kaveri river original"','alt="Earlier style painting"').replace('.setup img{width:100%;','.setup img{width:100%;max-height:186px;object-fit:contain;object-position:left;')
t=t.replace('current=r;',"""current=r;
const ref=document.querySelector('.setup img');ref.src=r.image;ref.parentElement.href=r.image;put('sty',r.style);""").replace('Previous brief','R3 prompt').replace('The painting room','Illustration prompts')
t=t.replace('DATA_ARRAY',json.dumps(info,ensure_ascii=False)).replace('REF_ARRAY',json.dumps(refs,ensure_ascii=False))
put(R/'PROMPTS.html',t)
subprocess.run(['node','--check'],input=t.split('<script>')[1].split('</script>')[0].encode(),check=True)
assert all((R/x['image']).exists() and P(x['r4_prompt']).exists() and x['id'] in x['file'] and x['status']=='Pending' for x in info)
assert len(set(x['prompt'] for x in info))==47
with zipfile.ZipFile(R/'R4_text_prompts.zip','w',zipfile.ZIP_DEFLATED) as z:
 for r in info:z.write(r['r4_prompt'],r['batch']+'/'+r['file'])
 z.write(R/'QUEUE.csv','QUEUE.csv')
 z.writestr('START.txt','Use an individual text file for each shot. Style reference names are in QUEUE.csv. The reference originals stay in their existing Magadha and Indus project folders. Start with CH017, CH013, CH031 and CH003.')
with zipfile.ZipFile('checkpoints/before-preliminary-r24.zip') as z:assert all(sha(p)==v for p,v in json.loads(z.read('sha256.json')).items())
print(len(info),'prompts. Mean word counts R3 and R4',*[round(sum(len(txt(x[f'r{v}_prompt']).split()) for x in info)/47) for v in (3,4)])
