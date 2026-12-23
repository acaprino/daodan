"""leakctx.py CASE...: each place found by leaks.py in its context, the value replaced by its shape, and whether the baseline had it."""
import re,sys,json
from pathlib import Path
import leaks
for c in sys.argv[1:]:
    F=leaks.R/c; B=Path('/home/user/review/baseline-examples')/c; seen=set()
    src=json.loads((F/'source.json').read_text()); co=Path(f'/home/user/daodan-cases/{c}-{src["commit"][:8]}-git')
    for r in leaks.leaks(c):
        name,at,key=re.match(r'(\S+): a \d+-character value of (.+) \((.*)\)$',r).groups(); p,_,n=at.rpartition(':')
        l=(co/p).read_text(errors='replace').split('\n')[int(n.split('-')[0])-1]; x=(F/name).read_text()
        for t in leaks.values(l,key):
            if (name,t) in seen or t not in x: continue
            seen.add((name,t)); b=(B/name).read_text().count(t) if (B/name).exists() else 0
            sh=re.sub('[a-z]','a',re.sub('[A-Z]','A',re.sub('[0-9]','9',t)))
            for m in list(re.finditer(re.escape(t),x))[:3]: print(c,at,key,f'baseline x{b}','\n    ',repr(x[max(0,m.start()-90):m.start()]),f'<{sh}>',repr(x[m.end():m.end()+30]))
