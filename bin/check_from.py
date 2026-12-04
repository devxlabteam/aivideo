#!/usr/bin/env python3
import json,sys,unicodedata,re
def norm(s):
    s=unicodedata.normalize('NFD',s.lower());s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    return re.sub(r'[^a-z0-9 ]','',s)
tr=json.load(open(sys.argv[1])); plan=json.load(open(sys.argv[2]))
toks=[(norm(x['text']),x['start']) for x in tr]
prev=0; bad=0
for i,s in enumerate(plan['scenes']):
    f=s.get('from')
    if not f: print(f"s{i+1:2} TITLE"); continue
    p=norm(f).split();n=len(p); hit=None
    for j in range(len(toks)-n+1):
        if toks[j][1]<prev-0.01: continue
        if [t for t,_ in toks[j:j+n]]==p: hit=toks[j][1];break
    if hit: prev=hit; print(f"s{i+1:2} OK  {hit:7.0f}  {f[:40]}")
    else: bad+=1; print(f"s{i+1:2} *** MISSING  {f[:40]}")
print("MISSING:",bad)
