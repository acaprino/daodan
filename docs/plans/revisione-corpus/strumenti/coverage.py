#!/usr/bin/env python3
"""coverage.py CASE [inventory|uncited|flags]   (reads text only, runs nothing of the project)
inventory: every tracked file that can declare a command, a deployment, a variable or a debug profile (use it for the blind pass)
uncited:   declarations found mechanically that no entry of examples/CASE/*.json cites or names (candidates, not errors)
flags:     what the reference itself leaves open: gaps, proposals, split flows, services without arrows, unused externals"""
import json,os,re,sys,subprocess,posixpath
from pathlib import Path
R='/home/user/daodan'; case=sys.argv[1]; mode=sys.argv[2] if len(sys.argv)>2 else 'inventory'
F=Path(R)/'examples'/case; src=json.loads((F/'source.json').read_text()); co=Path(f'/home/user/daodan-cases/{case}-{src["commit"][:8]}-git')
files=[f for f in subprocess.run(['git','-C',str(co),'ls-files','-z'],capture_output=True,text=True,errors='replace').stdout.split('\0') if f]
VEND=re.compile(r'(^|/)(node_modules|vendor|third_party|thirdparty|\.yarn|fixtures?|testdata|__snapshots__|dist)/')
G={
 'ci':r'^\.github/(workflows|actions)/|(^|/)action\.ya?ml$|(^|/)\.gitlab-ci.*\.yml$|(^|/)azure-pipelines.*\.ya?ml$|(^|/)\.azure|(^|/)\.?appveyor.*\.yml$|^\.circleci/|(^|/)\.travis\.yml$|(^|/)Jenkinsfile|^\.drone|^\.woodpecker|^\.buildkite/|^\.cirrus|^\.semaphore/|bitbucket-pipelines|^\.builds/|^\.forgejo/|^\.gitea/|codemagic\.yaml|^\.teamcity/|cloudbuild.*\.ya?ml$|buildspec\.ya?ml$',
 'release':r'(^|/)(\.?goreleaser[^/]*\.ya?ml|\.releaserc[^/]*|release\.config\.[cm]?[jt]s|\.changeset/config\.json|release-please[^/]*\.json|\.release-it\.[^/]*|cliff\.toml|dist-workspace\.toml|dist\.toml|fastlane/[^/]*file|Fastfile|Appfile|electron-builder\.[^/]*|forge\.config\.[^/]*|snapcraft\.yaml|[^/]*\.nuspec|[^/]*\.iss|[^/]*\.wxs|[^/]*\.nsi|PKGBUILD|[^/]*\.flatpakrepo|[^/]*\.metainfo\.xml|[^/]*\.appxmanifest|[^/]*\.spec|packit\.yaml)$',
 'deploy':r'(^|/)(fly\.toml|render\.ya?ml|vercel\.json|netlify\.toml|app\.json|app\.ya?ml|Procfile[^/]*|wrangler\.(toml|jsonc?)|railway\.(json|toml)|heroku\.yml|captain-definition|serverless\.ya?ml|firebase\.json|Chart\.ya?ml|kustomization\.ya?ml|skaffold\.ya?ml|Tiltfile|Pulumi\.ya?ml|azure\.ya?ml|[^/]*\.tf|[^/]*\.bicep|deploy[^/]*\.(ya?ml|rb|sh|json)|[^/]*\.service|nomad[^/]*\.hcl|sst\.config\.ts)$|(^|/)(k8s|kubernetes[^/]*|helm|charts?|deploy(ment)?s?|terraform|infra)/',
 'container':r'(^|/)([^/]*Dockerfile[^/]*|[^/]*Containerfile[^/]*|(docker-)?compose[^/]*\.ya?ml|docker-bake\.[^/]*|\.dockerignore|devcontainer\.json)$',
 'tasks':r'(^|/)(GNUmakefile|[Mm]akefile[^/]*|[^/]*\.mk|[Jj]ustfile|\.justfile|Taskfile[^/]*\.ya?ml|Rakefile|[^/]*\.rake|mage(file)?\.go|noxfile\.py|tox\.ini|tasks\.py|dodo\.py|build\.(sh|ps1|bat|cmd|cake|fsx|zig|xml)|bootstrap[^/]*|mise\.toml|\.mise\.toml|flake\.nix|shell\.nix|default\.nix|devbox\.json|turbo\.json|nx\.json|project\.json|lefthook\.ya?ml|\.pre-commit-config\.ya?ml|\.husky/[^/_]+)$|(^|/)(bin|scripts?|tools|hack|contrib|script|build|eng)/[^/]+(\.(sh|py|rb|js|mjs|ts|ps1|bat|cmd))?$',
 'manifest':r'(^|/)(package\.json|pnpm-workspace\.yaml|lerna\.json|deno\.jsonc?|pyproject\.toml|setup\.(py|cfg)|requirements[^/]*\.txt|Pipfile|environment\.ya?ml|manage\.py|Cargo\.toml|go\.(mod|work)|pom\.xml|build\.gradle(\.kts)?|settings\.gradle(\.kts)?|libs\.versions\.toml|gradle\.properties|composer\.json|Gemfile|[^/]*\.gemspec|mix\.exs|pubspec\.yaml|Package\.swift|Podfile|[^/]*\.podspec|[^/]*\.(csproj|fsproj|vbproj|vcxproj|sln|slnx|slnf|wixproj|wapproj)|Directory\.(Build|Packages)\.[^/]*|global\.json|CMakeLists\.txt|CMakePresets\.json|meson(_options)?\.(build|txt)|configure\.ac|conanfile[^/]*|vcpkg\.json|[^/]*\.cabal|stack\.yaml|project\.clj|deps\.edn|build\.sbt|project\.pbxproj|[^/]*\.xcscheme|[^/]*\.xctestplan|project\.yml|Tuist[^/]*|Package\.appxmanifest|MODULE\.bazel|WORKSPACE[^/]*|BUILD(\.bazel)?|capacitor\.config\.[^/]*|ionic\.config\.json|angular\.json|tauri[^/]*\.conf\.json5?|wails\.json|flake\.nix|buf[^/]*\.yaml|bunfig\.toml)$',
 'debug':r'(^|/)(\.vscode/[^/]+\.json|launchSettings\.json|\.run/[^/]+|\.idea/(runConfigurations/)?[^/]+|[^/]*\.code-workspace|\.zed/[^/]+|\.nvim[^/]*|\.gdbinit|\.lldbinit)$',
 'env':r'(^|/)([^/]*\.env(\.[^/]*)?|\.envrc|env\.example|[^/]*env[^/]*\.(sample|example|template)|appsettings[^/]*\.json|application[^/]*\.(ya?ml|properties)|config[^/]*\.(ya?ml|toml|ini|json)|\.npmrc|\.pypirc|nuget\.config|NuGet\.Config|google-services\.json|GoogleService-Info\.plist)$',
 'docs':r'(^|/)(README|CONTRIBUTING|DEVELOP|DEVELOPMENT|DEVELOPER|HACKING|BUILD|BUILDING|INSTALL|INSTALLATION|SETUP|DEPLOY|DEPLOYMENT|RELEASE|RELEASING|DEBUG|DEBUGGING|TESTING|MAINTAIN|AGENTS|CLAUDE|GEMINI)[^/]*\.(md|mdx|rst|txt|adoc)$|(^|/)docs?/.*(install|setup|deploy|develop|build|contribut|debug|release|config|self-?host|docker|getting-?started|quick-?start)[^/]*\.(md|mdx|rst|adoc)$'}
G={k:re.compile(v,re.I if k in('docs',) else 0) for k,v in G.items()}
def text(f):
    try: return (co/f).read_text(encoding='utf-8',errors='replace')
    except Exception: return ''
def J(n):
    p=F/f'{n}.json'; return json.loads(p.read_text()) if p.exists() else {}
if mode=='inventory':
    seen={}
    for k,r in G.items():
        v=[f for f in files if r.search(f)]; n=[f for f in v if not VEND.search(f)]
        print(f'## {k}: {len(n)} files'+(f' (+{len(v)-len(n)} under vendored or fixture folders)' if len(v)>len(n) else ''))
        for f in n[:120]: print('  ',f)
        if len(n)>120: print(f'   ... {len(n)-120} more: list them with git ls-files')
    top={}
    for f in files: top[f.split('/')[0] if '/' in f else '.']=top.get(f.split('/')[0] if '/' in f else '.',0)+1
    print('## tree:',len(files),'files;',', '.join(f'{k} {v}' for k,v in sorted(top.items(),key=lambda x:-x[1])[:40])); sys.exit()
allj={n:J(n) for n in('system','graph','commands','expected','secrets')}; blob=json.dumps({k:v for k,v in allj.items() if k!='secrets'},ensure_ascii=False)
cited=set(re.findall(r'"([^"\s]+:\d+)"',blob)); cf={c.rsplit(':',1)[0] for c in cited}; cmds=allj['commands'].get('commands',[]); argvs=[' '.join(c.get('argv',[])) for c in cmds]
if mode=='uncited':
    def near(f,l,n=2): return any(f'{f}:{x}' in cited for x in range(l-n,l+n+1))
    out={}
    def add(k,f,l,name,extra=''):
        if near(f,l,0): return
        out.setdefault(k,[]).append(f'{f}:{l} {name}'+(f'  [{extra}]' if extra else ''))
    for f in files:
        if VEND.search(f): continue
        b=posixpath.basename(f)
        if b in('package.json','composer.json'):
            t=text(f); ls=t.splitlines()
            try: sc=json.loads(t).get('scripts') or {}
            except Exception: continue
            for n,v in (sc.items() if isinstance(sc,dict) else []):
                i=next((i for i,x in enumerate(ls,1) if json.dumps(n)+':' in x.replace('" :','":')),0); add('scripts',f,i,n,str(v)[:90])
        elif re.match(r'(GNUm|[Mm])akefile|.*\.mk$',b):
            for i,x in enumerate(text(f).splitlines(),1):
                if (m:=re.match(r'^([A-Za-z0-9][\w./-]*)\s*:(?!=)',x)): add('make targets',f,i,m[1])
        elif b.lower() in('justfile','.justfile'):
            for i,x in enumerate(text(f).splitlines(),1):
                if (m:=re.match(r'^@?([a-zA-Z_][\w-]*)[^:=]*:(?!=)',x)): add('just recipes',f,i,m[1])
        elif re.match(r'Taskfile.*\.ya?ml$',b):
            on=False
            for i,x in enumerate(text(f).splitlines(),1):
                if re.match(r'^tasks:',x): on=True
                elif re.match(r'^\S',x): on=False
                elif on and (m:=re.match(r'^  ([\w:.-]+):\s*',x)): add('tasks',f,i,m[1])
        elif re.match(r'(docker-)?compose.*\.ya?ml$',b):
            on=False
            for i,x in enumerate(text(f).splitlines(),1):
                if re.match(r'^services:',x): on=True
                elif re.match(r'^\S',x): on=False
                elif on and (m:=re.match(r'^  ([\w.-]+):\s*$',x)) and not any(f'{f}:{y}' in cited for y in range(i,i+40)): add('compose services',f,i,m[1])
        elif b in('launch.json','launchSettings.json') or b.endswith(('.run.xml','.code-workspace')) or '.idea/runConfigurations/' in f:
            for i,x in enumerate(text(f).splitlines(),1):
                if (m:=re.search(r'"name"\s*:\s*"([^"]+)"|<configuration [^>]*name="([^"]+)"|^    "([^"]+)": \{',x)): add('debug profiles',f,i,m[1] or m[2] or m[3])
        elif b=='pyproject.toml':
            on=False
            for i,x in enumerate(text(f).splitlines(),1):
                if x.startswith('['): on=bool(re.match(r'\[(project\.(gui-)?scripts|tool\.poetry\.scripts|tool\.(hatch|pdm|poe|taskipy).*(scripts|tasks))',x))
                elif on and (m:=re.match(r'^"?([\w:.-]+)"?\s*=',x)): add('python scripts',f,i,m[1])
        elif re.search(G['ci'],f):
            for i,x in enumerate(text(f).splitlines(),1):
                if re.search(r'npm publish|pnpm.*publish|yarn.*publish|cargo publish|twine upload|uv publish|poetry publish|gem push|nuget push|mvn.*deploy|gradlew.*publish|docker(/build-push-action|.*push)|push: *true|goreleaser|gh release|action-gh-release|ncipollo/release|softprops|pypi-publish|semantic-release|changesets/action|release-please|deploy|wrangler|flyctl|kubectl|helm |vercel|netlify|fastlane|upload-google-play|winget|homebrew|choco |snapcraft|aur|sentry-cli|gh-pages|cosign|electron-builder.*(-p|publish)|tauri-action|release-drafter|crowdin|codecov',x,re.I) and not x.lstrip().startswith('#') and not near(f,i,3): out.setdefault('ci publish/deploy/integration lines (not within 3 lines of a citation)',[]).append(f'{f}:{i} {x.strip()[:110]}')
    names={e['name'] for e in allj['commands'].get('environment',[])}
    P=re.compile(r'''process\.env\.([A-Z][A-Z0-9_]{2,})|process\.env\[['"]([A-Za-z]\w+)|import\.meta\.env\.([A-Z]\w+)|(?:os\.environ(?:\.get|\.setdefault|\.pop)?|os\.getenv|getenv|os\.Getenv|os\.LookupEnv|env::var(?:_os)?|std::env::var(?:_os)?|option_env!|env!|GetEnvironmentVariable|System\.getenv|ENV\.fetch|ENV|Deno\.env\.get|Bun\.env|Platform\.environment|ProcessInfo\.processInfo\.environment|System\.(?:get|fetch)_env!?|environ|qEnvironmentVariable\w*|g_getenv|config|env)\s*[\(\[]\s*@?b?['"]([A-Z][A-Z0-9_]{2,})['"]''')
    ev={}
    SRC=re.compile(r'\.(py|go|rs|[cm]?[jt]sx?|java|kts?|cs|cc|cpp|c|h|hpp|swift|rb|php|exs?|clj[sc]?|edn|dart|vue|svelte|sh|m|mm|scala|zig|lua|gradle|ps1|erb)$')
    for f in files:
        if VEND.search(f) or not SRC.search(f) or (co/f).stat().st_size>1_500_000: continue
        for i,x in enumerate(text(f).splitlines(),1):
            if len(x)>2000: continue
            for m in P.finditer(x):
                n=next(z for z in m.groups() if z)
                if n not in names: ev.setdefault(n,[]).append(f'{f}:{i}')
    out['environment variables read in code, not in commands.json environment']=[f'{n} {v[0]}'+(f' (+{len(v)-1})' if len(v)>1 else '') for n,v in sorted(ev.items())]
    inv={k:[f for f in files if r.search(f) and not VEND.search(f)] for k,r in G.items()}
    for k in('ci','release','deploy','container','debug'):
        out[f'{k} files no entry names']=[f for f in inv[k] if f not in blob and not f.endswith(('.dockerignore','settings.json','extensions.json'))]
    mm={m['manifest'] for m in allj['graph'].get('modules',[])}
    out['manifests no entry names']=[f for f in inv['manifest'] if f not in blob]
    for k,v in out.items():
        if v:
            print(f'## {k}: {len(v)}'); [print('  ',x) for x in v[:80]]
            if len(v)>80: print(f'   ... {len(v)-80} more (coverage.py lines are capped at 80)')
else:
    sys.path[:0]=['/home/user/review']; import metrics; m=metrics.one(str(F)); s,g,c=allj['system'],allj['graph'],allj['commands']
    print({k:v for k,v in m.items()})
    print('## flows with separate parts:',m['split_flows']); print('## external or unseen nodes no arrow touches:',m['unseen_or_external_without_arrows'])
    K=metrics.K; fl={K(n) for f in s['flows'] for n in f['nodes']}
    print('## internal nodes in no flow:',[n['name'] for n in s['nodes'] if n.get('position','internal')=='internal' and K(n['name']) not in fl])
    to={str(t).casefold() for e in g['external_calls'] for t in (e['to'] if isinstance(e['to'],list) else [e['to']])}
    print('## graph externals with no used_by and no call:',[e.get('name') or e.get('registry') for e in g['externals'] if not e.get('used_by') and not {str(e.get('name')).casefold(),str(e.get('registry')).casefold()}&to])
    ends={x for e in g['module_edges'] for x in(e['from'],e['to'])}
    print('## modules no edge touches:',[x.get('name') or x['root'] for x in g['modules'] if x.get('name') not in ends and x['root'] not in ends])
    for n,j in(('graph',g),('system',s),('commands',c)):
        print(f'## gaps of {n}:'); [print(f'  {i}. [{q.get("class","")}|{q.get("unit") or ""}] {q.get("what")} -- {q.get("why")}') for i,q in enumerate(j.get('gaps',[]))]
    print('## proposals:'); [print(f'  {i}. {q["kind"]} {q.get("unit")} {" ".join(q["argv"])} rests_on {q["rests_on"]} -- {q["why"]}') for i,q in enumerate(c.get('commands',[])) if q['source']=='proposal']
