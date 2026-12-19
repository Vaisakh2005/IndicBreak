"""Paired sign test, mlr plain (q17-v2) vs mlr_m3 glossary (q17-v3). Offline, no model calls.
Strict = original outcome field. Lenient = ANSWER: else last \\boxed{}, diagnostic only. Reported separately."""
import json, re
from math import comb

ANS = re.compile(r"ANSWER:\s*[^\d\-\n]*(-?\d[\d,]*\.?\d*)", re.I)
BOX = re.compile(r"\\boxed\{\s*(-?[\d,]*\.?\d+)\s*\}")

def lenient(reply, exp):
    for rx in (ANS, BOX):
        m = rx.findall(reply or "")
        if m:
            try:
                return abs(float(m[-1].replace(",", "").rstrip(".")) - float(exp)) < 1e-6
            except ValueError:
                pass
    return False

def load(run, l):
    d = {}
    for line in open("results.jsonl", encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            if r["run_id"] == run and (l is None or r["l"] == l):
                d[r["id"]] = r
    return d

def sign(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)

plain = load("q17-v2", "mlr")
m3 = load("q17-v3", "mlr_m3") or load("q17-v3", None)
ids = sorted(set(plain) & set(m3))
print(f"plain {len(plain)}  m3 {len(m3)}  paired {len(ids)}")
for name, f in (("strict", lambda r: r["outcome"] == "correct"),
                ("lenient (diagnostic)", lambda r: lenient(r["reply"], r["expected"]))):
    b = sum(1 for i in ids if f(plain[i]) and not f(m3[i]))   # worse with m3
    c = sum(1 for i in ids if not f(plain[i]) and f(m3[i]))   # better with m3
    print(f"{name}: plain correct {sum(f(plain[i]) for i in ids)}, m3 correct {sum(f(m3[i]) for i in ids)}, "
          f"worse {b}, better {c}, sign p = {sign(b, c):.4f}")