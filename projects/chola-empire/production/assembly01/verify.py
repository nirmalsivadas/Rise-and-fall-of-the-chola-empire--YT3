from cut import *
import collections
log=model.read(R/'assembly.json')
if log.get('map_lock')=='R6':
 use_locked_maps()
 for key,item in locked.items():
  assert model.sha(P(log['cache'][key]))==item['sha256']==log['shots'][key]['source_hash']

movie=P(log['output'])
def run(*args):
 return sp.check_output([str(a) for a in args])
def probe(*args):
 return json.loads(run('ffprobe','-v','error','-of','json',*args,movie))
def audio_hash(path):
 return run('ffmpeg','-v','error','-i',path,'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-').decode().strip()
def pcm(path):
 return np.frombuffer(run('ffmpeg','-v','error','-i',path,'-map','0:a:0','-f','s16le','-'),dtype='<i2')
info=probe('-show_streams','-show_chapters','-show_format')
model.write(Q/'ffprobe.json',info)
video=media.stream(info,'video');sound=media.stream(info,'audio')
vpack=probe('-select_streams','v','-show_entries','packet=pts,duration')['packets']
print('Packets',len(vpack),vpack[:2],vpack[-1])
print('Timestamps',[(k,t['start_time'],t['duration']) for k,t in [('audio',sound),('video',video)]])
pa=pcm(audio);pb=pcm(movie)
print('Samples',len(pa),len(pb),'identity',np.array_equal(pa,pb),flush=True)
result=media.qa(movie,m)
print(result,flush=True)
model.write(Q/'pipeline_qa.json',result)
assert result['passed'] and len(vpack)==8068
assert all(p['pts']==1000*i and p['duration']==1000 for i,p in enumerate(vpack))
assert video['time_base']=='1/30000' and video['display_aspect_ratio']=='16:9'
assert sound['codec_name']=='mp3' and audio_hash(audio)==audio_hash(movie) and np.array_equal(pa,pb)
assert len(info['chapters'])==7 and all(abs(float(c['start_time'])-s/30)<.001 and c['tags']['title']==names[k] for (k,s),c in zip(starts.items(),info['chapters']))
before=json.loads(zipfile.ZipFile('checkpoints/before-preliminary-r24.zip').read('sha256.json'))
mutable={'production/PRODUCTION_LOG.md'}
if m['revision']>24:
 mutable.update({'project.json','development/ASSET_QUEUE.csv'})
 for key,record in base['assets'].items():
  assert reg[key]['sha256']==record['sha256'] and model.sha(P(record['file']))==record['sha256']
 for q in queue:
  if q['asset'].startswith('ART') and q['asset'] in reg:
   a=reg[q['asset']]
   assert q['sha256']==a['sha256']==model.sha(P(q['destination']))
   assert (q['accepted']=='Yes')==(a['state'] in ('approved','final'))
assert all(model.sha(P(p))==v for p,v in before.items() if p not in mutable)
assert all(media.cached(P(path)) for path in log['cache'].values()) and len(log['cache'])==63
assert len(cues)>90 and all(a<b and len(balance(v))<=2 for a,b,v,k in cues)
assert all(cues[j][1]<=cues[j+1][0] for j in range(len(cues)-1))
for k in maps: validate_map(k)
print('Cue speeds',max((len(v)*F/(b-a),v) for a,b,v,k in cues),flush=True)
# Independent decode of every frame at review scale. Compare each displayed cue to its own expected layout.
checkpts={}
for k,s in shots.items():
 checkpts[(s['start']+s['end'])//2]=k
 for u,v,_ in s['cues']:checkpts[(u+v)//2]=k
keyframes={}
reader=sp.Popen(['ffmpeg','-v','error','-xerror','-i',str(movie),'-map','0:v:0','-vf','scale=480:270:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
darkest=255;errors=[];frames={}
for n in range(8068):
 buf=reader.stdout.read(480*270*3);assert len(buf)==480*270*3
 frame=np.frombuffer(buf,np.uint8).reshape((270,480,3));peak=int(frame.max());darkest=min(darkest,peak);assert peak>15,n
 if n in checkpts:frames[n]=frame
assert not reader.stdout.read(1) and reader.wait()==0
for k,s in shots.items():
 indexes=[n for n in frames if checkpts[n]==k]
 mid=(s['start']+s['end'])//2
 keyframes[k]=Image.fromarray(frames[mid])
 for n,ref in zip(indexes,renderframes(k,s,[n-s['start'] for n in indexes])):
  expected=cv.resize(ref,(480,270),interpolation=cv.INTER_AREA)
  diff=cv.absdiff(expected,frames[n])
  errors.append(dict(shot=s['sid'],frame=n,mean_error_RGB=round(float(diff.mean()),3),caption_band_error=round(float(diff[220:256].mean()),3)))
  assert diff.mean()<6 and diff[220:256].mean()<9,(k,n,errors[-1])
table(Q/'decoded_checks.csv',errors)
def montage(keys,f,width):
 height=width*9//16
 sheet=Image.new('RGB',(3*(width+12),math.ceil(len(keys)/3)*(height+42)),(18,25,30))
 d=ImageDraw.Draw(sheet)
 for i,k in enumerate(keys):
  x=6+i%3*(width+12);y=i//3*(height+42)+4
  sheet.paste(keyframes[k].resize((width,height),Image.Resampling.LANCZOS),(x,y))
  d.text((x+5,y+height+6),'CH'+k+'     '+tc(shots[k]['start']),font=font('caps',18),fill=gold)
 sheet.save(R/f,quality=94)
keyframes['001'].save(R/'Title.jpg',quality=97)
for ch in names:montage([k for k,s in shots.items() if s['chapter']==ch],ch+'.jpg',480)
montage(['001','002','003','012','020','022','029','032','043','051','057','059'],'Overview.jpg',480)
post=dict(sha256=log['key'],movie_sha256=result['sha256'],frames_decoded=8068,frames_crosschecked=len(errors),max_error=max(e['mean_error_RGB'] for e in errors),
    minimum_frame_peak=darkest,caption_count=len(cues),max_cps=round(max(len(v)*F/(b-a) for a,b,v,k in cues),2),
    compressed_audio=audio_hash(movie),sample_count=len(pb),pcm_identical=True,total_shots=len(shots),map_count=len(maps),chapter_count=len(starts),segment_count=len(segments),
    timings_exact=True,originals_locked=True)
model.write(Q/'inspection.json',post)
print(post,flush=True)

