"""Refresh a preliminary cut only. Run from the Chola project directory."""
import subprocess, sys, json, zipfile, hashlib, csv
from pathlib import Path
from datetime import datetime,timezone

src=Path('production/assembly01')
reports=Path('reports/assembly01')
review=Path('reviews/assembly01')
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate_index():
    text=(review/'Review.html').read_text(encoding='utf-8')
    items=json.loads(text.split('const data=',1)[1].split(';\nconst el=',1)[0])
    meta=load(review/'assembly.json')
    qa=load(reports/'inspection.json')
    assert sha(Path(meta['output']))==qa['movie_sha256']
    assert len(items)==len(meta['cache'])==63
    with (reports/'Missing_illustrations.csv').open(encoding='utf-8-sig') as fh:
        pending=list(csv.DictReader(fh))
    assert [r['shot'] for r in pending]==[r['shot'] for r in items if r['on_screen']=='Placeholder']
    for i,item in enumerate(items,1):
        shot=meta['shots'][f'{i:03d}']
        assert item['shot']==shot['sid'] and item['first_frame']==shot['start']
        assert item['frames']+item['first_frame']==shot['end'] and item['on_screen']==shot['kind']
        if shot['kind']=='Placeholder':
            assert not item['file_used'] and Path(item['brief']).read_text(encoding='utf-8-sig').strip()==item['prompt']
        else:
            assert sha(Path(item['file_used']))==shot['source_hash']
    print('Checked review data and MP4.',len(pending),'pending illustrations.',meta['cache_hits'],'reused clips.')
def refresh():
    if not __debug__:raise SystemExit('Run Python with checks enabled.')
    previous=load(review/'assembly.json')
    tag=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    snapshot=Path('checkpoints')/('review_'+previous['key'][:8]+'_'+tag+'.zip')
    with zipfile.ZipFile(snapshot,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for folder in [reports,review]:
            for p in sorted(folder.glob('*')):
                if p.is_file():z.write(p,p.as_posix())
    with zipfile.ZipFile(snapshot) as z:assert z.testzip() is None
    print('Saved prior review records',snapshot,flush=True)
    for file in ('cut.py','verify.py','reports.py'):
        subprocess.run([sys.executable,str(src/file)],check=True)
    validate_index()
    now=load(review/'assembly.json')
    print('Changed clip keys',[f'CH{k}' for k,p in previous['cache'].items() if now['cache'][k]!=p])
    print(now['output'])
if __name__=='__main__':
    if sys.argv[1:]==['--check']:validate_index()
    elif not sys.argv[1:]:refresh()
    else:raise SystemExit('Run refresh.py or refresh.py --check')
