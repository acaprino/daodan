"""Builds the deliverables: md report per case, CSV before/after, CSV of every change, HTML report, archive of .daodan files.
Usage: build_report.py OUT_DIR  (reads before.json, after.json, diff.json, checks.json, work/*/report-*.json, audit results)"""
import csv,glob,json,os,re,sys,zipfile,collections
H='/home/user/review/'; EX='/home/user/daodan/examples/'; OUT=sys.argv[1]
J=lambda p,d=None: json.load(open(p)) if os.path.exists(p) else d
B,A,D,CK=J(H+'before.json'),J(H+'after.json'),J(H+'diff.json'),J(H+'checks.json',{})
TXT=J(H+'report-text.json',{})
clean=lambda s:str(s).replace('—',',').replace(' ,',',')
LAB={'modules':'Moduli','module_edges':'Relazioni tra moduli','externals':'Servizi e sistemi esterni','entry_points':'Punti di ingresso','routes':'Rotte','external_calls':'Chiamate verso l’esterno','stores':'Archivi di dati','config':'Chiavi di configurazione','nodes':'Nodi funzionali','flows':'Flussi','arrows':'Passi dei flussi','commands':'Comandi','tests':'di cui test','starts':'di cui avvii','builds':'di cui build','prepares':'di cui preparazioni','debug':'di cui debug','deploys':'di cui pubblicazioni e deploy','proposals':'Comandi proposti','environment':'Variabili d’ambiente','logins':'Modi di accesso','secrets':'Credenziali e segnaposto censiti','units':'Unità attese','dependencies':'Dipendenze attese','graph_gaps':'Lacune del grafo tecnico','system_gaps':'Lacune della mappa funzionale','command_gaps':'Lacune dei comandi','secret_gaps':'Lacune dei segreti'}
SEC={'graph.modules':'moduli','graph.module_edges':'relazioni tra moduli','graph.externals':'esterni','graph.entry_points':'punti di ingresso','graph.routes':'rotte','graph.external_calls':'chiamate esterne','graph.stores':'archivi','graph.config':'configurazione','graph.gaps':'lacune del grafo','system.nodes':'nodi funzionali','system.flows':'flussi','system.gaps':'lacune della mappa','commands.commands':'comandi','commands.environment':'variabili','commands.logins':'accessi','commands.gaps':'lacune dei comandi','secrets.secrets':'segreti','secrets.gaps':'lacune dei segreti','expected.units':'unità attese','expected.dependencies':'dipendenze attese'}
SHOW=['graph.modules','graph.module_edges','graph.externals','graph.stores','system.nodes','system.flows','commands.commands','commands.environment','commands.logins']
AREAS=['grafo','flussi','comandi','deploy','ambiente','segreti']
def reports(c):
    r=[J(f) for f in glob.glob(f'{H}work/{c}/report-*.json')]
    return sorted(r,key=lambda x:(x['role'].startswith('cross'),x['role']))
def level(rs):
    out={}
    for a in AREAS:
        for r in sorted(rs,key=lambda r:not r['role'].startswith('cross')):
            role=r['role']
            if ('commands' in role and a in('grafo','flussi')) or (role.endswith(('map','flows','graph')) and a not in('grafo','flussi')): continue
            m=re.match(r'(alta|medio-alta|media|bassa)',str(r['coverage'].get(a,'')).lower())
            if m: out[a]=m[1]; break
        else: out[a]='non dichiarata'
    return out
def uniq(l,k=lambda x:json.dumps(x,sort_keys=True,ensure_ascii=False)):
    s=set(); return [x for x in l if not (k(x) in s or s.add(k(x)))]
name=lambda k:clean(' · '.join(str(x) for x in k if x not in(None,'','None')))
def case(c):
    rs=reports(c); src=J(f'{EX}{c}/source.json'); ex={f:J(f'{EX}{c}/{f}.json',{}) for f in('graph','system','commands','secrets')}
    err=[{'a':clean(e['area']),'w':clean(e['was']),'i':clean(e['is']),'at':clean(e['at']),'x':e['action'],'f':clean(e['where']),'r':2 if r['role'].startswith('cross') else 1} for r in rs for e in r['errors_found']]
    gaps=[{'f':f,'c':g.get('class') or '','w':clean(g['what'] if isinstance(g,dict) else g),'y':clean(g.get('why') or g.get('searched') or '')} for f in ex for g in ex[f].get('gaps',[]) for g in [g if isinstance(g,dict) else {'what':g}]]
    d=D[c]
    return {'case':c,'repo':src['repo'],'commit':src['commit'],'why':clean(src.get('why','')),
     'before':{k:B[c].get(k) for k in LAB},'after':{k:A[c].get(k) for k in LAB},
     'flags':{'no_deploy':[B[c]['no_deploy'],A[c]['no_deploy']],'no_debug':[B[c]['no_debug'],A[c]['no_debug']],'split':[B[c]['split_flows'],A[c]['split_flows']],'svc':[B[c]['services_without_arrows'],A[c]['services_without_arrows']]},
     'chg':{k:[v['before'],v['after'],len(v['added']),len(v['corrected']),len(v['removed'])] for k,v in d.items()},
     'add':{k:[name(x) for x in d[k]['added']] for k in SHOW if d[k]['added']},'rem':{k:[name(x) for x in v['removed']] for k,v in d.items() if v['removed'] and not k.endswith('gaps')},
     'src':[clean(x) for r in rs for x in r['sources']],'nr':uniq([[clean(x['what']),clean(x['why'])] for r in rs for x in r['not_read']]),
     'err':err,'gaps':gaps,'solved':uniq([[clean(x['file']),clean(x['what']),clean(x['evidence'])] for r in rs for x in r['gaps_solved']]),
     'run':uniq([clean(x if isinstance(x,str) else x['what']+': '+x['why']) for r in rs for x in r['runtime_checks']]),
     'cov':level(rs),'covn':[clean(r['coverage'].get('note','')) for r in rs if r['role'].startswith('cross')],
     'lim':uniq([[clean(x if isinstance(x,str) else x['limit']),clean('' if isinstance(x,str) else x['example'])] for r in rs for x in r['format_limits'] if 'mask.py' not in str(x) and 'check.py' not in str(x) and 'coverage.py' not in str(x)]),
     'check':CK.get(c,'')}
cell=lambda s:str(s).replace('|','\\|').replace('\n',' ')
def md(x):
    o=[f"# {x['case']}\n",f"Sorgente: {x['repo']} al commit `{x['commit']}`\n",x['why']+'\n','## Prima e dopo\n','| Voce | Prima | Dopo |','|---|---:|---:|']
    o+=[f"| {LAB[k]} | {x['before'][k] if x['before'][k] is not None else 'assente'} | {x['after'][k]} |" for k in LAB]
    o+=['\n## Modifiche per registro\n','| Registro | Prima | Dopo | Aggiunte | Corrette | Rimosse |','|---|---:|---:|---:|---:|---:|']+[f"| {SEC[k]} | "+' | '.join(map(str,v))+' |' for k,v in x['chg'].items() if any(v)]
    o+=['\n## Copertura raggiunta\n','| Area | Livello dichiarato dal revisore |','|---|---|']+[f"| {a} | {v} |" for a,v in x['cov'].items()]+['']+[n for n in x['covn'] if n]
    o+=['\n## Sorgenti e configurazioni esaminate\n']+[f'- {s}' for s in x['src']]
    if x['nr']: o+=['\n## Non letto, con il motivo\n']+[f'- {a}: {b}' for a,b in x['nr']]
    o+=['\n## Errori della revisione precedente e correzioni\n','| Area | Azione | Diceva | Il sorgente mostra | Evidenza | Dove | Passaggio |','|---|---|---|---|---|---|---|']
    o+=[f"| {cell(e['a'])} | {e['x']} | {cell(e['w'])} | {cell(e['i'])} | `{cell(e['at'])}` | {cell(e['f'])} | {'controllo incrociato' if e['r']==2 else 'prima lettura'} |" for e in x['err']]
    for t,k in(('Informazioni aggiunte','add'),('Informazioni rimosse','rem')):
        o+=[f'\n## {t}\n']+([y for s,v in x[k].items() for y in [f'**{SEC[s]}** ({len(v)})\n']+[f'- {n}' for n in v]+['']] or ['Nessuna.'])
    if x['solved']: o+=['\n## Lacune risolte con evidenze\n']+[f'- {f}: {w}. Evidenza: {e}' for f,w,e in x['solved']]
    o+=['\n## Lacune residue e motivazioni\n']+([f"- {g['f']}{' ('+g['c']+')' if g['c'] else ''}: {g['w']}{'. Motivo: '+g['y'] if g['y'] else ''}" for g in x['gaps']] or ['Nessuna.'])
    o+=['\n## Aspetti che richiedono una verifica a runtime\n']+([f'- {r}' for r in x['run']] or ['Nessuno segnalato.'])
    if x['lim']: o+=['\n## Limiti del formato incontrati\n']+[f'- {a}'+(f' Esempio: {b}' if b else '') for a,b in x['lim']]
    o+=['\n## Controlli automatici\n',x['check'] or 'non eseguiti']
    return '\n'.join(o)+'\n'
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); X=[case(c) for c in A]
    with zipfile.ZipFile(f'{OUT}/rapporti-per-progetto.zip','w',zipfile.ZIP_DEFLATED) as z:
        for x in X: z.writestr(f"rapporti/{x['case']}.md",md(x))
    with zipfile.ZipFile(f'{OUT}/file-daodan-aggiornati.zip','w',zipfile.ZIP_DEFLATED) as z:
        for c in A: z.write(f'{EX}{c}/{c}.daodan',f'{c}/{c}.daodan')
    with open(f'{OUT}/confronto-prima-dopo.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter=';'); fl=['senza deploy','senza debug dichiarato','flussi con parti separate','servizi senza frecce']
        w.writerow(['progetto','commit']+[f'{LAB[k]} {t}' for k in LAB for t in('prima','dopo')]+[f'{k} {t}' for k in fl for t in('prima','dopo')]+['voci aggiunte','voci corrette','voci rimosse','correzioni documentate','controlli'])
        n=lambda v:{True:'sì',False:'no'}[v] if isinstance(v,bool) else len(v)
        for x in X: w.writerow([x['case'],x['commit'][:8]]+[('' if v is None else v) for k in LAB for v in(x['before'][k],x['after'][k])]+[n(v) for k in x['flags'].values() for v in k]+[sum(v[i] for v in x['chg'].values()) for i in(2,3,4)]+[len(x['err']),x['check']])
    with open(f'{OUT}/modifiche-in-dettaglio.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter=';'); w.writerow(['progetto','registro','azione','voce'])
        for c in A:
            for k,v in D[c].items():
                for t,l in(('aggiunta','added'),('corretta','corrected'),('rimossa','removed')): w.writerows([c,SEC[k],t,name(x)] for x in v[l])
    T={'n':len(X),'lab':LAB,'sec':SEC,'before':{k:sum(x['before'][k] or 0 for x in X) for k in LAB},'after':{k:sum(x['after'][k] or 0 for x in X) for k in LAB},
     'flags':{k:[sum((len(x['flags'][k][i]) if k in('svc','split') else bool(x['flags'][k][i])) for x in X) for i in(0,1)] for k in('no_deploy','no_debug','split','svc')},
     'err':len([1 for x in X for e in x['err']]),'chg':[sum(v[i] for x in X for v in x['chg'].values()) for i in(2,3,4)],'cov':{a:collections.Counter(x['cov'][a] for x in X) for a in AREAS},'text':TXT}
    esc=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/').replace('<!--','<\\!--')
    h=open(H+'report-template.html').read().replace('/*TOTALS*/',esc(T)).replace('/*INDEX*/',esc([{'c':x['case'],'f':x['flags'],'p':x['after']['proposals'],'n':len(x['err']),'g':len(x['gaps']),'cov':x['cov'],'d':[sum(v[i] for v in x['chg'].values()) for i in(2,3,4)]} for x in X]))
    h=h.replace('<!--CASES-->','\n'.join(f'<script type="application/json" id="d-{x["case"]}">{esc(x)}</script>' for x in X))
    open(f'{OUT}/rapporto-revisione.html','w').write(h); print({f:os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT) if os.path.isfile(f'{OUT}/{f}')}, T['flags'],T['err'],T['chg'],T['cov'])
