#!/usr/bin/env python3
"""close.py [--loop MINUTES] : for each case whose cross review is over, run the official checks (writing the .daodan), look for secret values,
update docs/plans/revisione-corpus.md, commit that case alone and push it to the working branch and to `review`."""
import json,glob,subprocess,sys,time,datetime,os
from zoneinfo import ZoneInfo
R='/home/user/review'; D='/home/user/daodan'; sys.path.insert(0,R)
import check,diff,metrics,leaks
SUB='/root/.claude/projects/*/*/subagents/workflows'
MD='docs/plans/revisione-corpus.md'; WORK='claude/project-thread-mgr9zp'; STATE=f'{R}/closed.json'
CROSS={'S':['all'],'M':['all'],'L':['map','commands']}
FIRST={'S':['all'],'M':['map','commands'],'L':['graph','flows','commands']}
now=lambda:datetime.datetime.now(ZoneInfo('Europe/Rome'))
def git(*a,ok=True):
    for i in range(6):
        r=subprocess.run(['git','-C',D,*a],capture_output=True,text=True)
        if r.returncode==0 or not ok: return r
        if 'lock' in r.stderr or a[0]=='push': time.sleep(4*2**i); continue
        break
    raise RuntimeError(f'git {a[0]}: {r.stderr[-400:]}')
def tiers():
    t={c:k for f in glob.glob(f'{R}/batch*.json') for c,k in json.load(open(f))['cases']}
    for c in ('tqdm','gh-dash','robot-shop','eshop-support','umami'): t[c]='M'
    t['karakeep']='L'; return t
def progress():
    """label -> 'running' | result dict, from the journals; a later start of the same label wins."""
    lab,res,out={},{},json.load(open(f'{R}/progress-seed.json')) if os.path.exists(f'{R}/progress-seed.json') else {}
    for f in sorted(glob.glob(f'{SUB}/*/journal.jsonl'),key=os.path.getmtime):
        for l in open(f):
            try: d=json.loads(l)
            except ValueError: continue  # line being written
            if d['type']=='started' and 'label' in d: lab[d['agentId']]=d['label']; out[d['label']]='running'
            elif d['type']=='result' and d['agentId'] in lab: out[lab[d['agentId']]]=d.get('result') or None
    return out
def ready(c,k,p):
    done=lambda r:isinstance(r,dict) and r.get('done')
    return all(done(p.get(f'{c}:cross-{x}')) for x in CROSS[k]) and all(p.get(f'{c}:{x}')!='running' for x in FIRST[k])
FOCUS={'S':['all'],'M':['all'],'L':['map','registers']}
def third(c,k,p):  # the third pass of a closed case is over
    r=[p.get(f'{c}:focus-{x}') for x in FOCUS[k]]
    return all(isinstance(x,dict) and x.get('done') for x in r)
def table(state,p,t):
    names=sorted(x for x in os.listdir(f'{D}/examples') if os.path.exists(f'{D}/examples/{x}/graph.json'))
    before=json.load(open(f'{R}/before.json')); run=[c for c in names if c not in state and any(l.split(':')[0]==c for l in p)]
    todo=[c for c in names if c not in state and c not in run]; L=lambda c:f'[{c}](../../examples/{c}/)'
    s=lambda k:sum(state[c][k] for c in state); lac=lambda m:m['graph_gaps']+m['system_gaps']+m['command_gaps']
    o=['# Roadmap della revisione del corpus','',
     '[← Roadmap di Daodan](../roadmap.md) · [Corpus di riferimento](../reference/reference-corpus.md) · [Elenco dei casi](../real-cases/README.md)','',
     f'Revisione dei {len(names)} progetti di [`examples/`](../../examples/), ricostruiti dai sorgenti originali al commit di `source.json`.',
     'Un progetto è chiuso quando un secondo revisore ha ricontrollato il primo passaggio, il file `.daodan` è rigenerato, i quattro',
     'livelli di verifica passano e nessun valore di segreto compare nei file. Chiuso non vuol dire completo al 100%:',
     'ciò che resta non accertato è tra le lacune del progetto.','',
     f'**Chiusi {len(state)} di {len(names)}** · in corso {len(run)} · da iniziare {len(todo)} · terzo passaggio fatto su {sum(bool(x.get("focus")) for x in state.values())} · aggiornato il {now():%d/%m/%Y alle %H:%M}, ora italiana','',
     'Per riprendere il lavoro in un’altra sessione: [guida](revisione-corpus/RIPRENDI.md).','',
     'Dopo la chiusura ogni progetto riceve un terzo passaggio, sui punti deboli che una verifica a campione ha trovato: archivi, flussi, lacune e variabili.','',
     '## Chiusi','',f'In tutto {s("added")} voci aggiunte, {s("corrected")} corrette e {s("removed")} rimosse. Una voce sostituita con una più precisa conta',
     'come una rimossa e una aggiunta. Le coppie di numeri sono prima → dopo. Le lacune possono aumentare: una mancanza prima taciuta ora è dichiarata.','',
     '| Progetto | Aggiunte | Corrette | Rimosse | Flussi | Comandi | Deploy | Lacune | Chiuso |','|---|--:|--:|--:|--:|--:|--:|--:|---|']
    for c in sorted(state,key=lambda c:(state[c]['at'],c),reverse=True):
        a,b=before[c],state[c]['m']; q=lambda k:f'{a[k]} → {b[k]}'
        o.append(f'| {L(c)} | {state[c]["added"]} | {state[c]["corrected"]} | {state[c]["removed"]} | {q("flows")} | {q("commands")} | {q("deploys")} | {lac(a)} → {lac(b)} | {state[c]["at"][8:10]}/{state[c]["at"][5:7]} {state[c]["at"][11:16]} |')
    o+=['','## In corso','',', '.join(map(L,run)) or 'Nessuno.','','## Da iniziare','',', '.join(map(L,todo)) or 'Nessuno.','']
    open(f'{D}/{MD}','w').write('\n'.join(o))
def close(c,state,p,t,f=False):
    o=check.run(c,True); bad=[f'[{k}] {x}' for k,v in o.items() for x in v]; bad+=[f'[secret] {x}' for x in leaks.leaks(c)]
    if bad: return bad
    a,b=[{f:diff.L(f'{r}/{c}/{f}.json') for f in('graph','system','commands','secrets','expected')} for r in (f'{R}/baseline-examples',f'{D}/examples')]
    n=diff.diff(a,b).values(); state[c]={'at':now().isoformat(timespec='minutes'),'m':metrics.one(f'{D}/examples/{c}'),'focus':f,**{k:sum(len(v[k]) for v in n) for k in('added','corrected','removed')}}
    table(state,p,t); git('add','--',f'examples/{c}',MD)
    if git('diff','--cached','--quiet','--',f'examples/{c}',MD,ok=False).returncode:
        git('commit','-q','-m',f'{"Third pass on" if f else "Review"} the reference of {c}{"" if f else " from its sources"}\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: '+open(f'{R}/session-url.txt').read().strip(),'--',f'examples/{c}',MD)
    json.dump(state,open(STATE,'w'),ensure_ascii=False,indent=1); return []
def push():
    git('push','-q','origin',f'HEAD:refs/heads/{WORK}'); git('push','-q','origin','HEAD:refs/heads/review')
def once(problems):
    state=json.load(open(STATE)) if os.path.exists(STATE) else {}; t=tiers(); p=progress(); n=0
    for c,k in t.items():
        f=c in state
        if (f and (state[c].get('focus') or not third(c,k,p))) or (not f and not ready(c,k,p)): continue
        old=state.get(c)
        try: bad=close(c,state,p,t,f)
        except Exception as e: state.pop(c,None); old and state.update({c:old}); bad=[repr(e)]
        if bad:
            if OLD.get(c)!=bad: print(now().strftime('%H:%M'),c,'NOT CLOSED',*bad[:6],sep='\n   ',flush=True)
            problems[c]=bad; continue
        problems.pop(c,None); n+=1; print(now().strftime('%H:%M'),c,'third pass closed' if f else 'closed',flush=True); push()
    json.dump(problems,open(f'{R}/not-closed.json','w'),ensure_ascii=False,indent=1); return n
NC=f'{R}/not-closed.json'; OLD=json.load(open(NC)) if os.path.exists(NC) else {}
if __name__=='__main__':
    once({})
