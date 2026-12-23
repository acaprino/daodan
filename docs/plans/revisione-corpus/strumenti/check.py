#!/usr/bin/env python3
"""check.py CASE [--no-write]: every official check of a corpus case, with the files read from the local checkout at its commit.
Uses only the repository's own tools; the L3/L4 fetcher reads git objects instead of GitHub's GraphQL (not reachable here)."""
import sys,json,subprocess,os,contextlib,io
R='/home/user/daodan'; sys.path[:0]=[f'{R}/tests/references',R,f'{R}/daodan/core']
from pathlib import Path
import verify_corpus as V, real_references as RR, reference, project_files as PF
from daodan.core import tree_scope
class Git:
    def __init__(s,d): s.d=str(d)
    def g(s,*a): return subprocess.run([reference._git_bin(),*tree_scope.GIT_OPTIONS,'-C',s.d,*a],check=True,capture_output=True).stdout
    def tree(s,repo,commit,**k):
        b,t=set(),set()
        for l in s.g('ls-tree','-r','-t','-z',commit).decode('utf-8','replace').split('\0'):
            if l:
                m,p=l.split('\t',1); ty=m.split()[1]
                (b if ty=='blob' else t if ty=='tree' else set()).add(p)
        return b,t,s.g('show','-s','--format=%cI',commit).decode().strip()
    def blobs(s,repo,commit,paths): return {p:((x:=s.g('cat-file','blob',f'{commit}:{p}')).decode('utf-8','replace'),None) for p in paths}
    def raw_blob(s,repo,commit,path): return s.g('cat-file','blob',f'{commit}:{path}').decode('utf-8','replace')
def run(case,write=True):
    F=Path(R)/'examples'/case; src=json.loads((F/'source.json').read_text()); co=Path(f'/home/user/daodan-cases/{case}-{src["commit"][:8]}-git')
    out={}
    out['map']=reference.check(json.loads((F/'system.json').read_text()),co)['problems']
    out['refs']=RR.shape(case)+RR.commands_shape(case)+RR.secrets_shape(case)+RR.cited(case,co)+RR.commands_cited(case,co)+RR.secrets_cited(case,co)
    flows={f['name'] for f in json.loads((F/'system.json').read_text())['flows']}; cj=json.loads((F/'commands.json').read_text())
    # needed_for of a login may name a flow, a command or say it in words: only a name that was a flow of the baseline and is gone is an error
    old=Path('/home/user/review/baseline-examples')/case/'system.json'; was={f['name'] for f in json.loads(old.read_text())['flows']} if old.exists() else set()
    out['coherence']=[f"login {i}: needed_for {n!r} names a flow that is no longer in system.json" for i,l in enumerate(cj['logins']) for n in l.get('needed_for') or [] if n in was-flows]
    if not (F/'secrets.json').exists(): out['coherence'].append('secrets.json is missing')
    g=Git(co); b,t,at=g.tree('',src['commit'])
    fx=RR.FIXTURES
    if not write and not out['map'] and not out['refs']:  # same generation and checks on a private temporary copy
        import tempfile,shutil
        fx=Path(tempfile.mkdtemp(prefix=f'check-{case}-')); shutil.copytree(F,fx/case,ignore=shutil.ignore_patterns('*.daodan'))
        try: PF.write_from_tree(case,b,at,path=fx/case/f'{case}.daodan',trees=t,strict=True)
        except Exception as e: out['generate']=[repr(e)]
    if write and not out['map'] and not out['refs']:
        try: PF.write_from_tree(case,b,at,trees=t,strict=True)
        except Exception as e: out['generate']=[repr(e)]
    fb,ft=frozenset(b),frozenset(t)
    out['L1']=V.check_l1_sqlite(case,blobs=fb,folders=ft,fixtures=fx); out['L2']=V.check_l2_coherence(case,blobs=fb,folders=ft,fixtures=fx)
    out['L3']=V.check_l3_completeness(case,b,t); out['L4']=V.check_l4_veracity(case,g)
    if fx!=RR.FIXTURES: shutil.rmtree(fx)
    return out
if __name__=='__main__':
    rc=0; w='--no-write' not in sys.argv; js={}
    for c in [a for a in sys.argv[1:] if not a.startswith('--')]:
        try: o=run(c,w)
        except Exception as e: o={'crash':[f'{type(e).__name__}: {e}']}
        js[c]=o; n=sum(map(len,o.values())); rc|=bool(n)
        print(c,'ok (map, references, generation, L1, L2, L3, L4)' if not n else f'{n} problems')
        if n and '--json' not in sys.argv:
            for k,v in o.items():
                for p in v[:40]: print(f'  [{k}] {p}')
                if len(v)>40: print(f'  [{k}] ... {len(v)-40} more')
    if '--json' in sys.argv: json.dump(js,open('/home/user/review/check-last.json','w'),ensure_ascii=False,indent=1)
    sys.exit(rc)
