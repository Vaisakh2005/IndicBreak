"""Fresh-item confirmation: mlr plain vs mlr_m3 glossary on the 64 new items (run q17-v5). Offline, no model calls.

Pre-specified (before any q17-v5 run):
  PRIMARY    strict scoring (the stored 'outcome' field = final 'ANSWER:' line), two-sided exact sign test on
             paired items. The glossary effect counts as confirmed only if p < 0.05 with more items better than worse.
  DIAGNOSTIC lenient scoring (ANSWER: else last \\boxed{}), reported separately, never replaces strict.
  SENSITIVITY the same tests on 48 items, dropping the word-form twin of every S and V item (twins are not independent).
"""
import json, re
from collections import defaultdict
from math import comb

RUN = "q17-v5"
ANS = re.compile(r"ANSWER:\s*[^\d\-\n]*(-?\d[\d,]*\.?\d*)", re.I)
BOX = re.compile(r"\\boxed\{\s*(-?[\d,]*\.?\d+)\s*\}")

def lenient(r):
    for rx in (ANS, BOX):
        m = rx.findall(r.get("reply") or "")
        if m:
            try:
                return abs(float(m[-1].replace(",", "").rstrip(".")) - float(r["expected"])) < 1e-6
            except ValueError:
                pass
    return False

def strict(r):
    return r["outcome"] == "correct"

def sign(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)

def load(l):
    d = {}
    for line in open("results.jsonl", encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            if r["run_id"] == RUN and r["l"] == l:
                d[r["id"]] = r
    return d

plain, m3 = load("mlr"), load("mlr_m3")
ok = lambda r: r["outcome"] != "request_error"
ids = sorted(i for i in set(plain) & set(m3) if ok(plain[i]) and ok(m3[i]))
print(f"run {RUN}: plain rows {len(plain)}, m3 rows {len(m3)}, usable pairs {len(ids)} (expected 64)")
if not ids:
    raise SystemExit("no paired rows yet")

def report(title, sel, f):
    b = sum(1 for i in sel if f(plain[i]) and not f(m3[i]))      # worse with glossary
    c = sum(1 for i in sel if not f(plain[i]) and f(m3[i]))      # better with glossary
    print(f"  {title}: n {len(sel)}, plain correct {sum(f(plain[i]) for i in sel)}, m3 correct {sum(f(m3[i]) for i in sel)}, "
          f"worse {b}, better {c}, sign p = {sign(b, c):.4f}")

twin = lambda i: i[0] in "SV" and i.endswith("w")
indep = [i for i in ids if not twin(i)]
print("PRIMARY (strict)");              report("all pairs", ids, strict)
print("DIAGNOSTIC (lenient)");          report("all pairs", ids, lenient)
print("SENSITIVITY, twins dropped");    report("strict ", indep, strict); report("lenient", indep, lenient)

print("\nBy family (plain/m3 correct out of n)   strict      lenient")
fam = defaultdict(list)
for i in ids:
    fam[i[0]].append(i)
for k in "TDSVAM":
    s = fam[k]
    print(f"  {k}  n {len(s):2d}   {sum(strict(plain[i]) for i in s):2d}/{sum(strict(m3[i]) for i in s):2d}"
          f"        {sum(lenient(plain[i]) for i in s):2d}/{sum(lenient(m3[i]) for i in s):2d}")
