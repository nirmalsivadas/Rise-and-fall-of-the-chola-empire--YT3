"""Decode the actual deliverable, compare shot boundaries, every cue and both audio tracks."""
from picture import *
import hashlib, json,re
from scipy.io.wavfile import read as readwav
master=model.read(Q/'Master.json');movie=P(master['file'])
assert master['sha256']==model.sha(movie)==model.read(Q/'Pipeline_QA.json')['sha256']
info=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-show_streams','-show_format','-of','json',movie]))
model.write(Q/'Probe.json',info)
def cmd(*args):return sp.check_output([str(x) for x in args])
def hashes(file):
 data=cmd('ffmpeg','-v','error','-i',file,'-map','0:v','-c:v','copy','-bsf:v','h264_mp4toannexb,filter_units=pass_types=1-5','-f','framehash','-')
 return [x.split(b',')[-1].strip() for x in data.splitlines() if not x.startswith(b'#')]
v,a,a2=info['streams'][:3]
assert v['nb_frames']=='8068' and v['time_base']=='1/30000' and v['r_frame_rate']=='30/1' and v['display_aspect_ratio']=='16:9'
assert v['width']==1920 and v['height']==1080 and a['channels']==2 and a2['codec_name']=='mp3' and a['disposition']['default']==1
assert all(float(l['start_time'])==0 for l in (v,a,a2))
assert len(info['chapters'])==7
for item,(ch,t),end in zip(info['chapters'],c.starts.items(),list(c.starts.values())[1:]+[8068]):
 assert item['tags']['title']==c.names[ch] and abs(float(item['start_time'])-t/30)<.001 and abs(float(item['end_time'])-end/30)<.001
packets=json.loads(cmd('ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts,duration,dts','-of','json',movie))['packets']
assert len(packets)==8068 and all(p['pts']==p['dts']==j*1000 and p['duration']==1000 for j,p in enumerate(packets))
ledger=model.read(C/'picture.json')['clips'];assert len(ledger)==len(shots)==63
full=hashes(movie);maps=[];boundary=[];last=0
for row,(k,s) in zip(ledger,shots.items()):
 lo=s['start'];hi=s['end']
 assert lo==last and lo==row['start'] and hi==row['end'] and row['asset']==s['asset']
 assert s['kind'] in ('Map','Illustration') and c.reg[s['asset']]['state']=='approved'
 assert model.sha(inputs[k])==row['input_hash']==s['source_hash']
 assert model.sha(P(row['clip']))==row['digest']
 if k in c.locked:
  assert row['input_hash']==row['digest']==c.locked[k]['sha256']
  maps.extend(full[lo:hi])
 assert hashes(row['clip'])==full[lo:hi] and len(full[lo:hi])==hi-lo,k
 boundary.append(dict(shot=s['sid'],first=lo,last=hi-1,entry=s['entry'],frames=hi-lo,source_verified=True,video_payload_verified=True))
 last=hi
assert last==len(full)==8068 and len(maps)==1995 and maps==hashes('reviews/maps_R6/Maps_R6.mp4')
c.table(Q/'Boundaries.csv',boundary)
print('Video payload, map, chapter and boundary checks passed',flush=True)
def audiohash(path,track):
 return cmd('ffmpeg','-v','error','-i',path,'-map',track,'-c:a','copy','-f','hash','-hash','sha256','-').decode().strip()
def audio(path,track):
 return np.frombuffer(cmd('ffmpeg','-v','error','-i',path,'-map',track,'-f','f32le','-'),np.float32)
compressed=audiohash(c.audio,'0:a:0')
assert compressed==audiohash(movie,'0:a:1')
orig=audio(c.audio,'0:a:0')
assert np.array_equal(orig,audio(movie,'0:a:1'))
mixed=audio(movie,'0:a:0').reshape(-1,2)
rate,bed=readwav(C/'Atmosphere.wav')
assert rate==44100 and len(orig)==len(bed) and 0<=len(mixed)-len(orig)<1024 and np.abs(mixed).max()<1
def rms(a):return float(np.sqrt(np.mean(a*a,dtype='float64')))
sections=[]
for seg in c.segments:
 lo,hi=[min(len(orig),int(seg[f])*1470) for f in ('frame_in','frame_out_exclusive')]
 expected=orig[lo:hi,None]+bed[lo:hi];got=mixed[lo:hi]
 ratio=rms(got-expected)/rms(expected)
 assert ratio<.085,(seg['id'],ratio)
 sections.append(dict(segment=seg['id'],first_sample=lo,end_exclusive=hi,voice_bitstream='unchanged',decoded_voice_identical=True,mix_error_db=round(20*math.log10(ratio),2)))
assert len(sections)==37 and sections[0]['first_sample']==0 and sections[-1]['end_exclusive']==len(orig)
assert all(x['end_exclusive']==y['first_sample'] for x,y in zip(sections,sections[1:]))
c.table(Q/'Audio_segments.csv',sections)
print('Audio verified',compressed,len(orig),max(x['mix_error_db'] for x in sections),flush=True)
srt=(R/'Chola_English.srt').read_text('utf8')
assert srt==c.srt() and srt.strip()==P('reviews/assembly01/Chola_English.srt').read_text(encoding='utf-8-sig').strip()
assert ' '.join(x[2] for x in c.cues)==c.m['editorial']['narration']
assert len(c.cues)==102 and all(x[1]<=y[0] for x,y in zip(c.cues,c.cues[1:]))
checks=set();cuelog=[]
for index,(lo,hi,t,k) in enumerate(c.cues,1):
 s=shots[k]; assert s['start']<=lo<hi<=s['end']
 checks.update([lo,(lo+hi)//2,hi-1])
 cuelog.append(dict(index=index,shot='CH'+k,start=lo,end_exclusive=hi,text=t,caption='Opening title' if k=='001' else 'R6' if k in c.maps else 'English'))
for s in shots.values():checks.update([s['start'],(s['start']+s['end'])//2,s['end']-1])
c.table(Q/'Subtitle_cues.csv',cuelog)
frameset={};low=255;dark=255;frozen=0
reader=sp.Popen(['ffmpeg','-v','error','-xerror','-i',movie,'-map','0:v:0','-vf','scale=480:270:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
for j in range(8068):
 f=np.frombuffer(reader.stdout.read(480*270*3),np.uint8).reshape(270,480,3)
 low=min(low,int(f.max()));assert f.max()>15,j
 if j in checks:frameset[j]=f
assert reader.stdout.read(1)==b'' and reader.wait()==0
print('Decoded 8068 frames',len(frameset),'sample positions',flush=True)
errors=[];thumbs=[]
for k,s in shots.items():
 indexes=sorted(i for i in checks if s['start']<=i<s['end'])
 mid=(s['start']+s['end'])//2
 thumbs.append((k,frameset[mid]))
 for j,pic in zip(indexes,frames(k,s,[i-s['start'] for i in indexes])):
  planned=cv.resize(pic,(480,270),interpolation=cv.INTER_AREA)
  err=cv.absdiff(planned,frameset[j])
  errors.append(dict(shot=s['sid'],frame=j,mean_rgb_error=round(float(err.mean()),3),caption_error=round(float(err[218:259].mean()),3)))
for page in range(3):
 sheet=Image.new('RGB',(3*474,7*292),'#132126');d=ImageDraw.Draw(sheet)
 for j,(k,frame) in enumerate(thumbs[21*page:21*(page+1)]):
  x=j%3*474+5;y=j//3*292+2
  sheet.paste(Image.fromarray(frame).resize((464,261)),(x,y))
  d.text((x+4,y+263),'CH'+k+'     '+c.tc(shots[k]['start'])+'     '+shots[k]['title'],font=c.font('caps',16),fill='#ebd3a0')
 sheet.save(R/f'Shots_{page+1}.jpg',quality=94)
c.table(Q/'Screen_checks.csv',errors)
assert len(errors)==len(checks)
worst=max(x['mean_rgb_error'] for x in errors);suberr=max(x['caption_error'] for x in errors)
print(worst,suberr,flush=True)
assert worst<6 and suberr<9
assert model.sha(P('project.json'))==model.read(Q/'Registration.json')['registry_sha256']
result=dict(file=movie.as_posix(),sha256=master['sha256'],passed=True,frames=8068,shots=63,chapter_boundaries=7,visual_joins=62,voice_samples=len(orig),sample_rate=rate,voice_packet_hash=compressed,voice_track_identical=True,first_sample_alignment=True,segments=len(sections),worst_mix_error_db=max(x['mix_error_db'] for x in sections),blank_frames=0,all_frames_decoded=True,source_picture_payload_frames=len(full),R6_identical_frames=len(maps),cues=len(c.cues),SRT_unchanged=True,screen_samples=len(errors),max_RGB_error=worst,max_caption_error=suberr)
model.write(Q/'QA.json',result);print(result)
