#!/usr/bin/env python3
"""diff.py BASE_DIR NEW_DIR OUT.json : per case and section, what was added, corrected, removed (no values of has/default are written)."""
import json,os,sys,collections
def L(p): return json.load(open(p)) if os.path.exists(p) else {}
def pth(x): return str(x or '').rsplit(':',1)[0]
S=[('graph','modules',lambda x:(x.get('name'),x.get('root'),x.get('tool'))),('graph','module_edges',lambda x:(x['from'],x['to'],x['kind'])),
('graph','externals',lambda x:(x.get('name') or x.get('registry'),)),('graph','entry_points',lambda x:(x['_k'],x.get('symbol') or x.get('path') or x.get('at'),x.get('module'))),
('graph','routes',lambda x:(x.get('method'),x.get('path'))),('graph','external_calls',lambda x:(str(x.get('to')),pth(x.get('caller') if isinstance(x.get('caller'),str) else str(x.get('caller'))))),
('graph','stores',lambda x:(x['_k'],)),('graph','config',lambda x:(str(x.get('at') if isinstance(x,dict) else x),)),('graph','gaps',lambda x:(x.get('what') if isinstance(x,dict) else x,)),
('system','nodes',lambda x:(x['name'],)),('system','flows',lambda x:(x['name'],)),('system','gaps',lambda x:(x.get('what') if isinstance(x,dict) else x,)),
('commands','commands',lambda x:(x['kind'],str(x.get('unit')),' '.join(x['argv']) or json.dumps(x.get('launcher'),sort_keys=True),pth(x.get('declared_in')))),
('commands','environment',lambda x:(x['name'],)),('commands','logins',lambda x:(str(x.get('unit')),pth(x.get('at')),x.get('method'))),('commands','gaps',lambda x:(x.get('class'),x.get('what'))),
('secrets','secrets',lambda x:(x['at'],x['key'])),('secrets','gaps',lambda x:(x.get('what'),)),('expected','units',lambda x:(x.get('name'),x.get('root'),x.get('manifest'))),('expected','dependencies',lambda x:(x.get('unit'),x.get('name'),x.get('scope')))]
def items(v):
    if isinstance(v,dict): return [{**(y if isinstance(y,dict) else {'v':y}),'_k':k} for k,w in v.items() for y in (w if isinstance(w,list) else [w])]
    return v or []
def diff(a,b):
    out={}
    for f,s,key in S:
        A,B=items(a[f].get(s)),items(b[f].get(s)); d=lambda x:json.dumps(x,sort_keys=True,ensure_ascii=False)
        ca,cb=collections.Counter(map(d,A)),collections.Counter(map(d,B)); ra=[json.loads(x) for x in (ca-cb).elements()]; rb=[json.loads(x) for x in (cb-ca).elements()]
        ka=collections.defaultdict(list); [ka[key(x)].append(x) for x in ra]; add,cor=[],[]
        for x in rb:
            if ka.get(key(x)): ka[key(x)].pop(); cor.append(key(x))
            else: add.append(key(x))
        rem=[k for k,v in ka.items() for _ in v]
        out[f'{f}.{s}']={'before':len(A),'after':len(B),'added':add,'corrected':cor,'removed':rem}
    return out
if __name__=='__main__':
    o={}
    for c in sorted(os.listdir(sys.argv[2])):
        if not os.path.exists(f'{sys.argv[2]}/{c}/graph.json'): continue
        a,b=[{f:L(f'{r}/{c}/{f}.json') for f in('graph','system','commands','secrets','expected')} for r in sys.argv[1:3]]
        o[c]=diff(a,b)
    json.dump(o,open(sys.argv[3],'w'),ensure_ascii=False)
    for c in sys.argv[4:]:
        print('##',c); [print(f'  {k}: {v["before"]}->{v["after"]} +{len(v["added"])} ~{len(v["corrected"])} -{len(v["removed"])}') for k,v in o[c].items() if v['added'] or v['corrected'] or v['removed']]
