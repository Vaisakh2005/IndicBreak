import json,re
from pathlib import Path
root=Path(__file__).parent
a,b=[json.loads((root/(x+'.json')).read_text(encoding='utf8')) for x in ('runner_v2','fixloop_v3')]
assert len(a)==192 and len(b)==96
def plain(rows):
 return {r['id']:(r['q'],r['truth']) for r in rows if r['l']=='mlr'}
m=plain(a)
assert len(m)==32 and m==plain(b)
pairs=[]
for key,(q,truth) in m.items():
 fixed=re.sub(r'\b(onnara|randara)\b',lambda z:{'onnara':'1.5','randara':'2.5'}[z[0]],q)
 if fixed==q:continue
 digit=key[:-1]+'d'
 assert (fixed,truth)==m[digit]
 pairs.append(dict(word_id=key,digit_id=digit,word_prompt=q,digit_prompt=fixed,expected=truth))
assert len(pairs)==8
(root/'matched_pairs.json').write_text(json.dumps(pairs,indent=2),encoding='utf8')
print('8/8 exact prompt and answer matches. Offline only. No model calls.')
