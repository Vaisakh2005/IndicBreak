"""Build fresh_v5.json: 64 new Manglish word problems, each in two conditions (mlr plain, mlr_m3 glossary).
Offline, no model calls. Reads runner_v2.json (to prove the templates match and no item repeats)
and fixloop_v4.json (the exact mlr_m3 glossary text). Truths are computed with exact fractions."""
import json
from fractions import Fraction as F

SUF = "\n\nSolve it, then write the final numeric answer on the last line exactly as: ANSWER: <number>"
WORD = {"1.5": "onnara", "2.5": "randara"}
DIR = {"o": "moothathaanu", "y": "ilayathaanu"}

def num(x):
    """Number as the HTML runner prints it (2 -> '2', 1.25 -> '1.25')."""
    return str(x)

def frac(x):
    return F(str(x))

def body(fam, p):
    if fam == "T":
        return (f"Meera oru notebookinu {p['pa']} roopa vechu {p['a']} notebookum, "
                f"oru penninu {p['pb']} roopa vechu {p['b']} penum vangi. Aake ethra roopa aayi?")
    if fam == "D":
        return f"Oru shirtinte vila {p['p']} roopa aanu. Kada {p['c']}% discount tharunnu. Discount kazhinjal vila ethra roopa?"
    if fam == "S":
        x = WORD[num(p["T"])] if p["f"] == "w" else num(p["T"])
        return f"Oru bus ore vegathil {x} manikkoorkondu {p['D']} km sancharikkunnu. Bussinte vegam manikkoorinu ethra km aanu?"
    if fam == "V":
        x = WORD[num(p["V"])] if p["f"] == "w" else num(p["V"])
        return f"Oru kuppiyil {x} litre vellam und. Priya {p['M']} ml kudichu. Ethra ml baakki?"
    if fam == "A":
        return (f"Ravi Anuvine kaalum {p['d']} vayasu {DIR[p['dir']]}. Anuvinu {p['y']} vayasu aanu. "
                f"{p['n']} varsham kazhinjal Raviyude vayasu ethra aayirikkum?")
    if fam == "M":
        return f"Oru scooterinte vila {num(p['P'])} laksham roopa aanu. Down payment {p['c']}% aanu. Down payment ethra roopa?"

def truth(fam, p):
    if fam == "T": t = p["a"] * p["pa"] + p["b"] * p["pb"]
    elif fam == "D": t = F(p["p"] * (100 - p["c"]), 100)
    elif fam == "S": t = F(p["D"]) / frac(p["T"])
    elif fam == "V": t = frac(p["V"]) * 1000 - p["M"]
    elif fam == "A": t = p["y"] + p["d"] + p["n"] if p["dir"] == "o" else p["y"] - p["d"] + p["n"]
    elif fam == "M": t = frac(p["P"]) * 100000 * p["c"] / 100
    t = F(t)
    assert t.denominator == 1 and t > 0, (fam, p, t)
    return int(t)

def items(spec, start):
    """spec: dict fam -> list of param dicts; ids numbered from `start`; S and V get a digit and a word form."""
    out = []
    for fam, plist in spec.items():
        for i, p in enumerate(plist, start):
            forms = ["d", "w"] if fam in "SV" else [""]
            for f in forms:
                q = dict(p, f=f)
                out.append((fam + str(i) + f, fam, q))
    return out

ORIG = {
    "T": [dict(a=3, pa=45, b=2, pb=12), dict(a=4, pa=30, b=5, pb=8), dict(a=6, pa=25, b=3, pb=15), dict(a=2, pa=60, b=7, pb=11)],
    "D": [dict(p=800, c=15), dict(p=1200, c=25), dict(p=650, c=10), dict(p=900, c=30)],
    "S": [dict(D=90, T=1.5), dict(D=135, T=1.5), dict(D=150, T=2.5), dict(D=200, T=2.5)],
    "V": [dict(V=1.5, M=350), dict(V=1.5, M=600), dict(V=2.5, M=400), dict(V=2.5, M=750)],
    "A": [dict(d=7, y=18, n=5, dir="o"), dict(d=4, y=20, n=3, dir="y"), dict(d=6, y=15, n=4, dir="o"), dict(d=5, y=24, n=2, dir="y")],
    "M": [dict(P=2, c=20), dict(P=3, c=15), dict(P=1.25, c=20), dict(P=4.5, c=10)],
}
NEW = {
    "T": [dict(a=5, pa=35, b=4, pb=9), dict(a=7, pa=20, b=6, pb=14), dict(a=3, pa=55, b=8, pb=6), dict(a=8, pa=18, b=2, pb=25),
          dict(a=4, pa=42, b=3, pb=17), dict(a=9, pa=15, b=5, pb=12), dict(a=6, pa=32, b=7, pb=10), dict(a=2, pa=75, b=4, pb=13)],
    "D": [dict(p=700, c=20), dict(p=1600, c=40), dict(p=480, c=25), dict(p=950, c=10),
          dict(p=1100, c=15), dict(p=360, c=35), dict(p=840, c=30), dict(p=1250, c=20)],
    "S": [dict(D=105, T=1.5), dict(D=120, T=1.5), dict(D=165, T=1.5), dict(D=210, T=1.5),
          dict(D=175, T=2.5), dict(D=225, T=2.5), dict(D=125, T=2.5), dict(D=275, T=2.5)],
    "V": [dict(V=1.5, M=250), dict(V=1.5, M=450), dict(V=1.5, M=700), dict(V=1.5, M=900),
          dict(V=2.5, M=300), dict(V=2.5, M=550), dict(V=2.5, M=650), dict(V=2.5, M=1200)],
    "A": [dict(d=8, y=16, n=6, dir="o"), dict(d=3, y=22, n=4, dir="y"), dict(d=9, y=12, n=3, dir="o"), dict(d=6, y=30, n=5, dir="y"),
          dict(d=5, y=17, n=7, dir="o"), dict(d=7, y=25, n=3, dir="y"), dict(d=4, y=19, n=6, dir="o"), dict(d=8, y=28, n=2, dir="y")],
    "M": [dict(P=1.5, c=20), dict(P=5, c=12), dict(P=2.5, c=40), dict(P=3.5, c=10),
          dict(P=6, c=15), dict(P=1.75, c=20), dict(P=2.5, c=20), dict(P=1.2, c=25)],
}

def rows_for(spec, start, prefix=""):
    return [dict(id=i, fam=fam, truth=truth(fam, p), q=body(fam, p) + SUF) for i, fam, p in items(spec, start)]

# 1. template fidelity: rebuilding the original 32 must equal the mlr rows of runner_v2.json exactly
old = {r["id"]: r for r in json.load(open("runner_v2.json", encoding="utf-8")) if r["l"] == "mlr"}
rebuilt = {r["id"]: r for r in rows_for(ORIG, 1)}
assert set(rebuilt) == set(old) and len(old) == 32
for k in old:
    assert rebuilt[k]["q"] == old[k]["q"] and rebuilt[k]["truth"] == old[k]["truth"], k
print("template check: 32/32 original mlr prompts and truths reproduced exactly")

# 2. fresh items: ids 5-12, no repeat of any existing prompt body
new = rows_for(NEW, 5)
assert len(new) == 64 and len({r["id"] for r in new}) == 64
assert not ({r["id"] for r in new} & set(old))
assert not ({r["q"] for r in new} & {r["q"] for r in old.values()}), "a fresh prompt repeats an existing one"
assert len({r["q"] for r in new}) == 64
from collections import Counter
print("per family:", dict(Counter(r["fam"] for r in new)), "| truth range", min(r["truth"] for r in new), "-", max(r["truth"] for r in new))

# 3. two conditions: plain (l=mlr) and glossary (l=mlr_m3), glossary copied from fixloop_v4.json
gloss = json.load(open("fixloop_v4.json", encoding="utf-8"))[0]["q"].split("\n\n")[0]
assert gloss.startswith("Glossary:")
out = []
for r in new:
    out.append(dict(id=r["id"], l="mlr", truth=r["truth"], q=r["q"]))
    out.append(dict(id=r["id"], l="mlr_m3", truth=r["truth"], q=gloss + "\n\n" + r["q"]))
json.dump(out, open("fresh_v5.json", "w", encoding="utf-8"), ensure_ascii=False)
print("wrote fresh_v5.json:", len(out), "rows")
