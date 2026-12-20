from picture import *
snd=model.read(Q/'Sound.json')
assert snd['atmosphere_sha256']==model.sha(C/'Atmosphere.wav')
rows=model.read(C/'picture.json')['clips']
assert len(rows)==63 and all(model.sha(P(r['clip']))==r['digest'] and r['input_hash']==s['source_hash'] and r['shot']==s['sid'] for r,s in zip(rows,shots.values()))
signature=model.digest([[r['digest'] for r in rows],model.sha(c.audio),model.sha(C/'chapters.ffmeta'),model.sha(P(__file__)),snd])
out=P('outputs')/('The_Chola_Empire_'+signature[:8]+'.mp4')
def mux(path):
 args=['ffmpeg','-v','error','-nostdin','-f','concat','-safe','0','-i',C/'picture.ffconcat','-i',c.audio,'-i',C/'Atmosphere.wav','-f','ffmetadata','-i',C/'chapters.ffmeta',
 '-filter_complex','[1:a]aresample=44100,pan=stereo|c0=c0|c1=c0[voice];[voice][2:a]amix=inputs=2:duration=first:normalize=0[mix]',
 '-map','0:v:0','-map','[mix]','-map','1:a:0','-map_metadata','3','-map_chapters','3','-c:v','copy','-bsf:v','setts=pts=N*1000:dts=N*1000:duration=1000:time_base=1/30000',
 '-c:a:0','aac','-b:a:0','256k','-c:a:1','copy','-disposition:a:0','default','-disposition:a:1','0',
 '-metadata:s:a:0','language=eng','-metadata:s:a:1','language=eng','-metadata:s:a:0','handler_name=English - narration and ambience','-metadata:s:a:1','handler_name=English - original narration',
 '-video_track_timescale','30000','-movie_timescale','4410000','-movflags','+faststart','-n',path]
 sp.run(args,check=True)
media.produce(out,mux)
model.write(Q/'Master.json',dict(file=out.as_posix(),key=signature,sha256=model.sha(out)))
print(out,out.stat().st_size,flush=True)
info=media.probe(out)
print([(s['codec_name'],s.get('start_time'),s.get('duration'),s.get('nb_frames')) for s in info['streams']])
qa=media.qa(out,c.m);print(qa);model.write(Q/'Pipeline_QA.json',qa);assert qa['passed']
