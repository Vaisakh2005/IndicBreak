"""Offline diagnostic for results.jsonl. No model calls, results.jsonl is never modified.

Strict outcome  = the original scoring (final 'ANSWER: <number>' line), copied from the file.
Lenient outcome = diagnostic only: the stored reply's final 'ANSWER:' value if present,
                  otherwise its last \\boxed{number}. Report both. Never replace strict with lenient.
"""
import argparse, collections, json, re

ANS = re.compile(r"ANSWER:\s*[^\d\-\n]*(-?\d[\d,]*\.?\d*)", re.I)
BOXED = re.compile(r"\\boxed\{\s*(-?[\d,]*\.?\d+)\s*\}")


def lenient(reply, expected):
    for rx in (ANS, BOXED):
        m = rx.findall(reply or "")
        if m:
            try:
                v = float(m[-1].replace(",", "").rstrip("."))
            except ValueError:
                continue
            return v, "correct" if abs(v - float(expected)) < 1e-6 else "wrong"
    return None, "no_answer"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="results.jsonl")
    ap.add_argument("--run-id")
    ap.add_argument("--rows", action="store_true", help="also print one line per case")
    a = ap.parse_args()
    groups = collections.defaultdict(collections.Counter)
    with open(a.file, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            if a.run_id and r["run_id"] != a.run_id:
                continue
            v, lo = lenient(r.get("reply", ""), r["expected"])
            g = groups[(r["l"], r["condition"])]
            g["n"] += 1
            g["strict_" + r["outcome"]] += 1
            g["lenient_" + lo] += 1
            if a.rows:
                print(f"{r['id']:5s} {r['l']:7s} expected {r['expected']}  strict {r['outcome']:12s}"
                      f" lenient {lo} (value {v})")
    for (l, cond), g in sorted(groups.items()):
        print(f"\n{l} / {cond}: {g['n']} cases")
        print(f"  strict  : correct {g['strict_correct']}  wrong {g['strict_wrong']}  format_fail {g['strict_format_fail']}"
              f"  request_error {g['strict_request_error']}")
        sc = g["lenient_correct"] + g["lenient_wrong"]
        rate = g["lenient_wrong"] / sc if sc else 0.0
        print(f"  lenient : correct {g['lenient_correct']}  wrong {g['lenient_wrong']}  no_answer {g['lenient_no_answer']}"
              f"  wrong-rate {rate:.4f} (diagnostic only)")


main()
