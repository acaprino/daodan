"""Metrics of a corpus folder, used for before/after. Usage: metrics.py EXAMPLES_DIR OUT.json"""
import json,sys,os,collections,networkx as nx
sys.path.insert(0,'/home/user/daodan')
from daodan.core import system_map
K=system_map.key
def load(p): return json.load(open(p)) if os.path.exists(p) else None
def one(d):
    s,g,c,e,x=[load(f'{d}/{f}.json') for f in('system','graph','commands','expected','secrets')]
    c=c or {'commands':[],'environment':[],'logins':[],'gaps':[]}
    touched=set(); split=[]
    for f in s['flows']:
        G=nx.Graph(); G.add_nodes_from(K(n) for n in f['nodes'])
        for a in f['arrows']: G.add_edge(K(a['from']),K(a['to'])); touched|={K(a['from']),K(a['to'])}
        if G.number_of_nodes() and nx.number_connected_components(G)>1: split.append(f['name'])
    ext=[n['name'] for n in s['nodes'] if n.get('position')=='external' and n['type'] not in system_map.NOT_SERVICES]
    noarrow=[n for n in ext if K(n) not in touched]
    allno=[n['name'] for n in s['nodes'] if n.get('position')!='internal' and 'position' in n and K(n['name']) not in touched]
    kinds=collections.Counter(a['kind'] for a in c['commands'])
    dbg=[a for a in c['commands'] if a['kind']=='debug' and a['source']!='proposal']
    m={'modules':len(g['modules']),'module_edges':len(g['module_edges']),'externals':len(g['externals']),
     'entry_points':sum(len(v) for v in g['entry_points'].values()),'routes':len(g['routes']),'external_calls':len(g['external_calls']),
     'stores':len(g['stores']),'config':len(g['config']),'graph_gaps':len(g['gaps']),
     'nodes':len(s['nodes']),'flows':len(s['flows']),'arrows':sum(len(f['arrows']) for f in s['flows']),'system_gaps':len(s['gaps']),
     'commands':len(c['commands']),**{k:kinds[k] for k in('tests','starts','builds','prepares','debug','deploys')},
     'proposals':sum(a['source']=='proposal' for a in c['commands']),'environment':len(c['environment']),'logins':len(c['logins']),
     'command_gaps':len(c['gaps']),'secrets':len(x['secrets']) if x else None,'secret_gaps':len(x['gaps']) if x else None,
     'units':len(e['units']),'dependencies':len(e.get('dependencies') or []),
     'no_deploy':not kinds['deploys'],'no_debug':not dbg,'split_flows':split,'services_without_arrows':noarrow,'unseen_or_external_without_arrows':allno}
    return m
if __name__=='__main__':
    base=sys.argv[1]; out={}
    for c in sorted(os.listdir(base)):
        if os.path.exists(f'{base}/{c}/graph.json'): out[c]=one(f'{base}/{c}')
    json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
    T=collections.Counter()
    for m in out.values():
        for k,v in m.items(): T[k]+=len(v) if isinstance(v,list) else (v or 0)
    print(len(out),dict(T))
