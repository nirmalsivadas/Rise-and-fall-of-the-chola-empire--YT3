"""Inspect a supplied original. Only --register writes an asset. No approval logic."""
from pathlib import Path
import argparse, csv, os, re, shutil, sys, uuid
from PIL import Image
sys.path.insert(0,str(Path('../..').resolve()))
import model

root=Path('.')
qfile=Path('development/ASSET_QUEUE.csv')
store=Path('production/nano/originals')
def require(ok,message):
    if not ok:
        raise SystemExit(message)

def inspect(path,shot):
    require(path.is_file(),'Supply the original image file.')
    for token in re.findall(r'(?:CH|ART)(\d{3})(?!\d)',path.stem.upper()):
        require(token==shot[2:],'Conflicting shot number in the supplied filename.')
    ext=path.suffix.lower()
    with Image.open(path) as im:
        require(im.format=={'.jpg':'JPEG','.jpeg':'JPEG','.png':'PNG','.webp':'WEBP'}.get(ext),'Unsupported file or incorrect extension.')
        require(im.width*9==im.height*16 and im.width>0,'Expected an original in 16:9 landscape format. No resizing performed.')
        require(getattr(im,'n_frames',1)==1 and im.getexif().get(274,1)==1,'Expected a single frame in its natural orientation.')
        w,h=im.size
        im.load()
        if 'A' in im.getbands() or 'transparency' in im.info:
            require(im.convert('RGBA').getchannel('A').getextrema()==(255,255),'Please review transparency before use.')
    digest=model.sha(path)
    print(shot,w,h,ext,digest)
    if w<1920:print('Below 1080p. Review detail at delivery size.')
    return digest,w,h,ext

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('shot')
    ap.add_argument('original',type=Path,nargs='?')
    group=ap.add_mutually_exclusive_group()
    group.add_argument('--register',action='store_true',help='Store the supplied original and register it as draft only.')
    group.add_argument('--sync',action='store_true',help='Mirror an existing registration into the queue.')
    args=ap.parse_args()
    m=model.load(root)
    base=model.read(Path('checkpoints/000024.json'))
    require(m['id']==base['id'] and m['shots']==base['shots'],'Unexpected project or shot changes.')
    sid=args.shot.upper()
    key=m['shots'].get(sid,{}).get('asset')
    require(key and key=='ART'+sid[2:] and re.fullmatch('CH[0-9]{3}',sid),'Only existing Chola illustration shot IDs are eligible.')
    with qfile.open(encoding='utf-8-sig',newline='') as fh:
        entries=list(csv.DictReader(fh))
    row,=[r for r in entries if r['asset']==key and r['shot']==sid]
    a=m['assets'].get(key)
    if not args.sync:
        require(args.original,'Provide the file and the shot explicitly.')
        src=args.original
        digest,w,h,ext=inspect(src,sid)
        require(all(b['sha256']!=digest for k,b in m['assets'].items() if k!=key),'Already bound to a different asset.')
        if not args.register:
            print('Inspection only. Registry state',a['state'] if a else 'absent')
            return
        require(not a or a['state']=='draft','This shot already has approved art.')
        require(row['accepted']!='Yes' and row['status']!='Approved','Protected queue entry.')
        require(not a or a['sha256']!=digest,'Already registered. Use --sync for queue reconciliation.')
        require(src.resolve().parent!=store.resolve(),'Supply a separate original outside the managed originals folder.')
        stem=sid+'_'+key+'_v'
        versions=[int(p.stem[len(stem):]) for p in store.glob(stem+'*.*') if p.stem[len(stem):].isdigit()]
        dest=store/(stem+f'{max(versions,default=0)+1:02d}'+ext)
        with src.open('rb') as inp,dest.open('xb') as out:
            shutil.copyfileobj(inp,out)
        require(model.sha(dest)==digest,'Copy has changed. Registration stopped.')
        model.register(root,key,dest,f'User-supplied original {src.name} for {sid} at {dest.as_posix()}','Google Nano Banana via user','Owner clearance pending','unknown')
        a=model.load(root)['assets'][key]
        require(a['state']=='draft' and a['sha256']==digest,'Check registry before continuing.')
    require(a and key!='ART001','No new registration available for this shot.')
    path,=[p for p in store.glob(sid+'_'+key+'_v*.*') if model.sha(p)==a['sha256'] and p.as_posix() in a['source']]
    require(model.sha(root/a['file'])==a['sha256'],'Registry mismatch.')
    with Image.open(path) as im:w,h=im.size
    ok=a['state'] in ('approved','final')
    row.update(status='Approved' if ok else 'Generated',received='Yes',accepted='Yes' if ok else 'No',
               destination=path.as_posix(),version=path.stem.split('_')[-1],sha256=a['sha256'],rights=a['rights'])
    if args.register:row['notes']+=(f' Received {path.name}, {w} × {h}.')
    previous=Path('checkpoints')/('queue_'+model.sha(qfile)[:24]+'.csv')
    if not previous.exists():
        with qfile.open('rb') as f,previous.open('xb') as dst:shutil.copyfileobj(f,dst)
    require(model.sha(previous)==model.sha(qfile),'Queue changed during update. Retry --sync.')
    tmp=qfile.with_name(uuid.uuid4().hex+'.tmp')
    with tmp.open('x',encoding='utf-8-sig',newline='') as fh:
        writer=csv.DictWriter(fh,fieldnames=list(row))
        writer.writeheader()
        writer.writerows(entries)
    os.replace(tmp,qfile)
    print(sid,key,path,a['state'])
if __name__=='__main__':main()
