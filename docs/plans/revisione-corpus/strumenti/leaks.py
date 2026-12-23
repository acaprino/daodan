#!/usr/bin/env python3
"""leaks.py CASE... : is the value of a real secret of the checkout written in a file of the case? Prints places only, never a value.
A value with a digit or a symbol is searched anywhere; a plain word only right after its key."""
import json,re,sys
from pathlib import Path
R=Path('/home/user/daodan/examples')
SEP=r'''[\s"'`:=>,(\[]*'''
def values(line,key):  # one line of any configuration or code language: no one grammar to read it with
    i=line.find(key); tail=line[i+len(key):] if i>=0 else line
    v=set(re.findall(r'://[^:/@\s]*:([^@\s"\']+)@',tail))
    if not v:
        tail=re.sub(r'\$\{\w+:?-','',tail); m=re.match(SEP+r'''([^\s"'`,;)}\]<>\\]{4,})''',tail)
        if m: v={m[1]}
    v={x.rstrip(':.=') for x in v}
    return {x for x in v if len(x)>=4 and x.lower() not in ('password','bearer','token','secret','test','null','none','true','false') and not re.fullmatch(r'\$.*|[A-Z][A-Z0-9_]+|/.*|(process|os|env|config|settings|self|this)\b.*',x) and '${' not in x and '{{' not in x}
def leaks(case):
    F=R/case; src=json.loads((F/'source.json').read_text()); co=Path(f'/home/user/daodan-cases/{case}-{src["commit"][:8]}-git'); out=[]
    texts={p.name:p.read_text() for p in F.glob('*.json')}
    for s in json.loads((F/'secrets.json').read_text())['secrets']:
        if s['label'] not in('chosen_secret','provider_token'): continue
        path,_,line=s['at'].rpartition(':')
        try: l=(co/path).read_text(errors='replace').split('\n')[int(line.split('-')[0])-1]
        except OSError: continue
        for t in values(l,s['key']):
            strong=len(t)>=6 and re.search(r'\d|[^A-Za-z0-9_.\-/:@]',t); q=re.escape(t)
            pat=re.compile(rf'(?<![A-Za-z0-9]){q}(?![A-Za-z0-9])' if strong else rf'{re.escape(s["key"])}\W{{1,4}}{q}(?![A-Za-z0-9])')
            for name,x in texts.items():
                if pat.search(x): out.append(f'{name}: a {len(t)}-character value of {s["at"]} ({s["key"]})')
    ok=[l.split('|')[1] for l in open('/home/user/review/leak-reviewed.txt') if l.startswith(case+'|')]
    return sorted({o for o in out if not any(f' of {a} (' in o for a in ok)})
if __name__=='__main__':
    for c in sys.argv[1:]:
        r=leaks(c); print(c,len(r)); [print('  ',x) for x in r[:12]]
