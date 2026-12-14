"""Second part of client.py: short prompts with long replies, and how replies differ. Adds to client.json."""
import json, time, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).resolve().parent; src = open(H / "client.py").read(); exec(src[:src.index('call("Hi"')].replace("__file__", repr(str(H / "client.py")))); D = json.load(open(H / "client.json")); D.setdefault("conc_short", [])
for j, c in [] if "conc_short" in D and D["conc_short"] else enumerate([1, 2, 4, 8, 16, 32]):
    q = [f"Write about the number {i + 100 * j} in plain words." for i in range(32)]; t = time.perf_counter()
    with ThreadPoolExecutor(c) as e: r = list(e.map(lambda x: call("You write short texts.", x, max_tokens=100), q))
    z = time.perf_counter() - t; m = sorted(x["ms"] for x in r); D["conc_short"].append(dict(c=c, s=z, rps=len(q) / z, p50=m[16], out_tps=sum(x["usage"]["completion_tokens"] for x in r) / z, prompt=r[0]["usage"]["prompt_tokens"])); print(D["conc_short"][-1])
json.dump(D, open(H / "client.json", "w")); print(json.dumps(D["repeat"], indent=0)[:2600]); tk = D["trip"][0]["tokens"]; print(len(tk), [(a, round(b)) for a, b in tk][:60])
R3 = [[call(*p)["text"] for _ in range(3)] for p in P[70:100]]; D["first_vs_later"] = dict(n=30, first_differs=sum(a != b for a, b, c in R3), later_differ=sum(b != c for a, b, c in R3)); print(D["first_vs_later"])
import re
nm = lambda s: " " + re.sub(r"[\W_]+", " ", s.lower()).strip() + " "; Q = json.load(open(R / "projects/5-evals/results/questions.json")); PO = json.load(open(R / "projects/5-evals/results/pool.json")); g = lambda v, i: sum(PO[v]["pass"][i]) / 16
D["where"] = {f"{'found' if nm(q['key']) in nm(p[1].rsplit('Question:', 1)[0]) else 'not found'}, {'passes' if g(0, i) > .5 else 'fails'}": 0 for i, (q, p) in enumerate(zip(Q, P))}
for i, (q, p) in enumerate(zip(Q, P)): D["where"][f"{'found' if nm(q['key']) in nm(p[1].rsplit('Question:', 1)[0]) else 'not found'}, {'passes' if g(0, i) > .5 else 'fails'}"] += 1
D["q58"] = {v["config"]["name"]: sum(v["pass"][58]) for v in PO}; print(D["where"], D["q58"]); json.dump(D, open(H / "client.json", "w"))
