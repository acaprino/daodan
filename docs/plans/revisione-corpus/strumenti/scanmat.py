"""scanmat.py CASE... : values of any listed credential (all labels but not_secret) in the reports, surveys and audit files of the case. Places only."""
import json,sys,re,glob
from pathlib import Path
sys.path.insert(0,'/home/user/review'); import leaks
W=Path('/home/user/review'); n=0
for c in sys.argv[1:]:
    F=leaks.R/c
    if not (F/'secrets.json').exists(): print(c,'no secrets.json'); continue
    src=json.loads((F/'source.json').read_text()); co=Path(f'/home/user/daodan-cases/{c}-{src["commit"][:8]}-git')
    files=[*(W/'work'/c).glob('report-*.json'),*(W/'work'/c).glob('survey-*.md')]; T={p.name:p.read_text(errors='replace') for p in files}; seen=set()
    for s in json.loads((F/'secrets.json').read_text())['secrets']:
        if s['label'] not in('chosen_secret','provider_token'): continue
        p,_,l=s['at'].rpartition(':')
        try: line=(co/p).read_text(errors='replace').split('\n')[int(l.split('-')[0])-1]
        except (OSError,IndexError,ValueError): continue
        for t in leaks.values(line,s['key']):
            strong=len(t)>=6 and re.search(r'\d|[^A-Za-z0-9_.\-/:@]',t); q=re.escape(t)
            pat=re.compile(rf'(?<![A-Za-z0-9]){q}(?![A-Za-z0-9])' if strong else rf'{re.escape(s["key"])}\W{{1,4}}{q}(?![A-Za-z0-9])')
            for f,x in T.items():
                if pat.search(x) and (f,s['at']) not in seen: seen.add((f,s['at'])); print(c,f,f'{len(t)}-char value of {s["at"]} ({s["key"][:40]})')
