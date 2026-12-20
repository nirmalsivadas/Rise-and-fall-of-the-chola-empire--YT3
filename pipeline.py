import argparse,traceback
from workflow import *
import exchange
import adapters

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('project',type=Path)
    sub=parser.add_subparsers(dest='cmd',required=True)
    hand=sub.add_parser('blender-brief')
    for arg in ('shot','scene','brief'):
        hand.add_argument(arg)
    shot=sub.add_parser('shot')
    shot.add_argument('id')
    shot.add_argument('--file',type=Path)
    shot.add_argument('--before')
    shot.add_argument('--remove',action='store_true')
    new=sub.add_parser('new')
    new.add_argument('topic')
    for k,v in dict(audience='general',platform='Shorts',style='illustrated',preset='shorts').items():
        new.add_argument('--'+k,default=v)
    for cmd in 'status resume render qa package validate rights'.split():
        sub.add_parser(cmd)
    for cmd in 'edit restore request'.split():
        p=sub.add_parser(cmd)
        p.add_argument('file',type=Path)
    p.add_argument('--adapter',default='manual')
    p.add_argument('--fallback')
    for cmd in 'run approve reject waive'.split():
        p=sub.add_parser(cmd)
        p.add_argument('gate',choices=list(GATES))
        if cmd!='run':
            p.add_argument('note')
    p=sub.add_parser('accept')
    p.add_argument('id')
    p.add_argument('--final',action='store_true')
    p=sub.add_parser('replace',aliases=['add'])
    p.add_argument('id')
    p.add_argument('file',type=Path)
    p.add_argument('--authorize',action='store_true')
    p.add_argument('--source',required=True)
    p.add_argument('--provider',default='local')
    p.add_argument('--ticket',type=Path)
    p.add_argument('--rights',required=True)
    p.add_argument('--scope',choices=['unknown','cleared','private'],default='unknown')
    a=parser.parse_args()
    d,c=a.project.resolve(),a.cmd
    try:
        if c=='new':
            create(d,a.topic,a.audience,a.platform,a.style,a.preset)
        elif c=='blender-brief':
            adapters.handoff(d,a.shot,a.scene,a.brief)
        elif c=='shot':
            m=load(d)
            order=m['order']
            if a.remove:
                check(not a.file and not a.before,'use --remove alone')
                order.remove(a.id)
                del m['shots'][a.id]
            else:
                check(a.file or a.before,'use --before or --file')
                if a.file:
                    m['shots'][a.id]=read(a.file)
                if a.before:
                    if a.id in order:
                        order.remove(a.id)
                    order.insert(order.index(a.before),a.id)
                elif a.id not in order:
                    order.append(a.id)
            revise(d,m,'shot '+a.id)
        elif c in ('status','resume'):
            status(d,c=='resume')
        elif c=='render':
            render(d)
        elif c in ('qa','package'):
            stage(d,'F' if c=='qa' else 'G')
        elif c=='validate':
            load(d)
        elif c=='edit':
            revise(d,read(a.file))
        elif c=='restore':
            old=read(a.file)
            validate(old)
            m=load(d)
            check(m['id']==old['id'] and old['privateTest']==m['privateTest'],'wrong project')
            old.update(revision=m['revision'],history=m['history'])
            save(d,old,'restore '+str(a.file))
        elif c=='rights':
            m=load(d)
            write(d/'reports'/'rights.json',dict(revision=m['revision'],assets=m['assets'],required=sorted(used(m))))
        elif c=='accept':
            accept(d,a.id,a.final)
        elif c in ('replace','add'):
            provider=exchange.receive(d,a.ticket,a.file) if a.ticket else a.provider
            register(d,a.id,a.file,a.source+(' '+a.ticket.name if a.ticket else ''),provider,a.rights,a.scope,a.authorize)
        elif c=='request':
            exchange.send(d,read(a.file),a.adapter,a.fallback)
        else:
            stage(d,a.gate,c,getattr(a,'note',''))
        print('OK',c)
    except Exception as exc:
        if (d/'project.json').is_file():
            with (d/'errors.log').open('a',encoding='utf8') as f:
                print(now(),c,file=f)
                traceback.print_exc(file=f)
        parser.exit(1,f'{c} stopped: {exc}. Check status and USER_GUIDE.md\n')
if __name__=='__main__':
    main()
