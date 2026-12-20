import zipfile,hashlib,re
from pathlib import Path as P
files=[P(f) for f in ['project.json','reviews/GATE_D_PREPARATION.md','reviews/APPROVAL_LEDGER_D1.md','reports/GATE_D_PREP_QA.md','reports/AUDIO_ALIGNMENT.md','reports/waveform.csv','reports/pauses.csv','reviews/GATE_C_REVIEW.md','reports/GATE_C_QA.md','production/PRODUCTION_LOG.md','production/nano/NANO_BANANA_PROMPTS.md','production/geo/QGIS_SPECIFICATIONS.md','production/geo/Chola_Atlas_D1.qgz','production/geo/bookmarks.json']]
for folder,pat in [('research','*.md'),('development','*.md'),('development','*.csv'),('development','*.txt'),('production/references','*.png'),('production/nano/prompts','*.txt'),('production/geo/specs','*.md')]:files+=list(P(folder).glob(pat))
out=P('reviews/Gate-D-Preparation.zip')
for f in files:
 if f.suffix=='.md':
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf8')):
   if '://' not in link and not link.endswith('/'):
    dest=(f.parent/link).resolve().relative_to(P.cwd())
    if dest not in files:print('link',f,link)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('START_HERE.md','# Chola Empire · D1\n\nExtract all files. [Open the review](reviews/GATE_D_PREPARATION.md) and use the links to individual briefs. This internal review copy excludes the audio. The project manifest is a snapshot.\n')
 for f in files:z.write(f)
 z.writestr('SHA256.txt',''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.as_posix()+'\n' for f in files))
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None and all(z.read(f.as_posix())==f.read_bytes() for f in files)
 print(out.resolve(),len(z.namelist()),out.stat().st_size)

