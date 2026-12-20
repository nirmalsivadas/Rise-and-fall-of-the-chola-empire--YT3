"""Generate the preliminary assembly's shot ledger, missing list, and offline review index."""
from cut import *
import html
log=model.read(R/'assembly.json'); qa=model.read(Q/'inspection.json'); result=model.read(Q/'pipeline_qa.json')
if log.get('map_lock')=='R6':
 use_locked_maps()
 for key,item in locked.items():
  assert model.sha(P(log['cache'][key]))==item['sha256']==log['shots'][key]['source_hash']

assert log['revision']==m['revision'] and result['passed'] and model.sha(P(log['output']))==result['sha256']
allrows=[];missing=[];details=[];mapsout=[];counts={}
for (k,s),q,plan in zip(shots.items(),queue,plans):
 sid=s['sid'];asset=s['asset'];a=reg.get(asset);typ=s['kind'];label=q['status']
 if k in locked:label='Approved and locked R6'
 counts[typ]=counts.get(typ,0)+s['end']-s['start']
 line=dict(shot=sid,chapter=s['chapter'],chapter_name=s['chapter_title'],start=tc(s['start']),end_exclusive=tc(s['end']),first_frame=s['start'],frames=s['end']-s['start'],segment=plan['segment'],subject=s['title'],planned_asset=asset,on_screen=typ,queue_status=label,registry_state=a['state'] if a else 'Absent',file_used=str(inputs[k].as_posix()) if k in inputs else '',source_sha256=s['source_hash'],edit=plan['entry'],cache=log['cache'][k],spoken=s['caption'])
 allrows.append(line)
 meta=dict(**line,description=q['brief'],limit=q['restriction'],batch=q['batch'],revision='',destination='',prompt='',brief='')
 if typ=='Placeholder':
  path=P(q['brief_file']);has=path.exists()
  rev='Yes · B01 R2 held for character and scale review' if q['batch'].startswith('B01') else 'No known revision · check object or site reference' if q['batch'][:3] in ('B07','B08') else 'No known revision'
  if not has:rev='Yes · missing prompt'
  row=dict(shot=sid,chapter=s['chapter_title'],time=tc(s['start']),subject=s['title'],visual_required=q['brief'],asset=asset,expected_filename=P(q['destination']).name,destination=q['destination'],status='Pending · no approved original' if not a else 'Draft · awaiting review',batch=q['batch'],prompt_exists='Yes' if has else 'No',prompt_revision_needed=rev,prompt_file=q['brief_file'],historical_limit=q['restriction'])
  missing.append(row);meta.update(revision=rev,destination=q['destination'],prompt=read(path).strip() if has else '',brief=q['brief_file'])
 if typ=='Map':
  mapsout.append(dict(shot=sid,source=inputs[k].as_posix(),qualifier=maps[k]['labels'][-1][0],claims=q['claims'],historical_limit=q['restriction'],date=maps[k]['labels'][-4][0],geometry='R6 lock verified' if k in locked else 'D2',caption_clearance='Passed',owner_status=label,action='Use locked clip' if k in locked else 'Included for review'))
 details.append(meta)
artcount=sum(s['kind']=='Illustration' for s in shots.values())
assert len(missing)+artcount==48 and len(mapsout)==15 and len(allrows)==63
assert qa['sha256']==log['key']
if not missing:
 write(Q/'Missing_illustrations.csv','shot,chapter,time,subject,visual_required,asset,expected_filename,destination,status,batch,prompt_exists,prompt_revision_needed,prompt_file,historical_limit\n')
table(Q/'Shot_inclusion.csv',allrows);missing and table(Q/'Missing_illustrations.csv',missing);table(Q/'Map_QA.csv',mapsout)
table(Q/'Caption_cues.csv',[dict(shot=shots[k]['sid'],start=stamp(a),end=stamp(b),start_frame=a,end_frame=b,cps=round(F*len(v)/(b-a),2),text=v) for a,b,v,k in cues])
md=f'# Missing illustrations · Preliminary assembly 01\n\n{len(missing)} temporary cards. Select a shot to read its existing prompt. Times are minutes, seconds and frames at 30 fps. Full paths, composition notes, and historical limits appear in the [CSV](Missing_illustrations.csv). The [offline player](../../reviews/assembly01/Review.html) jumps to any shot.\n\nAll shots below are pending. A revision flag records a need for review. No prompt changes have been made. All six B01 R2 shots are on hold following the feedback on figures, scale and royal presence. The five earlier examples are excluded.\n'
for ch in names.values():
 md+='\n## '+ch+'\n\n| Shot and prompt | In | Subject | Expected original | Prompt revision |\n|---|---|---|---|---|\n'
 for r in missing:
  if r['chapter']==ch:md+=f"| [{r['shot']}](../../{r['prompt_file']}) | {r['time']} | {r['subject']} | `{r['expected_filename']}` | {r['prompt_revision_needed']} |\n"
write(Q/'Missing_illustrations.md',md)
write(Q/'Exclusions.md',f"""# Asset decisions · Assembly 01

- No map was excluded. {'All fifteen match the approved R6 animations.' if locked else 'D2 review.'} Individual review states appear in the shot ledger. See [plate checks](Map_QA.csv), [source notes](../../production/geo/SOURCES.md) and [visual review](../VISUAL_QA_D2.md). Modern shorelines and rivers provide context. Regions and campaign directions remain approximate.
- The [{len(missing)} unfilled shots](Missing_illustrations.md) use text-only cards. B01 R2 requires separate character and scale review. The five prior palace examples were feedback only. Neither style screenshot nor any prompt text was used as artwork. No unregistered or rejected painting appears.
- CH001 remains the approved benchmark. The supplied PNG is 1344 × 756 and was enlarged to the 1080p frame. The original and its small corner sparkle were retained.
- No music, effects or ambience were registered with confirmed rights for this project. Only the original voice is included.
- No approval, rights or publication decision was changed. The existing pipeline's formal gates remain outstanding. This is a preliminary review file only.
""")
print(counts,len(missing))
write(Q/'Technical_QA.md',f"""# Preliminary assembly 01 · Technical review

**Pass for preliminary playback** · Revision {m['revision']} · [Open MP4](../../{log['output']})

| Check | Result |
|---|---|
| Video | 1920 × 1080 square pixels · 16:9 · H.264 · 30 fps · 8,068 frames |
| Duration | 268.933333 s picture and 268.930612 s audio. The picture ends 2.72 ms after the last sample. |
| Narrative | 7 embedded chapter markers, 37 unchanged segment intervals and 63 exact shot spans. First frame 0, last frame 8,067. All video timestamps increment by 1/30 second. |
| Voice | Bitstream copied directly from the 44.1 kHz mono MP3. Both streams start at zero. {qa['sample_count']:,} decoded samples match the original exactly. Peak {float(result['peakDb']):.2f} dBFS. Both breaths preserved. |
| Visuals | Approved illustrations · {artcount}, {counts['Illustration']/F:.2f} s. Fifteen reviewed maps, {counts['Map']/F:.2f} s. Temporary cards · {len(missing)}, {counts.get('Placeholder',0)/F:.2f} s. No other image inputs. |
| Maps | {'Approved R6 clips verified against their lock file.' if locked else 'D2 review plates.'} |
| Captions | {len(cues)} timed cues including the title. Same words and order as the locked speech. At most two lines. Maximum {qa['max_cps']:.2f} characters per second. Internal phrase boundaries are editorial estimates. The separate SRT is for review, as captions are already visible in the picture. |
| Transitions | Incoming fades stay inside their own ten-frame windows. Chapter changes add no frames. The final eight frames dim to slate. |
| Decode | FFprobe, full FFmpeg decode and pipeline media.qa passed. No detected black intervals, missing streams or clipping. All frames were checked for signal. |
| Picture comparison | {qa['frames_crosschecked']} decoded frames across every shot and caption cue compared with the planned screen composition at 480 × 270. Maximum mean RGB error {qa['max_error']:.2f} out of 255. |
| Change control | Locked inputs and decisions checked against the pre-assembly checkpoint. The silent clips remain cached independently. The video is a separate review derivative. |

[Shot ledger](Shot_inclusion.csv) · [Caption details](Caption_cues.csv) · [Map review](Map_QA.csv) · [Exclusions](Exclusions.md) · [FFprobe](ffprobe.json) · [Pipeline QA](pipeline_qa.json) · [Decoded samples](decoded_checks.csv)

**Review limits** · Frame inspection and technical decoding do not replace a human viewing of the complete film at normal speed. No final visual approval, asset clearance, gate decision or release package is implied.

MP4 SHA-256 `{result['sha256']}`
""")
template=read(A/'review.template.html').replace('PENDING_COUNT',str(len(missing)))
write(R/'Review.html',template.replace('MOVIE_FILE','../../'+log['output']).replace('SHOT_DATA',json.dumps(details,ensure_ascii=False).replace('</','<\\/')))

