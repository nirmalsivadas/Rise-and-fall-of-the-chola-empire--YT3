import json, hashlib, uuid, os, shutil
from pathlib import Path
from datetime import datetime, timezone
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
GATES = 'ABCDEFGH'
ID = '^[a-zA-Z][a-zA-Z0-9_-]{0,79}$'
s = {'type':'string'}
label = dict(s,minLength=1,pattern=r'\S')
ident = dict(s,pattern=ID)
number = {'type':'number','minimum':0}
positive = {'type':'integer','minimum':1}
boolean = {'type':'boolean'}
def obj(**fields):
    return dict(type='object',required=list(fields),properties=fields,additionalProperties=False)
def index(item):
    return dict(type='object',propertyNames=ident,additionalProperties=item)
def arr(item):
    return dict(type='array',items=item)
def choice(options):
    return dict(enum=options.split())
asset = obj(file=dict(s,pattern=r'^assets/[0-9a-f]{64}\.[a-z0-9]+$'),sha256=dict(s,pattern='^[a-f0-9]{64}$'),
            source=label,provider=label,rights=label,scope=choice('unknown private cleared'),
            state=choice('draft approved final'))
shot = obj(frames=positive,asset=ident,layers=arr(ident),caption=s,board=label,
           motion=choice('still push'),transition=choice('cut fade'),trim=number,engine=ident)
profile = obj(width=dict(positive,multipleOf=2),height=dict(positive,multipleOf=2),
              aspect=dict(s,pattern='^[1-9][0-9]*:[1-9][0-9]*$'),fps=dict(positive,maximum=120),
              renderer=ident,crf=dict(type='integer',minimum=0,maximum=51))
request = obj(kind=choice('image video'),provider=label,prompt=label,references=arr(ident),
              width=positive,height=positive,frames=positive,fps=positive,camera=label,motion=label)
schema = obj(version={'const':1},id=ident,revision={'type':'integer','minimum':0},history=arr(obj(time=label,event=label)),
    topic=label,audience=label,platform=label,privateTest=boolean,profile=profile,
    sources=index(obj(title=label,url=label)),claims=index(obj(text=label,checked=boolean,
        uncertainty=label,citations=arr(obj(source=ident,locator=label)))),
    editorial=obj(hook=s,structure=s,script=s,narration=s),style=label,
    shots=index(shot),order=dict(arr(ident),uniqueItems=True),durationFrames={'type':'integer','minimum':0},
    assets=index(asset),audio=index(obj(role=choice('voice music effect sync'),asset=ident,anchor=ident,
        offset=number,trim=number,gain=number)),
    publishing=obj(title=s,description=s,tags=arr(label),thumbnail=s,disclosure=choice('pending yes no'),
        audience=s,visibility=choice('private unlisted public'),review=s),
    analytics=obj(metrics={'type':'object'},lessons=s),
    decisions=index(obj(key=label,result=choice('approved rejected waived'),note=label,time=label)),
    qa={'type':'object'})
def check(value,message):
    if not value:
        raise ValueError(message)
def validate(m):
    err=next(Draft202012Validator(schema).iter_errors(m),None)
    if err:
        raise ValueError(err.json_path+' '+err.message[:300])
    p=m['profile']
    a,b=map(int,p['aspect'].split(':'))
    check(p['width']*b==p['height']*a,'aspect mismatch')
    check(set(m['order'])==set(m['shots']),'order must list each shot once')
    check(m['durationFrames']==sum(x['frames'] for x in m['shots'].values()),'duration mismatch')
    for track in m['audio'].values():
        check(track['anchor'] in m['shots'],'audio anchor missing')
    for c in m['claims'].values():
        for cite in c['citations']:
            check(cite['source'] in m['sources'],'missing source '+cite['source'])
    for a in m['assets'].values():
        check(Path(a['file']).stem==a['sha256'],'asset hash/path mismatch')
def now():
    return datetime.now(timezone.utc).isoformat()
def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,allow_nan=False).encode()).hexdigest()
def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(uuid.uuid4().hex+'.tmp')
    tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf8')
    os.replace(tmp,path)
def load(d):
    m=read(d/'project.json')
    validate(m)
    return m
def save(d,m,event):
    m['durationFrames']=sum(x['frames'] for x in m['shots'].values())
    m['revision']+=1
    m['history'].append(dict(time=now(),event=event))
    validate(m)
    path=d/'project.json'
    if path.exists():
        old=load(d)
        check(old['revision']==m['revision']-1 and old['id']==m['id'],'stale revision')
        write(d/'backups'/f"{old['revision']:06}.json",old)
    write(path,m)
    write(d/'checkpoints'/f"{m['revision']:06}.json",m)
def create(d,topic,audience='general',platform='Shorts',style='illustrated',preset='shorts',private=False):
    p=read(ROOT/'profiles.json')[preset]
    m=dict(version=1,id='p'+uuid.uuid4().hex,revision=0,history=[],topic=topic,audience=audience,
           platform=platform,style=style,profile=p,privateTest=private,sources={},claims={},shots={},order=[],
           editorial=dict(hook='',structure='',script='',narration=''),assets={},audio={},decisions={},qa={},
           analytics=dict(metrics={},lessons=''),publishing=dict(title='',description='',tags=[],thumbnail='',
           disclosure='pending',audience='',visibility='private',review=''))
    d.mkdir(parents=True,exist_ok=False)
    for sub in 'assets cache reports outputs requests packages'.split():
        (d/sub).mkdir()
    save(d,m,'created')
    return m
def revise(d,data,event='edit'):
    old=load(d)
    for k in 'version id revision history assets decisions qa privateTest'.split():
        check(old[k]==data[k],k+' managed by pipeline')
    save(d,data,event)
def register(d,key,path,source,provider,rights,scope='unknown',authorize=False):
    import re
    m=load(d)
    old=m['assets'].get(key)
    check(not old or old['state']=='draft' or authorize,'approved asset requires --authorize')
    ext=path.suffix.lower()
    check(re.fullmatch(r'\.[a-z0-9]+',ext),'need file extension')
    h=sha(path)
    file='assets/'+h+ext
    dest=d/file
    if not dest.exists():
        tmp=dest.with_name(uuid.uuid4().hex+'.tmp')
        shutil.copyfile(path,tmp)
        check(sha(tmp)==h,'source changed during copy')
        os.replace(tmp,dest)
    check(sha(dest)==h,'damaged asset store')
    m['assets'][key]=dict(file=file,sha256=h,source=source,provider=provider,rights=rights,scope=scope,state='draft')
    save(d,m,'import '+key)
def accept(d,key,final=False):
    m=load(d)
    a=m['assets'][key]
    check(sha(d/a['file'])==a['sha256'],'asset changed')
    a['state']='final' if final else 'approved'
    save(d,m,'review '+key)
if __name__=='__main__':
    for name,value in [('project',schema),('request',request),('shot',shot),('asset',asset)]:
        Draft202012Validator.check_schema(value)
        write(ROOT/'schemas'/(name+'.schema.json'),{'$schema':'https://json-schema.org/draft/2020-12/schema',**value})
