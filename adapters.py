"""Composition root for local extensions. No project-supplied code is loaded."""
import media, exchange, workflow
from model import check, digest, write, load, sha

def handoff(d,shot,scene,brief):
    m=load(d)
    x=m['shots'][shot]
    a=m['assets'][scene]
    check(a['file'].endswith('.blend') and sha(d/a['file'])==a['sha256'],'need an intact .blend source')
    check(brief.strip(),'specify camera, lighting, materials, action, linked files and color management')
    job=dict(project=m['id'],shot=shot,source=a,brief=brief,profile=m['profile'],frames=x['frames'],
             board=x['board'],motion=x['motion'],deliverable='constant frame rate video without handles')
    path=d/'requests'/('blender-'+digest(job)+'.json')
    write(path,job)
    print(path)

# Add trusted implementations here. Version labels are part of cache keys.
# media.ENGINES['studio'] = ('studio-v1', composite)
# media.RENDERERS['editor'] = ('editor-v1', assemble)
# exchange.PROVIDERS['desk'] = export_request
# workflow.STAGES['A'] = review_sources
