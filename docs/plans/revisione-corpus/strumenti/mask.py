"""Filter for searches that may show credentials: cuts each line after a key that looks like one, the bodies of PEM blocks,
tokens with a known prefix, long mixed strings, and the value on the line after a credential key. Usage: rg ... | python mask.py"""
import re,sys
K=re.compile(r'''(?i)([\w.\-"']*(?:pass(?:wd|word|phrase)?|pwd|secret|token|api[_-]?key|private[_-]?key|access[_-]?key|credential|auth[_-]?key|encryption[_-]?key|jwt|bearer|connection[_-]?string|dsn|[_-]key)[\w\-"'\])]*\s*(?:=>|:=|[:=]|,|\s)\s*)(\S.*)$''')
A=re.compile(r'(?i)(?:pass(?:wd|word|phrase)?|pwd|secret|token|api[_-]?key|private[_-]?key|jwk|oauth)[\w\-"\'\])]*\s*(?:=>|:=|[:=(>|]|value=)\s*[|>({\[]?\s*$')
H=re.compile(r'''(?i)([\w.\-"']*(?:jwk|oauth|salt|hash|site[_-]?key|backup[._-]?api)[\w\-"'\])]*\s*(?:=>|:=|[:=])\s*)(\S.*)$''')
U=re.compile(r'(\w+://[^\s:/@]+:)[^\s@]+@')
P=re.compile(r'\b(?:gh[pousr]_|github_pat_|glpat-|sk-|sk_|pk_|phc_|xox[abprs]-|AKIA|ASIA|AIza|eyJ|\$2[aby]\$|whsec_|0x4AAA)[\w\-.$/+=]{6,}')
def L(m):
    s=m[0]; return '*** (%d chars cut)'%len(s) if re.search('[a-z]',s) and re.search('[A-Z]',s) and len(re.findall(r'\d',s))>2 else s
pem=False; after=False
for l in sys.stdin:
    l=l.rstrip('\n')
    if 'PRIVATE KEY' in l and 'BEGIN' in l: pem='END' not in l.split('BEGIN',1)[1]; print(l.split('BEGIN')[0]+'BEGIN *** (PEM cut)'); continue
    if pem:
        if 'END' in l: pem=False
        elif not re.search(r'[A-Za-z0-9+/=]{16,}',l): pem=False; print(l)
        continue
    o=l; l=U.sub(r'\1***@',l); l=P.sub(lambda m:'*** (%d chars cut)'%len(m[0]),l)
    if after: l=re.sub(r'(["\'])[^"\']{6,}\1',lambda m:m[1]+'***'+m[1],l); l=re.sub(r'(?<![\w@:/.])[A-Za-z0-9+/_\-]{16,}={0,2}(?![\w/.])','***',l)
    l=K.sub(lambda m:m[1]+f'*** ({len(m[2])} chars cut)',H.sub(lambda m:m[1]+f'*** ({len(m[2])} chars cut)',l)); l=re.sub(r'(?<![\w@/.\-])[A-Za-z0-9+_]{24,}={0,2}(?![\w/.(])',L,l)
    after=bool(A.search(o)); print(l)
