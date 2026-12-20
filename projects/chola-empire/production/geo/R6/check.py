from pathlib import Path as P
import json,subprocess as sp,hashlib,cv2 as cv,numpy as np,csv,zipfile
d=P('reviews/maps_R6')
def load(f):return json.loads(P(f).read_text(encoding='utf-8-sig'))
def sha(f):return hashlib.sha256(P(f).read_bytes()).hexdigest()
def probe(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_chapters','-show_entries','stream=width,height,r_frame_rate,nb_frames:packet=pts,duration,data_hash','-show_data_hash','sha256','-of','json',str(f)]))
q=load(d/'QA_R6.json');prev=load('reviews/maps_R5/QA_R5b.json')
s=load('reviews/assembly01/assembly.json')['shots']
old=probe('reviews/maps_R5/Film_R5b.mp4')
new=probe(d/'Film_R6.mp4');reel=probe(d/'Maps_R6.mp4')
assert old['chapters']==new['chapters'] and len(old['chapters'])==7
for obj,count in [(new,8068),(reel,1995)]:
 assert len(obj['packets'])==count and all(p['pts']==1000*i and p['duration']==1000 for i,p in enumerate(obj['packets']))
 assert obj['streams'][0]['width']==1920 and obj['streams'][0]['r_frame_rate']=='30/1'
assert sha('reviews/maps_R5/Film_R5b.mp4')==prev['sha256']
def pcm(f):return hashlib.sha256(sp.check_output(['ffmpeg','-v','error','-i',str(f),'-map','0:a:0','-f','s16le','-'])).hexdigest()
assert pcm(d/'Film_R6.mp4')==pcm('reviews/maps_R5/Film_R5b.mp4')
with zipfile.ZipFile('checkpoints/before-preliminary-r24.zip') as z:assert all(sha(k)==v for k,v in json.loads(z.read('sha256.json')).items())
v=cv.VideoCapture(str(d/'Maps_R6.mp4'))
audit=[];images=[];mp=0;unmodified=0
for k in sorted(s):
 shot=s[k];a,b=shot['start'],shot['end'];count=b-a
 if shot['kind']!='Map':
  assert q['shots'][k]==prev['shots'][k]
  assert old['packets'][a:b]==new['packets'][a:b],k
  unmodified+=count
  continue
 changed=int(k) in (22,29,32,35,36,46,50,51)
 assert (q['shots'][k]!=prev['shots'][k]) == changed
 assert (old['packets'][a:b]!=new['packets'][a:b]) == changed
 assert all(j['data_hash']==u['data_hash'] for j,u in zip(new['packets'][a:b],reel['packets'][mp:mp+count]))
 batch=[]
 for j in range(count):
  ok,f=v.read();assert ok and f.max()>16
  if j in [int(count*t) for t in (.09,.52,.93)]:batch.append(cv.resize(f,(512,288),interpolation=cv.INTER_AREA))
 change=int((cv.absdiff(batch[0][:238],batch[2][:238]).max(axis=2)>30).sum());assert change>90
 audit.append(dict(shot='CH'+k,revised=changed,film_sec=round(a/30,3),reel_sec=round(mp/30,3),duration_frames=count,different_pixels=change))
 if k in ['022','029','032','035','036']:images.append(np.hstack(batch))
 mp+=count
assert mp==1995 and len(audit)==15 and not v.read()[0]
assert unmodified==6073
with (d/'Map_index.csv').open('w',newline='') as o:
 w=csv.DictWriter(o,fieldnames=list(audit[0]));w.writeheader();w.writerows(audit)
cv.imwrite(str(d/'Progression.jpg'),np.vstack(images),[cv.IMWRITE_JPEG_QUALITY,94])
check=dict(maps=len(audit),revised=[a["shot"] for a in audit if a["revised"]],reel_frames=mp,unchanged_non_map_packets=unmodified,matched_chapters=7,unchanged_audio=True,full_movie=new['streams'][0],r5b_sha256=prev['sha256'],r6_sha256=q['sha256'])
(d/'Change_check.json').write_text(json.dumps(check,indent=2))
print(check)
