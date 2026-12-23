import json,sys,collections
R=[]
for l in open(sys.argv[1]):
    d=json.loads(l)
    if d.get('type')=='result' and isinstance(d.get('result'),dict): R.append(d['result'])
S={}; 
for r in R:
    t=S.setdefault('all',[0,0]); k='exact' if any(i.get('id') for i in r['items']) or '.' in next(iter(r.get('by_section') or {'':0})) else 'present'
    t=S.setdefault(k,[0,0]); t[0]+=r['checked']; t[1]+=r['right']
    sv=collections.Counter(i['severity'] for i in r['items']); S.setdefault(k+'_sev',collections.Counter()).update(sv)
    for s,v in (r.get('by_section') or {}).items():
        if k=='exact' and len(v)==2: q=S.setdefault('sec',{}).setdefault(s,[0,0]); q[0]+=v[0]; q[1]+=v[1]
    print(r['case'],k,r['right'],r['checked'],dict(sv))
for k,v in S.items(): print(k,v if k!='sec' else {a:(b,round(b[1]/b[0],2)) for a,b in v.items()})
json.dump(R,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
