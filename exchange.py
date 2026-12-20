from model import *
import media
PROVIDERS={'manual':lambda d,payload:write(d/'requests'/(digest(payload)+'.json'),payload)}
def send(d,r,adapter='manual',fallback=None):
    Draft202012Validator(request).validate(r)
    m=load(d)
    for i in r['references']:
        a=m['assets'][i]
        check(a['state']!='draft' and sha(d/a['file'])==a['sha256'],'unreviewed reference')
    p=m['profile']
    check(all(p[k]==r[k] for k in ('width','height','fps')),'request must match profile')
    if adapter not in PROVIDERS:
        print('Unavailable adapter',adapter)
        check(fallback in PROVIDERS,'no approved fallback')
        adapter=fallback
        print('Using explicit fallback',adapter)
    PROVIDERS[adapter](d,dict(request=r,project=m['id'],references={i:m['assets'][i]['sha256'] for i in r['references']}))
def receive(d,ticket,path):
    from fractions import Fraction
    job=read(ticket)
    m=load(d)
    check(job['project']==m['id'] and digest(job)==ticket.stem,'request mismatch')
    r=job['request']
    check(all(m['assets'][i]['sha256']==h for i,h in job['references'].items()),'reference changed')
    v=media.stream(media.probe(path),'video')
    check(all(v[k]==r[k]==m['profile'][k] for k in ('width','height')),'incorrect resolution')
    if r['kind']=='video':
        check(Fraction(v['avg_frame_rate'])==r['fps'] and int(v['nb_frames'])==r['frames'],'incorrect timing')
    else:
        check(v['codec_name'] in ('png','mjpeg','webp') and v.get('nb_frames','1')=='1','need still')
    return r['provider']
