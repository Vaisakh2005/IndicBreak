import json, re
from collections import defaultdict
from math import comb

ANS = re.compile(r"ANSWER:\s*[^\d\-\n]*(-?\d[\d,]*\.?\d*)", re.I)
BOXED = re.compile(r"\\boxed\{\s*(-?[\d,]*\.?\d+)\s*\}")

def outcome(reply, expected):
    for rx in (ANS, BOXED):
        m = rx.findall(reply or "")
        if m:
            try:
                v = float(m[-1].replace(",", "").rstrip("."))
            except ValueError:
                continue
            return "C" if abs(v - float(expected)) < 1e-6 else "W"
    return "N"

rows = {}
for line in open("results.jsonl", encoding="utf-8"):
    if line.strip():
        r = json.loads(line)
        if r["run_id"] == "q17-v2":
            rows[(r["id"], r["l"])] = outcome(r["reply"], r["expected"])

langs = ["en", "hi", "ta", "ml", "kn", "mlr"]
pairs = ["S1", "S2", "S3", "S4", "V1", "V2", "V3", "V4"]
print("PAIRS d/w, lenient scoring, diagnostic (C correct, W wrong, N no answer)")
tot = defaultdict(lambda: [0, 0])
for p in pairs:
    cells = []
    for l in langs:
        d, w = rows[(p + "d", l)], rows[(p + "w", l)]
        cells.append(l + " " + d + "/" + w)
        tot[l][0] += d == "C"
        tot[l][1] += w == "C"
    print(p, " | ".join(cells))
print({l: "d%d w%d of 8" % tuple(tot[l]) for l in langs})

b = c = 0
for p in pairs:
    for l in langs[1:]:
        d, w = rows[(p + "d", l)] == "C", rows[(p + "w", l)] == "C"
        b += d and not w
        c += w and not d
n, m = b + c, min(b, c)
print("non-en pooled: digit-only-correct", b, "word-only-correct", c)
print("sign test p = %.4f (40 pairs from 8 items, not independent; indicative only)" % min(1, 2 * sum(comb(n, i) for i in range(m + 1)) / 2 ** n))
