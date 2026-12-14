"""Bootstrap distributions on the real paired answers of project 1, and flip patterns from project 5. Adds to facts.json."""
import json, pathlib, numpy as np
P = pathlib.Path("video/course/facts.json"); F = json.loads(P.read_text()); R = "projects/1-chunking/results/"; J = lambda f: {r["method"]: r["outcomes"] for r in json.load(open(R + f))}
a, i, f = J("qa_oracle.json"), J("qa_oracle_inline.json"), J("fresh_oracle.json"); ok = lambda o: o["verdict"] == "right"
def pairs(x, y): return [(p["filing"], ok(p), ok(q)) for p, q in zip(x, y)]
first, fresh = pairs(a["recursive"], i["bound+inline"]), pairs(f["recursive"], f["bound+inline"]); allp = first + fresh; r = np.random.default_rng(1)
def boot(p, cluster=True, n=4000):
    if cluster: g = {}; [g.setdefault(x[0], []).append(int(x[2]) - int(x[1])) for x in p]; s = np.array([[sum(v), len(v)] for v in g.values()]); k = r.integers(0, len(s), (n, len(s))); return 100 * s[k, 0].sum(1) / s[k, 1].sum(1)
    d = np.array([int(x[2]) - int(x[1]) for x in p]); return 100 * d[r.integers(0, len(d), (n, len(d)))].mean(1)
B = {}
for nm, p in (("first", first), ("fresh", fresh), ("all", allp)): d = boot(p); B[nm] = dict(mean=100 * np.mean([int(x[2]) - int(x[1]) for x in p]), lo=np.percentile(d, 2.5), hi=np.percentile(d, 97.5), hist=np.histogram(d, 36, (-4, 20))[0].tolist(), n=len(p), filings=len({x[0] for x in p}))
d = boot(allp, False); B["rows"] = [np.percentile(d, 2.5), np.percentile(d, 97.5)]; B["table"] = [[sum(1 for x in allp if x[1] == u and x[2] == v) for v in (True, False)] for u in (True, False)]
F["boot"] = B; pool = json.load(open("projects/5-evals/results/pool.json")); F["pool"] = {v["config"]["name"]: [sum(q) for q in v["pass"]] for v in pool}; P.write_text(json.dumps(F, indent=1)); print({k: (v if k != "hist" else 0) for k, v in B.items()}); print({k: (sum(v) / 16, sum(0 < x < 16 for x in v)) for k, v in F["pool"].items()})
