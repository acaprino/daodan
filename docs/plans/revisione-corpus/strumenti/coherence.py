#!/usr/bin/env python3
"""coherence.py CASE : candidates for the third pass, from comparing the files of a case with each other and with the cited lines. Each line is
a question, not an error. No line of the source is printed."""
import json,re,sys,collections
from pathlib import Path
R=Path('/home/user/daodan/examples')
def main(c):
    F=R/c; L=lambda n:json.loads((F/f'{n}.json').read_text()) if (F/f'{n}.json').exists() else {}
    g,s,k,e,src=L('graph'),L('system'),L('commands'),L('expected'),L('source'); co=Path(f'/home/user/daodan-cases/{c}-{src["commit"][:8]}-git'); O=collections.OrderedDict()
    cache={}
    def line(at):
        p,_,n=str(at).rpartition(':'); n=n.split('-')[0]
        if not n.isdigit(): return None
        if p not in cache:
            try: cache[p]=(co/p).read_text(errors='replace').split('\n')
            except OSError: cache[p]=[]
        return cache[p][int(n)-1] if 0<int(n)<=len(cache[p]) else None
    add=lambda t,x:O.setdefault(t,[]).append(x)
    root={m['name']:m['root'] for m in g['modules']}; un={u['name']:u['root'] for u in e['units']}
    D=('dependency','project-reference','dev-dependency','build-dependency')
    for u in e['units']:
        S={root.get(x['to'],x['to']) for x in g['module_edges'] if x['kind'] in D and root.get(x['from'])==u['root']}&set(un.values()); d={un.get(a,a) for a in u.get('depends_on') or []}
        if S-d: add('expected.json units: depends_on lacks units that graph.json has as declared dependencies of the same module',f"{u['name']}: {sorted(S-d)}")
        if d-S: add('expected.json units: depends_on names units with no dependency edge in graph.json',f"{u['name']}: {sorted(d-S)}")
    for x in k['commands']:
        if '${{' in x['argv'] : add('commands: a GitHub expression split into several arguments',x.get('declared_in'))
    for v in k['environment']:
        ats=[y.get('at') for y in v.get('set_in') or []]; tpl={y.get('at') for y in v.get('set_in') or [] if y.get('where') in('template','docs')}
        if v.get('default_in') and v['default_in'] in ats: add('environment: default_in repeats a line that sets the variable (null unless the reader falls back on it)',f"{v['name']} {v['default_in']}")
        if v.get('read_in') in ats: add('environment: read_in is the line that sets the variable, not one that reads it (right only when the reader is an action or image with no line of its own)',f"{v['name']} {v['read_in']}")
        for a in ats:
            t=line(a)
            if t is None: continue
            if a not in tpl and re.match(r'\s*(#|//|;)',t): add('environment: set_in cites a commented line',f"{v['name']} {a}")
            if v['name'] not in t: add('environment: set_in cites a line without the name of the variable (GH_TOKEN and GITHUB_TOKEN mixed?)',f"{v['name']} {a}")
        t=line(v.get('read_in'))
        if t is not None and re.match(r'\s*(#(?!\{)|//|\*|/\*)',t): add('environment: read_in cites a comment',f"{v['name']} {v['read_in']}")
    env={v['name'] for v in k['environment']}; cfg={str(x.get('key')) for x in g['config'] if isinstance(x,dict)}
    isenv=lambda n:re.fullmatch(r'[A-Z][A-Z0-9_]{2,}',n)
    if m:=sorted(n for n in cfg-env if isenv(n)): add('keys of graph.json config that look like variables and are not in commands.json environment',', '.join(m))
    if m:=sorted(env-cfg): add('variables of commands.json environment without an entry in graph.json config (a gap must say it when the list is a selection)',f"{len(m)} of {len(env)}: {', '.join(m[:40])}{' ...' if len(m)>40 else ''}")
    used=collections.defaultdict(set)
    for p in co.glob('.github/workflows/*.y*ml'):
        for i,t in enumerate(p.read_text(errors='replace').split('\n'),1):
            for n in re.findall(r'\$\{?((?:GITHUB|RUNNER)_[A-Z_]+)',t): used[n].add(f'{p.relative_to(co)}:{i}')
    for n in used:
        if n not in env: add('variables of the runner read by workflow steps, absent from environment',f'{n} {sorted(used[n])[0]}')
    N={n['name']:n for n in s['nodes']}; kids=collections.defaultdict(list); [kids[n.get('inside')].append(n['name']) for n in s['nodes'] if n.get('inside')]
    def mem(n,d=0):
        x=N.get(n)
        if not x or d>6: return []
        return [str(m) for m in x.get('members') or []]+[p['at'].rpartition(':')[0] for p in x.get('proof') or [] if p.get('at')]+[y for q in kids[n] for y in mem(q,d+1)]
    for f in s['flows']:
        for a in f['arrows']:
            p=a['cite'].rpartition(':')[0]; M=[re.split(r'::|:\d',m)[0].rstrip('/') for m in mem(a['from'])+mem(a['to'])]
            if M and not any(p==m or m in('','.') or p.startswith(m+'/') or m.endswith(p) for m in M): add('flows: the cited file belongs to neither end of the arrow (wrong end, skipped step, or members to complete)',f"{f['name']}: {a['from']} -> {a['to']} {a['cite']}")
            t=line(a['cite'])
            if t is not None and re.match(r'\s*(import |from .* import|using |use |#include|export (async )?function |export default function |(async )?function |(pub )?(async )?fn |func |(async )?def |class |public class |package )',t): add('flows: the arrow cites an import or a declaration, not the interaction',f"{f['name']}: {a['from']} -> {a['to']} {a['cite']}")
    ext={}
    for x in g['externals']: ext[x.get('name') or x.get('registry')]={re.split(r'::|:\d',u)[0] for u in (x.get('used_by') or [])+(x.get('declared_in') or [])}
    for x in g['external_calls']:
        p=re.split(r'::|:\d',str(x.get('caller')))[0]
        if x.get('to') in ext and p not in ext[x['to']]: add('external_calls whose file is not among used_by of its external',f"{x['to']} {x.get('caller')}")
    flows={f['name'] for f in s['flows']}
    for l in k['logins']:
        if m:=[n for n in l.get('needed_for') or [] if n not in flows]: add('logins: needed_for names no flow of system.json',f"{l.get('at')}: {m}")
        x=l.get('external')
        if x: 
            if m:=[f['name'] for f in s['flows'] if any(x in(a['from'],a['to']) for a in f['arrows']) and f['name'] not in (l.get('needed_for') or [])]: add('logins: flows that use the external behind the login and are not in needed_for',f"{x} {l.get('at')}: {m}")
    st=' '.join(g['stores']).lower()
    if not g['stores'] and not any('stor' in json.dumps(x).lower() for x in g['gaps']): add('stores: empty with no gap that says it','graph.json stores')
    for n,v in g['stores'].items():
        if not v.get('reads') or not v.get('writes'): add('stores without a reader or a writer',f"{n}: {'no reads' if not v.get('reads') else ''} {'no writes' if not v.get('writes') else ''}")
    for n in s['nodes']:
        if n['type'] in('file','database','cache','archivio') and n.get('position')=='internal' and n['name'].lower().split()[0] not in st: add('storage nodes of system.json with no store of a like name in graph.json',n['name'])
    W=re.compile(r'\b(every|all|only|any|always|never|each|no other|nothing|none|same)\b',re.I)
    for f,o in(('graph',g),('system',s),('commands',k),('secrets',L('secrets'))):
        for i,x in enumerate(o.get('gaps') or []):
            t=json.dumps(x) if isinstance(x,dict) else x
            if W.search(t): add('gaps with an absolute claim: run the search again and check it name by name',f'{f} gaps[{i}]')
    m=[n['name'] for n in s['nodes'] if W.search(n.get('what') or '')]
    if m: add('nodes whose text has an absolute word: look for the exception',f"{len(m)}: {', '.join(m[:60])}")
    kinds=collections.Counter(x['kind'] for x in k['commands']); gt=json.dumps(k['gaps']).lower()
    if not kinds['deploys'] and not re.search(r'deploy|publi|release|store|hosting',gt): add('no deploys command and no gap that says so','add one gap (outside_repository when something shows that a publication exists elsewhere, else not_established) with what was searched')
    if not any(x['kind']=='debug' and x['source']!='proposal' for x in k['commands']) and 'no_debug' not in gt: add('no declared debug command and no gap of class no_debug','add the gap with the places searched')
    for x in k['commands']:
        if x['source']=='proposal': add('proposals: is there really no declaration or convention? does it rest on something cited?',f"{x['kind']} {' '.join(x['argv'])[:90]} ({x.get('declared_in')})")
    touched={a[y] for f in s['flows'] for a in f['arrows'] for y in('from','to')}
    m=[n['name'] for n in s['nodes'] if n.get('position')=='external' and n['name'] not in touched]
    if m: add('external nodes that no flow touches',', '.join(m))
    m=[n['name'] for n in s['nodes'] if n.get('position')!='external' and n['name'] not in touched and not kids[n['name']]]
    if m: add('internal nodes that no flow touches',f"{len(m)}: {', '.join(m[:60])}")
    print(f'# {c}: {sum(map(len,O.values()))} candidates'); 
    for t,v in O.items():
        print(f'\n## {t} ({len(v)})'); [print('-',x) for x in v[:80]]
        if len(v)>80: print(f'- ... {len(v)-80} more, of the same sort: run the script\'s check in your own copy to see them')
if __name__=='__main__': main(sys.argv[1])
