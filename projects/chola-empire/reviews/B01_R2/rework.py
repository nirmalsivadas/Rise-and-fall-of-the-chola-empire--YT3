from pathlib import Path as P
import json,zipfile,csv,io,re,html
def read(f):return P(f).read_text(encoding='utf-8-sig')
def write(f,s):P(f).write_text(s,encoding='utf8')
d=P('reviews/B01_R2')
m=json.loads(read('project.json'));assert m['revision']==23
rows=[r.split('|') for r in read(d/'direction.psv').splitlines()]
names=['development/'+x for x in ['ASSET_QUEUE.csv','SHOT_MANIFEST.csv','STORYBOARD.md','HISTORICAL_CHECKS.md','board-source.psv','ASSET_PLAN.md']]+['production/nano/'+x for x in ['batches/B01.md','batches/START.md','scenes.psv','NANO_BANANA_PROMPTS.md']]+[f'production/nano/prompts/CH{r[0]}_ART{r[0]}.txt' for r in rows]
with zipfile.ZipFile(d/'B01_before_R2.zip','x',zipfile.ZIP_DEFLATED) as z:
 for f in names+['project.json']:z.write(f)
q,r=[list(csv.DictReader(io.StringIO(read(f)))) for f in names[:2]]
board,hist,src,plan,_,start,sc,allp=map(read,names[2:10])
src=src.splitlines();sc=sc.splitlines()
intro='''# B01 · The imperial court · R2

Check Gemini Settings → Media Watermark before using another generation. [Evidence and visual review](../../../reviews/B01_R2/RESEARCH.md).

Use [CH001](../originals/CH001_ART001_v01.png) for paint texture only. Leave the five rejected compositions out of the generation. Paste one complete block at a time. First try CH003. For CH023 add the accepted CH020 as a second reference for the same ruler. Save original downloads without re-encoding and keep the correct native extension.
'''
book=intro;cards=''
for k,title,desc,fx,limit,subject,front,mid,back in rows:
 i=int(k)-1;sid='CH'+k;aid='ART'+k;a=r[i];b=q[i]
 assert a['shot']==b['shot']==sid and b['status']=='Pending'
 body=f"""{sid} · {aid} · {title} — production ID only. Create ONE landscape 16:9 painting, highest available resolution.

{subject}

{front}

{mid}

{back}

Cinematic Painterly 2D Historical Documentary. Use CH001 only for brush texture, atmospheric depth and natural light. {('Use the second reference, CH020, only for Rajaraja’s face, attire and throne.' if k=='023' else '')} Paint a believable Tamil royal interior at epic scale. Tall timber pillars on granite bases, plaster over fired brick, a continuous roof and richly worked beams. Visible layered brushwork, tactile silk, matte skin, believable weight, individual faces and naturally posed hands. Keep the lower caption band quiet and essential details inside an 8% margin.

Illustrative reconstruction. {limit} Stay entirely indoors. Exclude courtyards, sky, terraces, benches, seated figures on ledges, rear views of the king, European or Mughal court styling, magical effects, 3D, CGI, photorealism, lettering, logos, watermarks and corner icons.""".replace('light.  Paint','light. Paint')
 write(b['brief_file'],body+'\n')
 part=f"## {sid} · {title}\n\n{a['in_tc']}–{a['out_tc']} · {a['seconds']} s · {b['destination']}\n\n~~~text\n{body}\n~~~\n"
 book+='\n'+part
 allp=re.sub(r'(?ms)^## '+sid+'_'+aid+r' .*?^~~~\s*$',lambda _:part.replace('## '+sid+' ·','## '+sid+'_'+aid+' ·')+'\n',allp)
 cards+=f'<article><div><small>{sid} &nbsp; / &nbsp; {a["in_tc"]} – {a["out_tc"]}</small><h2>{title}</h2></div><button onclick="copyPrompt(this)">Copy {sid}</button><pre>{html.escape(body)}</pre><small>{b["destination"]}</small></article>'
 for old,new in [(sid+' · '+a['title'],sid+' · '+title),(a['composition'],desc),(a['suggestion'],fx),(a['check'],limit)]:
  assert old in board,old
  board=board.replace(old,new,1)
 hist=hist.replace('- '+sid+' · '+a['check'],'- '+sid+' · '+limit)
 a.update(title=title,composition=desc,suggestion=fx,check=limit)
 b.update(subject=title,brief=desc,restriction=limit,requirements='B01 R2 · CH001 brushwork only'+(' + approved CH020 character reference' if k=='023' else ''),notes='Rework pending. Prior examples are feedback only. See reviews/B01_R2/RESEARCH.md',quality_check='King, visible throne and instruction readable at thumbnail size. Check palace roof, figures and corner mark.')
 m['shots'][sid]['board']=' | '.join(a[v] for v in ['segment','title','composition','suggestion','overlay','claims','check'])+' | CH001 painterly reference · B01 R2'
 src[i]='|'.join(src[i].split('|')[:3]+[title,desc,fx,a['overlay'],limit])
 j=next(j for j,t in enumerate(sc) if t.startswith(k+'|'))
 sc[j]='|'.join([k,subject,front,mid,back,'Use B01 R2 master prompt for final direction.'])
assert all(allp.count('## CH'+x[0]+'_ART'+x[0])==1 and read(names[10+i]).strip() in allp for i,x in enumerate(rows))
for f,vals in zip(names,[q,r]):
 with open(f,'w',newline='',encoding='utf-8-sig') as h:
  w=csv.DictWriter(h,fieldnames=vals[0]);w.writeheader();w.writerows(vals)
for f,v in zip(names[2:10],[board,hist,'\n'.join(src)+'\n',plan+'\n## B01 revision 2\n\nThe [revised palace prompts](../production/nano/batches/B01.md) supersede the earlier settings for these six shots. All six await generation. [Research and watermark guidance](../reviews/B01_R2/RESEARCH.md).\n',book,start.replace('B01 · Court and administration','B01 · The imperial court · R2'), '\n'.join(sc)+'\n',allp.replace('prompts · D1','prompts · B01 updated to R2').replace('Attach REF01_scene.png for style.','For B01 use CH001 for brushwork only. For other shots follow the batch guide.')]):write(f,v)
write(d/'edit.json',json.dumps(m,ensure_ascii=False,indent=2))
write(d/'PROMPTS.html','''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The Chola Empire | B01</title><style>body{max-width:880px;margin:4% auto;padding:22px;background:#f7f1e4;color:#37251e;font:18px/1.55 Georgia}h1{font-size:clamp(36px,6vw,64px);line-height:1.1;margin:.3em 0}h2{margin:0}article{padding:28px 0;border-top:1px solid #ae885a;display:grid;grid-template-columns:1fr auto;gap:12px}small,button{font:600 14px/1.6 system-ui;letter-spacing:.04em;color:#794422}pre,article>small{white-space:pre-wrap;grid-column:1/-1;margin:0;font:16px/1.55 system-ui;overflow-wrap:anywhere}article>small{font-size:13px}button{align-self:start;background:#70341e;color:white;border:0;padding:10px 15px;border-radius:6px;cursor:pointer}a{color:#7d361f}</style><small>THE CHOLA EMPIRE &nbsp; / &nbsp; B01 &nbsp; / &nbsp; REVISION 2</small><h1>The imperial court</h1><p>Check <a href="https://support.google.com/gemini/answer/17405358?hl=en">Settings → Media Watermark</a> first. Google limits this switch to AI Ultra in India. A prompt cannot override it.</p><p>Attach CH001 for paint handling. Start with CH003 and check the original download. Add the accepted CH020 portrait as a second reference for CH023. Each button copies only that shot’s prompt.</p>'''+cards+'''<script>async function copyPrompt(b){let p=b.parentNode.querySelector('pre'),label=b.innerText;try{await navigator.clipboard.writeText(p.textContent);b.innerText='Copied'}catch(e){let r=document.createRange();r.selectNodeContents(p);let s=getSelection();s.removeAllRanges();s.addRange(r);b.innerText='Press Ctrl+C'}setTimeout(()=>b.innerText=label,2200)}</script></html>''')
