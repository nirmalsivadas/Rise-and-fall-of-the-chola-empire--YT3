from pathlib import Path as P
import json,csv
def write(f,t):P(f).write_text(t,encoding='utf8')
def rows(f):return [r.split('|') for r in P('research/'+f+'.psv').read_text(encoding='utf8').splitlines()]
m=json.loads(P('project.json').read_text(encoding='utf8'))
bib='# Sources consulted\n\n19 December 2026 · Gate A · Research use only. Indexed text and catalogue excerpts were checked, without full-volume or original stone inspection. Page references use print pagination unless specified. No reproduction permissions inferred.\n'
for k,t,url,note in rows('sources'):
 m['sources'][k]=dict(title=t,url=url)
 bib+=f'\n## {k} · [{t}]({url})\n\n{note}\n'
write('research/BIBLIOGRAPHY.md',bib)
d="""# The Chola Empire
## How did a delta kingdom project power across the Bay of Bengal, and what ended in 1279?

For a general YouTube audience · 19 December 2026 · Human review pending

Evidence for royal reach changes with distance. Revenue records illuminate the Kaveri heartland. Campaign inscriptions celebrate victories further afield. Merchants left their own records in places far beyond the court’s regular administration. Read these sources separately when testing the extent of the empire.

This review spans the third century BCE to the late thirteenth century CE and the surviving material legacy. Exact borders, portraits and fleet specifications remain outside the evidence. Reopen the relevant finding if a new inscription, revised dating or proposed visual adds a stronger claim.

[Source key](BIBLIOGRAPHY.md) · [Verbatim claim register](CLAIMS.md) · [Map evidence](GEOGRAPHY.md)

"""
c='# Claim verification register\n\nCodex evidence review · 19 December 2026 · Human decision pending. N identifies the [timing map](../development/timing.csv). Each group reproduces its source passage with cues. Where a passage recurs, the heading identifies the specific claim. The last paragraph limits any additional wording or visuals.\n'
s=P('development/segments.txt').read_text(encoding='utf8').strip().split('|')
coverage=set()
for i,(ns,grade,refs,title,note) in enumerate(rows('evidence'),1):
 cid=f'C{i:02}'
 a,*b=map(int,ns.split('–'))
 end=b[0] if b else a
 coverage.update(range(a,end+1))
 passage=' '.join(s[a-1:end])
 citations=[dict(source=r[0],locator=r[2:]) for r in refs.split(',')]
 m['claims'][cid]=dict(text=title+' — '+passage,checked=True,uncertainty=grade+' · '+note,citations=citations)
 head=f'## {cid} · {title}\n\nN{ns} · {grade} · {refs.replace(",", " / ")}\n\n'
 d+=head+note+'\n\n'
 c+=head+'> '+passage+'\n\n'+note+'\n\n'
assert coverage==set(range(1,38))
write('research/HISTORICAL_DOSSIER.md',d)
write('research/CLAIMS.md',c)
write('research/gate-a-input.json',json.dumps(m,ensure_ascii=False,indent=2))
print(len(m['claims']))
