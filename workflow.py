from model import *
import media

FIELDS=dict(A='topic sources claims',B='audience platform editorial',C='style order shots profile',
            D='assets audio',E='audio',F='qa',G='publishing',H='analytics')
def key(m,g):
    data={}
    for stage in GATES:
        if stage=='C':
            data['bindings']={i:m['assets'].get(i,{}).get('sha256') for x in m['shots'].values() for i in [x['asset'],*x['layers']]}
        data.update({k:m[k] for k in FIELDS[stage].split()})
        if stage=='D':
            data['assets']={i:m['assets'].get(i) for i in used(m)}
        if stage==g:
            break
    return digest(data)
def used(m):
    return {i for x in m['shots'].values() for i in [x['asset'],*x['layers']]}|{t['asset'] for t in m['audio'].values()}
def rights(d,m):
    for i in sorted(used(m)):
        a=m['assets'].get(i)
        check(a,'missing asset '+i)
        check(a['state']!='draft',i+' awaiting approval')
        check(a['scope']=='cleared' or m['privateTest'] and a['scope']=='private',i+' rights unresolved')
        check(sha(d/a['file'])==a['sha256'],i+' hash mismatch')

def research(d,m):
    check(m['claims'] and all(x['checked'] and x['citations'] for x in m['claims'].values()),'supply checked claims and citations')
def editorial(d,m):
    check(all(v.strip() for v in m['editorial'].values()),'complete editorial fields')
def visual(d,m):
    check(m['order'],'plan shots')
def production(d,m):
    media.inspect_inputs(d,m)
    check(m['editorial']['narration']=='[silent]' or any(x['role']=='voice' for x in m['audio'].values()),'missing voice track')
def inspect(d,m):
    _,out,_=media.plan(d,m)
    check(media.cached(out),'render first or repair damaged master')
    report=media.qa(out,m)
    write(d/'reports'/(out.stem+'.json'),report)
    if m['qa']!=report:
        m['qa']=report
        save(d,m,'decoded QA')
    check(report['passed'],'QA failed '+str(report['checks']))
def stamp(frame,fps):
    sec,ms=divmod(round(frame*1000/fps),1000)
    return f'{sec//3600:02}:{sec//60%60:02}:{sec%60:02},{ms:03}'
def package(d,m):
    pub=m['publishing']
    check(all(pub.values()) and pub['disclosure']!='pending','complete publishing fields and review disclosure')
    check(not m['privateTest'] or pub['visibility']=='private','test is private only')
    path=d/'packages'/key(m,'G')
    fps=m['profile']['fps']
    lines=[]
    for _,x,t in media.spans(m):
        if x['caption'].strip():
            lines.append(f"{len(lines)+1}\n{stamp(t,fps)} --> {stamp(t+x['frames'],fps)}\n{x['caption']}\n\n")
    check(lines or m['editorial']['narration']=='[silent]','captions missing')
    write(path/'publishing.json',dict(**pub,platform=m['platform'],master=m['qa'].get('sha256'),testOnly=m['privateTest']))
    (path/'captions.srt').write_text(''.join(lines),encoding='utf8')
    print(path)
def performance(d,m):
    check(all(m['analytics'].values()),'enter metrics and lessons')

STAGES=dict(zip(GATES,[research,editorial,visual,rights,production,inspect,package,performance]))
def current(d,m,g):
    a=m['decisions'].get(g,{})
    if a.get('key')!=key(m,g):
        return 'pending'
    if g=='D' and a['result']=='approved':
        try:
            rights(d,m)
        except (ValueError,OSError):
            return 'damaged'
    if g=='F' and a['result']=='approved':
        path=d/'outputs'/m['qa']['file']
        if not media.cached(path) or sha(path)!=m['qa']['sha256']:
            return 'damaged'
    return a['result']
def require(d,m,g):
    for prev in GATES[:GATES.index(g)]:
        check(current(d,m,prev) in ('approved','waived'),'blocked by '+prev)
def stage(d,g,action='run',note=''):
    m=load(d)
    require(d,m,g)
    if action in ('run','approve'):
        STAGES[g](d,m)
        write(d/'reports'/(g+'-'+key(m,g)+'.json'),dict(gate=g,validated=now(),revision=m['revision']))
    if action!='run':
        check(note.strip(),'provide reviewer and reason')
        for later in GATES[GATES.index(g)+1:]:
            m['decisions'].pop(later,None)
        m['decisions'][g]=dict(key=key(m,g),time=now(),note=note,result=action+'d' if action!='reject' else 'rejected')
        save(d,m,action+' '+g+' '+note)
    print(g,action,'OK')
def render(d):
    m=load(d)
    require(d,m,'F')
    return media.render(d,m)
def status(d,resume=False):
    m=load(d)
    print(m['topic'],m['revision'],m['durationFrames']/m['profile']['fps'],'seconds')
    for g in GATES:
        result=current(d,m,g)
        print(g,result)
        if result not in ('approved','waived'):
            if resume and result!='rejected':
                if g=='F':
                    render(d)
                stage(d,g)
                print('Awaiting review',g)
            return g
    print('Complete')
