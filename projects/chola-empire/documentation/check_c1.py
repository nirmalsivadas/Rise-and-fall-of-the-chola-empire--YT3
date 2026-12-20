from pathlib import Path as P
import re,sys,csv,zipfile,json,hashlib
sys.path.insert(0,str(P('../..').resolve()))
import workflow as w,model,media
d=P('.');m=model.load(d);old=model.read(P('checkpoints/000004.json'))
def get(f):return P(f).read_text(encoding='utf-8-sig')
def rows(f):return list(csv.DictReader(get('development/'+f+'.csv').splitlines()))
r=rows('SHOT_MANIFEST');q=rows('ASSET_QUEUE');ns=rows('timing')
for g in 'ABC':w.STAGES[g](d,m)
for field in ('assets','decisions','sources','claims','profile'):assert old[field]==m[field]
for field in ('script','narration'):assert m['editorial'][field]==old['editorial'][field]
with zipfile.ZipFile('reviews/Gate-A.zip') as z:
 for f in ('development/NARRATION.txt','development/SPOKEN.txt','development/timing.csv','development/segments.txt',m['assets']['narration']['file']):
  assert P(f).read_bytes()==z.read(f),f
assert model.sha(P(m['assets']['narration']['file']))==m['assets']['narration']['sha256']
assert m['audio']==dict(lead=dict(role='voice',asset='narration',anchor='CH001',offset=0,trim=0,gain=1))
assert len(r)==len(q)==len(m['order'])==len(set(x['asset'] for x in q))==63
assert set(x['chapter'] for x in r)=={f'K{i:02}' for i in range(1,8)}
assert len(ns)==37 and set(x['segment'] for x in r)==set(x['id'] for x in ns)
assert sum(x['asset'].startswith('ART') for x in q)==48
assert sum(x['asset'].startswith('MAP') for x in q)==15
assert set(m['claims'])==set(' '.join(x['claims'] for x in r).split())
assert m['durationFrames']==8068 and abs(float(ns[-1]['out_exclusive_s'])-8068/30)<1/60
for i,((sid,x,s),a,b) in enumerate(zip(media.spans(m),r,q),1):
 assert sid==a['shot']==b['shot']==f'CH{i:03}'
 assert s==int(a['start']) and s+x['frames']==int(a['end_exclusive']) and x['frames']==int(a['frames'])>0
 assert a['cue']==x['caption'] and a['asset']==b['asset']==x['asset'] and not x['layers']
 assert a['check']==b['restriction'] and a['composition']==b['brief'] and a['type']==b['provider']
 assert a['claims']==b['claims'] and b['reference'] and a['composition'] in x['board']
 assert a['camera'].startswith('Centred')==(x['motion']=='push') and a['entry'].startswith('Fade')==(x['transition']=='fade')
 assert get('development/STORYBOARD.md').count('### '+sid+' ·')==1
for seg in ns:
 g=[a for a in r if a['segment']==seg['id']]
 assert g[0]['start']==seg['frame_in'] and g[-1]['end_exclusive']==seg['frame_out_exclusive']
 assert ' '.join(a['cue'] for a in g)==re.sub(r'\[.*?\] |# ','',seg['verbatim'])
assert ' '.join(x['cue'] for x in r)==m['editorial']['narration']
assert w.current(d,m,'A')=='pending' and not m['decisions']
try:w.require(d,m,'C')
except ValueError as e:assert 'blocked by A' in str(e)
else:raise AssertionError
print('PASS',m['revision'],w.key(m,'C'))
