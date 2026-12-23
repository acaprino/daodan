"""audit.py CASE SEED : draws the audit sample of a case: random entries per section and random source files. Written to audit/<case>.json"""
import json,random,subprocess,sys,os
sys.path.insert(0,'/home/user/review')
from diff import items
D='/home/user/daodan/examples/'
N={('graph','modules'):4,('graph','module_edges'):6,('graph','externals'):6,('graph','entry_points'):8,('graph','routes'):6,('graph','external_calls'):6,('graph','stores'):4,('graph','config'):6,('graph','gaps'):4,('system','nodes'):8,('system','flows'):6,('system','gaps'):3,('commands','commands'):14,('commands','environment'):12,('commands','logins'):3,('commands','gaps'):4,('secrets','secrets'):8,('expected','units'):3,('expected','dependencies'):5}
c,seed=sys.argv[1],int(sys.argv[2]); r=random.Random(f'{c}{seed}'); S=[]
for (f,s),n in N.items():
    p=f'{D}{c}/{f}.json'
    if not os.path.exists(p): continue
    v=items(json.load(open(p)).get(s)); 
    for x in r.sample(v,min(n,len(v))): S.append({'id':len(S)+1,'section':f'{f}.{s}','entry':x})
src=json.load(open(f'{D}{c}/source.json')); co=f'/home/user/daodan-cases/{c}-{src["commit"][:8]}-git'
fs=[x for x in subprocess.run(['git','-C',co,'ls-files'],capture_output=True,text=True).stdout.split('\n') if x.rsplit('.',1)[-1] in('py','ts','tsx','js','jsx','mjs','vue','svelte','go','rs','rb','php','java','kt','kts','cs','swift','c','cpp','h','sh','yml','yaml','toml','gradle','xaml','ex','exs','dart','zig','ps1','bat','Dockerfile','Makefile') or os.path.basename(x) in('Dockerfile','Makefile','justfile','package.json')]
os.makedirs('/home/user/review/audit',exist_ok=True)
json.dump({'case':c,'checkout':co,'entries':S,'files':sorted(r.sample(fs,min(25,len(fs))))},open(f'/home/user/review/audit/{c}.json','w'),ensure_ascii=False,indent=1); print(c,len(S),len(fs))
