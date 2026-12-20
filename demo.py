"""Private integration fixture. Decisions simulate reviewers only on this test project."""
from workflow import *
import sys
ref=ROOT.parent/'The Rise of Magadha Why Did One Kingdom Win'
v3=ref/'previews'/'production_build_v3'
def setup(d):
    create(d,'Magadha opening - private regression','history viewers','Shorts','illustrated','test',True)
    paths={f'art{i}':v3/f'shot_0{i}'/f'shot_0{i}.png' for i in range(1,4)}
    paths['voice']=next((ref/'audio').glob('*.mp3'))
    before={p:sha(p) for p in paths.values()}
    for name,p in paths.items():
        register(d,name,p,str(p.relative_to(ref)),'Magadha reference','user-provided test only, no release clearance','private')
        accept(d,name)
    m=load(d)
    m['sources']['s1']=dict(title='Magadha caption track',url='previews/production_build_v3/captions_v3.srt')
    m['claims']['opening']=dict(text='The opening contrasts competing kingdoms',checked=True,
        uncertainty='Transcript observation only. Historical claims require independent verification.',
        citations=[dict(source='s1',locator='cues 1–3')])
    cues=(v3/'captions_v3.srt').read_text(encoding='utf-8-sig').split('\n\n')
    for i,frames in enumerate([150,144,118],1):
        k=f'scene{i}'
        m['order'].append(k)
        m['shots'][k]=dict(frames=frames,asset=f'art{i}',layers=[],caption=' '.join(cues[i-1].splitlines()[2:]),
            board=['Introduce the region','Identify rivals','Pivot to the winner'][i-1],motion='push',transition='cut',trim=0,engine='local')
    script=' '.join(x['caption'] for x in m['shots'].values())
    m['editorial']=dict(hook='Who prevailed?',structure='Context, rivals, turn',script=script,narration=script)
    m['audio']['lead']=dict(role='voice',asset='voice',anchor='scene1',offset=0,trim=0,gain=0.65)
    m['publishing'].update(title='Magadha opening test',description='Private QA excerpt only',tags=['history'],
        thumbnail='Map and competing kingdoms',disclosure='yes',audience='internal',review='Simulation only. Rights outstanding.')
    revise(d,m)
    assert all(sha(p)==h for p,h in before.items())
def simulate(d,gates):
    assert load(d)['privateTest']
    for g in gates:
        stage(d,g,'approve','TEST simulation only. No human clearance.')
if __name__=='__main__':
    d=Path(sys.argv[1] if len(sys.argv)>1 else 'examples/magadha').resolve()
    setup(d)
    simulate(d,'ABCDE')
    render(d)
    simulate(d,'FG')
    status(d)
