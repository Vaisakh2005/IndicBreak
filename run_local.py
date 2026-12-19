"""IndicBreak local runner for Ollama. Standard library only, one request at a time.

Each row of the data file needs: id, l (variant), truth, q. Only q is sent to the model.
Results are appended to a JSONL file after every case, so a run can be stopped and resumed.
"""
import argparse, collections, json, re, sys, time, urllib.error, urllib.request

DEV = str.maketrans("०१२३४५६७८९", "0123456789")
ANS = re.compile(r"ANSWER:\s*[^\d\-\n]*(-?\d[\d,]*\.?\d*)", re.I)
DONE = {"correct", "wrong", "format_fail"}          # request_error is retried on resume
SUFFIX = "\n\nSolve it, then write the final numeric answer on the last line exactly as: ANSWER: <number>"


def parse(text):
    m = ANS.findall(text.translate(DEV))
    if not m:
        return None
    try:
        return float(m[-1].replace(",", "").rstrip("."))
    except ValueError:
        return None


def ask(host, model, q, opts, timeout):
    body = json.dumps({"model": model, "stream": False, "think": False,
                       "messages": [{"role": "user", "content": q}],
                       "options": opts}).encode()
    req = urllib.request.Request(f"http://{host}/api/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)["message"]["content"]


def load_results(path):
    rows = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rows.append(json.loads(line))
    except FileNotFoundError:
        pass
    return rows


def summary(args):
    groups = collections.defaultdict(collections.Counter)
    for r in load_results(args.out):
        if r["run_id"] == args.run_id:
            groups[(r["l"], r["condition"])][r["outcome"]] += 1
    print(f"run {args.run_id}  file {args.out}")
    for (l, cond), c in sorted(groups.items()):
        scored = c["correct"] + c["wrong"]
        rate = c["wrong"] / scored if scored else 0.0
        print(f"{l:8s} {cond:10s} correct {c['correct']}  wrong {c['wrong']}  "
              f"wrong-rate {rate:.4f}  format_fail {c['format_fail']}  request_error {c['request_error']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="runner_v2.json")
    ap.add_argument("--out", default="results.jsonl")
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--model", default="qwen3:1.7b")
    ap.add_argument("--host", default="127.0.0.1:11434")
    ap.add_argument("--condition", default="plain")
    ap.add_argument("--ids", help="comma-separated case ids, for example V1w,V1d")
    ap.add_argument("--variants", help="comma-separated variants, for example mlr")
    ap.add_argument("--append-suffix", action="store_true", help="add the ANSWER instruction if q lacks it")
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--summary", action="store_true")
    args = ap.parse_args()
    if args.summary:
        return summary(args)

    with open(args.data, encoding="utf-8") as f:
        rows = json.load(f)
    if isinstance(rows, dict):
        rows = rows.get("rows") or rows.get("cases") or list(rows.values())
    need = {"id", "l", "truth", "q"}
    if not rows or not need <= set(rows[0]):
        sys.exit(f"Data rows must have {sorted(need)}. First row has: {sorted(rows[0]) if rows else 'nothing'}")
    if args.ids:
        rows = [r for r in rows if r["id"] in args.ids.split(",")]
    if args.variants:
        rows = [r for r in rows if r["l"] in args.variants.split(",")]
    if not rows:
        sys.exit("No rows match the filters.")
    if "ANSWER:" not in rows[0]["q"] and not args.append_suffix:
        print("WARNING: q has no ANSWER instruction, so format failures are likely. "
              "Use --append-suffix to add it (recorded in the settings).", file=sys.stderr)

    opts = {"temperature": 0, "seed": 1, "num_ctx": 4096, "num_predict": 512}
    settings = {**opts, "think": False, "append_suffix": args.append_suffix}
    done = {(r["run_id"], r["id"], r["l"], r["condition"])
            for r in load_results(args.out) if r["outcome"] in DONE}
    todo = [r for r in rows if (args.run_id, r["id"], r["l"], args.condition) not in done]
    print(f"{len(rows)} selected, {len(rows) - len(todo)} already done, {len(todo)} to run")

    for i, r in enumerate(todo, 1):
        q = r["q"] + (SUFFIX if args.append_suffix and "ANSWER:" not in r["q"] else "")
        reply, err, t0 = "", "", time.time()
        for attempt in range(args.retries + 1):
            try:
                reply = ask(args.host, args.model, q, opts, args.timeout)
                err = ""
                break
            except (urllib.error.URLError, TimeoutError, OSError, KeyError, ValueError) as e:
                err = f"{type(e).__name__}: {e}"
                time.sleep(2)
        got = parse(reply) if not err else None
        if err:
            outcome = "request_error"
        elif got is None:
            outcome = "format_fail"
        else:
            outcome = "correct" if abs(got - float(r["truth"])) < 1e-6 else "wrong"
        rec = {"run_id": args.run_id, "id": r["id"], "l": r["l"], "condition": args.condition,
               "model": args.model, "settings": settings, "reply": reply, "error": err,
               "parsed": got, "expected": r["truth"], "outcome": outcome,
               "latency_s": round(time.time() - t0, 2),
               "time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        with open(args.out, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"[{i}/{len(todo)}] {r['id']} {r['l']} expected {r['truth']} got {got} -> {outcome} ({rec['latency_s']}s)")


main()
