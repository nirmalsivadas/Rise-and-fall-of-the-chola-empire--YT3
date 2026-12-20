from pathlib import Path as P
import csv,json,io,zipfile
def get(f):return P(f).read_text(encoding='utf8')
def put(f,t):P(f).write_text(t,encoding='utf8')
def psv(f):return {k:v for k,*v in (l.split('|') for l in get(f).splitlines())}
def table(f,rows):
 with open(f,'w',encoding='utf-8-sig',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0])); w.writeheader();w.writerows(rows)
z=zipfile.ZipFile('reviews/Gate-C.zip')
def old(f):return z.read(f).decode('utf-8-sig').replace('\r\n','\n')
def fromcsv(name):return list(csv.DictReader(io.StringIO(old('development/'+name+'.csv'))))
m=json.loads(old('project.json'))
style='Cinematic Painterly 2D Historical Documentary'
m['style']=style
r=fromcsv('SHOT_MANIFEST');q=fromcsv('ASSET_QUEUE')
sc=psv('production/nano/scenes.psv');geo=psv('production/geo/maps.psv')
board=old('development/STORYBOARD.md').replace('Storyboard C1','Storyboard D1 · '+style).replace('## K01','Each shot links to its production brief. REF01 governs all paintings and REF02 governs all maps. Spoken text and screen typography stay outside the generated painting.\n\n## K01')
guide='''Use REF02 (Screenshot 457) for 2D atlas styling only. Ochre parchment #D9B777 on ivory #EEE0C4, blue-grey teal sea #506E7D with a fine coastal echo. Soft northwest shaded relief clipped to land. Muted sage and plum for distinct regions. Use cream-ringed brick diamonds for places, squares for occupation, detached rust chevrons for campaigns and dotted teal links with a pale casing for commerce. Fit the serif dates in a dark top-right cartouche with a thin gold rule and a small timeline underneath. Use a dot for an attested event year or a band for a span. Show the qualifier lower left above caption space. Keep all type editable. Do not copy the reference date, political geometry, browser interface or branding.'''
combined='# 48 manual Nano Banana prompts · D1\n\nAttach REF01_scene.png for style. Copy only the code block for the intended shot. Use a separate subject reference where indicated in the queue. No automatic submissions.\n'
atlas='# 15 QGIS production specifications · D1\n\nUse the matching bookmarks in Chola_Atlas_D1.qgz. Extents describe the viewport only. Source identifiers follow the research bibliography.\n'
special={'004':'A and U · sanctuary silhouette','009':'I · surviving crest view','025':'A and U · Thanjavur sanctuary elevation','026':'A and U · Thanjavur base moulding','027':'A and U · documented Thanjavur relief detail','030':'T and U · foundation plan and local temple','042':'M · 39328 hand and ring','043':'M · 39328 entire object','060':'U · surviving Thanjavur court','061':'M · 39328 flame and separate granite study'}
for a,b in zip(r,q):
 sid=a['shot']; k=sid[-3:]; asset=a['asset']; key=sid+'_'+asset
 cap=a['title']; orig=a['composition']; guard=a['check']; text=a['overlay']
 ref=b['reference']
 if k=='004':ref+=' / A Thanjavur / U description'
 if k=='036':ref+=' / K 139–142'
 if k=='050':ref+=' / K 133'
 if k in sc:
  setting,fg,mg,bg,light=sc[k]
  dest='production/nano/originals/'+key+'_v01.png'
  file='production/nano/prompts/'+key+'.txt'
  batch='01 First painting' if k=='001' else '02 Site and object studies' if k in special else '03 '+a['chapter']+' scenes'
  req='REF01 · '+special.get(k,'style only, use the historical limits below')
  check='Check silhouette, period, visible brushwork and all edges at 105% crop. Reject generated text.'
  body=f"""{sid} · {asset} · {cap} (production identifiers only, omit them from the picture)
Paint one original wide 16:9 illustration, ideally 3840 × 2160. {style}. Follow the attached REF01 scene for hand-painted texture and atmospheric depth only. Use visible, irregular brush marks, tactile natural surfaces and restrained earth colours. Keep a quiet lower margin and 8% breathing room around essential shapes.

{setting}. {light}

Foreground — {fg}.
Midground — {mg}.
Background — {bg}.

Historical limits — {guard}
Do not include 3D, CGI, photorealism, game-engine imagery, glossy plastic figures, photographic lens effects, modern intrusions, text, pseudo-writing, numbers, labels, borders, logos, watermarks, signatures or interface graphics. Do not reproduce the reference composition."""
  body=body.replace('against A.', 'against the Archaeological Survey of India reference.').replace('against M.', 'against Met object 39328.')
  if k in special:body=body.replace('Historical limits', 'Use the separate subject reference for form and proportion. If missing, request it before drawing.\nHistorical limits')
  if k=='060':body=body.replace('modern intrusions','modern advertisements')
  put(file,body+'\n')
  combined+=f"\n## {key} · {cap}\n\n{req} · {ref}\n\n~~~text\n{body}\n~~~\n"
  desc=orig+' '+light
  tag='REF01 · painted scene'
 else:
  bbox,date,labels,action,confidence,qual=geo[k]
  dest='production/geo/plates/'+key+'_v01.png'
  file='production/geo/specs/'+key+'.md'
  batch='04 Atlas · '+a['chapter']
  req='REF02 · '+date+' · '+qual
  check='Check source and licence, coordinates, dated context, label collisions and sea/land masks.'
  tag='REF02 · illustrated atlas'
  desc=orig.replace('navy water','muted blue-grey water')+' '+action
  body=f"""# {key} · {cap}

{style} · {a['in_tc']}–{a['out_tc']} · {a['frames']} frames

**Purpose** · {cap}. {action}

**Period and date display** · {date}  
**Geographic frame** · {orig.replace('navy water','blue-grey water')}  
**QGIS bookmark** · {sid} {asset} · WGS 84 EPSG:4326 · west, south, east, north in degrees · {bbox}  
**Location and label set** · {labels}  
**Editorial key** · {text}  
**Visible qualifier** · {qual}

**Claims** · {a['claims']} · {ref}  
**Confidence** · {confidence}  
**Historical limit** · {guard}

{guide}

Use the named bookmark to frame the composition. Fit with padding, never stretch geography. Verify locations with a gazetteer and record the source, licence, CRS and vintage of relief, coastline and river data. Treat modern hydrography as context only. Omit uncertain intermediate points. Where a territorial wash is used add “Borders approximate” to the key. Merge duplicate labels into one. Keep the date fixed and prioritise the main place name in short shots.

**Future delivery** · {dest} · 3840 × 2160 PNG with editable layers retained in the separate QGIS project. {check}
"""
  put(file,body);atlas+='\n'+body.replace('# '+key,'## '+key)
 a['composition']=desc
 m['shots'][sid]['board']=m['shots'][sid]['board'].replace(orig,desc)+' | '+tag
 board=board.replace('\n'+orig+'\n',f'\n{desc}\n\n[{tag} · {asset}](../{file})\n')
 b.update(batch=batch,status='Prompt ready' if k in sc else 'Specification ready',brief=desc,requirements=req,reference=ref,chapter=a['chapter'],segment=a['segment'],frames=a['frames'],style=style,guide=tag,brief_file=file,destination=dest,quality_check=check,received='No',accepted='No',version='',sha256='',rights='Pending',notes='')
put('production/nano/NANO_BANANA_PROMPTS.md',combined)
put('production/geo/QGIS_SPECIFICATIONS.md',atlas)
put('development/STORYBOARD.md',board)
table('development/SHOT_MANIFEST.csv',r);table('development/ASSET_QUEUE.csv',q)
put('development/gate-d-prep.json',json.dumps(m,ensure_ascii=False,indent=2))

