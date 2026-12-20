import subprocess, re, json, os, uuid, shutil
from pathlib import Path
from model import check,sha,digest,read,write

def run(*args,cwd=None):
    result=subprocess.run(list(map(str,args)),cwd=cwd,capture_output=True,encoding='utf8',errors='replace',
                          timeout=180 if str(args[0]) in ('inkscape','ffprobe') else None)
    if result.returncode:
        raise RuntimeError(str(args[0])+' failed '+result.stderr[-1500:])
    return result.stdout,result.stderr

def ff(*args,cwd=None):
    return run('ffmpeg','-nostdin','-hide_banner','-loglevel','info','-xerror','-y',*args,cwd=cwd)[1]

def probe(path):
    return json.loads(run('ffprobe','-v','error','-show_streams','-show_format','-of','json',path)[0])

def stream(info,kind):
    return next((x for x in info['streams'] if x['codec_type']==kind),{})

def spans(m):
    start=0
    for key in m['order']:
        x=m['shots'][key]
        yield key,x,start
        start+=x['frames']

def cached(path):
    meta=path.with_suffix('.hash.json')
    return path.exists() and meta.exists() and read(meta)==sha(path)

def produce(path,fn):
    if cached(path):
        return
    tmp=path.with_name(uuid.uuid4().hex+path.suffix)
    fn(tmp)
    check(tmp.stat().st_size,'empty output')
    if path.exists():
        os.replace(path,path.with_name(uuid.uuid4().hex+'.damaged'))
    os.replace(tmp,path)
    write(path.with_suffix('.hash.json'),sha(path))

def prepare(d,a,p):
    path=d/a['file']
    if path.suffix!='.svg':
        return path
    target=d/'cache'/(digest([a['sha256'],p['width'],run('inkscape','--version')[0]])+'.png')
    produce(target,lambda out:run('inkscape',path,'--export-width='+str(p['width']),'--export-filename='+str(out)))
    return target

def inputs(d,m,x):
    p=m['profile']
    return [prepare(d,m['assets'][i],p) for i in [x['asset'],*x['layers']]]

def inspect_inputs(d,m):
    fps=m['profile']['fps']
    times={}
    for key,x,start in spans(m):
        times[key]=start/fps
        check(x['engine'] in ENGINES,'missing engine '+x['engine'])
        for i,path in enumerate(inputs(d,m,x)):
            info=probe(path)
            v=stream(info,'video')
            check(v,key+' requires visual media')
            if path.suffix not in ('.png','.jpg','.jpeg','.webp','.bmp'):
                length=float(v.get('duration',info['format'].get('duration',0)))
                check(length+0.001>=x['frames']/fps+(0 if i else x['trim']),key+' short clip')
    for key,t in m['audio'].items():
        info=probe(d/m['assets'][t['asset']]['file'])
        a=stream(info,'audio')
        check(a and float(a.get('duration',info['format'].get('duration',0)))>t['trim'],key+' missing audio range')
        check(times[t['anchor']]+t['offset']<m['durationFrames']/fps,key+' starts after end')
    check(m['profile']['renderer'] in RENDERERS,'renderer unavailable')

def composite(paths,x,p,out):
    w,h,f,n=p['width'],p['height'],p['fps'],x['frames']
    args=[]
    filters=[]
    for i,path in enumerate(paths):
        if path.suffix in ('.png','.jpg','.jpeg','.webp','.bmp'):
            args+=['-loop','1','-framerate',f]
        elif not i:
            args+=['-ss',x['trim']]
        args+=['-i',path]
        chain=f'[{i}:v]fps={f},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,format=rgba'
        if x['motion']=='push':
            rate=(0.05+0.025*i)/max(n-1,1)
            chain+=f",zoompan=z='1+on*{rate:.12f}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={w}x{h}:fps={f}"
        filters.append(chain+f'[v{i}]')
        if i:
            filters.append(f'[v0][v{i}]overlay=shortest=1:format=auto[v0]')
    tail='[v0]format=yuv420p'
    if x['transition']=='fade':
        tail+=f',fade=in:s=0:n={max(1,min(n//2,f//3))}'
    ff(*args,'-filter_complex',';'.join(filters+[tail+'[o]']),'-map','[o]','-frames:v',n,
       '-c:v','libx264','-preset','veryfast','-crf',p['crf'],'-threads',4,out)
    check(int(stream(probe(out),'video')['nb_frames'])==n,'short rendered shot')

ENGINES={'local':('local-v1',composite)}
def assemble(d,m,parts,out):
    fps=m['profile']['fps']
    duration=m['durationFrames']/fps
    listing=d/'cache'/(digest([x.name for x in parts])+'.txt')
    listing.write_text(''.join(f"file '{path.name}'\n" for path in parts),encoding='ascii')
    args=['-f','concat','-safe',1,'-i',listing.name,'-f','lavfi','-i','anullsrc=r=48000:cl=stereo']
    starts={key:start/fps for key,x,start in spans(m)}
    chains=[]
    labels='[1:a]'
    for i,(_,t) in enumerate(sorted(m['audio'].items()),2):
        args+=['-i',d.resolve()/m['assets'][t['asset']]['file']]
        ms=round((starts[t['anchor']]+t['offset'])*1000)
        chains.append(f"[{i}:a]atrim=start={t['trim']},asetpts=PTS-STARTPTS,volume={t['gain']},adelay={ms}:all=1[a{i}]")
        labels+=f'[a{i}]'
    chains.append(labels+f'amix=inputs={len(chains)+1}:normalize=0,atrim=duration={duration}[mix]')
    ff(*args,'-filter_complex',';'.join(chains),'-map','0:v','-map','[mix]','-c:v','copy',
       '-c:a','aac','-b:a','192k','-ar',48000,'-movflags','+faststart',out.resolve(),cwd=listing.parent)

RENDERERS={'ffmpeg':('concat-v1',assemble)}
def plan(d,m):
    p=m['profile']
    version=run('ffmpeg','-version')[0].splitlines()[0]
    parts=[]
    for key,x,start in spans(m):
        paths=inputs(d,m,x)
        engine,fn=ENGINES[x['engine']]
        h=digest([version,engine,{k:v for k,v in x.items() if k not in ('board','caption')},
                  {k:v for k,v in p.items() if k!='renderer'},[sha(path) for path in paths]])
        parts.append((key,d/'cache'/(h+'.mp4'),fn,paths,x))
    tag,render=RENDERERS[p['renderer']]
    h=digest([tag,p,[part[1].name for part in parts],m['order'],m['audio'],
              {k:m['assets'][t['asset']]['sha256'] for k,t in m['audio'].items()}])
    return parts,d/'outputs'/(h+'.mp4'),render

def render(d,m):
    parts,out,join=plan(d,m)
    for key,path,fn,paths,x in parts:
        print(key,'cached' if cached(path) else 'building',flush=True)
        produce(path,lambda tmp:fn(paths,x,m['profile'],tmp))
    produce(out,lambda tmp:join(d,m,[part[1] for part in parts],tmp))
    print(out)
    return out

def qa(path,m):
    from fractions import Fraction
    info=probe(path)
    v,a=stream(info,'video'),stream(info,'audio')
    p=m['profile']
    dur=m['durationFrames']/p['fps']
    logs=ff('-v','info','-err_detect','explode','-i',path,'-vf','blackdetect=d=0.08:pix_th=0.05',
            '-af','astats=metadata=0:reset=0','-f','null','-')
    peaks=[float(x) for x in re.findall(r'Peak level dB: ([-0-9.inf]+)',logs)]
    black=re.findall('black_start:[^\\r\\n]+',logs)
    checks=dict(size=(v['width'],v['height'])==(p['width'],p['height']),aspect=v['sample_aspect_ratio']=='1:1',
        fps=Fraction(v['avg_frame_rate'])==p['fps'],frames=int(v['nb_frames'])==m['durationFrames'],
        duration=abs(float(info['format']['duration'])-dur)<0.06,
        sync=abs(float(a['duration'])-dur)<0.06 and abs(float(a['start_time'])-float(v['start_time']))<0.04,
        black=not black,peak=bool(peaks) and max(peaks)<0,
        audible=not m['audio'] or bool(peaks) and max(peaks)>-80,decode=True)
    return dict(file=path.name,sha256=sha(path),checks=checks,black=black,peakDb=str(max(peaks,default=None)),
                seconds=info['format']['duration'],frames=v['nb_frames'],passed=all(checks.values()))
