import json, re
from collections import defaultdict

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

def family(i):
    if i[0] in "SV":
        return i[0] + ("-digit" if i.endswith("d") else "-word")
    return i[0]

langs = ["en", "hi", "ta", "ml", "kn", "mlr"]
fams = ["T", "D", "A", "M", "S-digit", "S-word", "V-digit", "V-word"]
cnt = defaultdict(lambda: defaultdict(int))
for line in open("results.jsonl", encoding="utf-8"):
    if line.strip():
        r = json.loads(line)
        if r["run_id"] == "q17-v2":
            cnt[(family(r["id"]), r["l"])][outcome(r["reply"], r["expected"])] += 1

print("wrong/scored, lenient scoring, diagnostic (N = no answer excluded from scored)")
print("%-8s" % "family", *["%-6s" % l for l in langs])
for f in fams:
    cells = []
    for l in langs:
        c = cnt[(f, l)]
        s = c["C"] + c["W"]
        cells.append("%-6s" % ("%d/%d" % (c["W"], s)))
    print("%-8s" % f, *cells)
