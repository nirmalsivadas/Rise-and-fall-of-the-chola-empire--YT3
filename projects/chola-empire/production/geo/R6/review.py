from motion import *
import motion as m
import csv,concurrent.futures
from functools import lru_cache
from pathlib import Path
source=json.loads(Path('reviews/assembly01/assembly.json').read_text())
def render(i):
 key=f'{i:03}';s=c.shots[key];count=s['end']-s['start']
 opts=[c.model.sha(Path('production/geo/R6/'+p)) for p in ['motion.py','review.py']]
 if i not in (22,29,32,35,36,46,50,51):
  path=c.model.read(P('reviews/maps_R5/QA_R5b.json'))['shots'][key]
  assert c.media.cached(P(path));return path
 setup(i);lay=layer()
 dst=C/('CH'+key+'_'+c.model.digest([opts,s,c.model.sha(D/(m.key+'.png'))])[:16]+'.mp4')
 def work(tmp):
  proc=sp.Popen(['ffmpeg','-loglevel','error','-f','rawvideo','-video_size','1920x1080','-pix_fmt','rgb24','-framerate','30','-i','pipe:0','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709:flags=accurate_rnd,format=yuv420p,setsar=1','-c:v','libx264','-threads','4','-crf','16','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-bf','0','-g','90','-video_track_timescale','30000','-movie_timescale','30000',str(tmp)],stdin=sp.PIPE)
  subs=[]
  for a,b,lines in s['cues']:
   msg=' '.join(lines);ft=c.font('caps',43)
   assert ft.getlength(msg)<1750
   tile=np.array(c.labeltile([msg],True));subs.append((a-s['start'],b-s['start'],tile))
  for j in range(count):
   f=frame(j/(count-1),lay)
   if s['entry']=='fade' and j<10:
    u=ease((j+1)/10);f=cv.convertScaleAbs(f,alpha=u,beta=22*(1-u))
   for a,b,tile in subs:
    if a<=j<b:c.stamp_image(f,tile,min((1920-tile.shape[1])//2,1410-tile.shape[1]) if i in (32,35,36) else (1920-tile.shape[1])//2,929)
   proc.stdin.write(memoryview(f))
  proc.stdin.close();assert proc.wait()==0
  assert int(c.media.stream(c.media.probe(tmp),'video')['nb_frames'])==count
 c.media.produce(dst,work)
 print('Checked',key,dst,flush=True);return str(dst)
def main():
 new=source['cache'].copy()
 for i in intro:new[f'{i:03}']=render(i)
 assert len(new)==63 and sum(source['cache'][k]!=p for k,p in new.items())==15
 assert all(c.media.cached(P(p)) for p in new.values())
 for name,items in [('Maps',[k for k in new if int(k) in intro]),('Film',list(new))]:
  lst=C/(name+'.ffconcat')
  lst.write_text('ffconcat version 1.0\n'+''.join(f"file '{P(new[k]).resolve().as_posix()}'\nduration {(c.shots[k]['end']-c.shots[k]['start'])/30:.9f}\n" for k in items),encoding='utf8')
  opt=['-i',c.audio,'-f','ffmetadata','-i',c.C/(source['key'][:18]+'.ffmeta'),'-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2'] if name=='Film' else ['-an']
  dst=R/(name+'_R6.mp4')
  sp.run(['ffmpeg','-nostdin','-v','error','-f','concat','-safe','0','-i',lst,*opt,'-c','copy','-bsf:v','setts=pts=N*1000:dts=N*1000:duration=1000:time_base=1/30000','-video_track_timescale','30000','-movie_timescale','30000','-movflags','+faststart','-n',dst],check=True)
  info=c.media.probe(dst);v=c.media.stream(info,'video')
  assert int(v['nb_frames'])==(8068 if name=='Film' else 1995)
  print(dst,v['nb_frames'],flush=True)
 qa=c.media.qa(dst,c.m)
 print(qa,flush=True);assert qa['passed']
 def pcm(path):return sp.check_output(['ffmpeg','-v','error','-i',path,'-map','0:a:0','-f','s16le','-'])
 assert pcm(dst)==pcm(c.audio)
 qa.update(audio_identical=True,shots=new,original_movie=c.model.sha(P(source['output'])),maps_sha256=c.model.sha(R/'Maps_R6.mp4'))
 c.model.write(R/'QA_R6.json',qa)
if __name__=='__main__':main()
