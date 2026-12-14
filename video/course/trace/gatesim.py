"""How often does each rule block the same version, and a worse one? Simulated from the measured pass rates. envs/py/bin/python video/course/trace/gatesim.py"""
import json, numpy as np, pathlib
from math import comb
R = pathlib.Path(__file__).resolve().parents[3]; P = json.load(open(R / "projects/5-evals/results/pool.json")); rate = lambda v: np.array([np.mean(q) for q in v["pass"]]); old = rate(P[0]); bad = rate(next(v for v in P if "10%" in v["config"]["name"])); rng = np.random.default_rng(0); n = len(old)
def p_shuffle(a, b, m):
    d = np.ones(1); s = 0
    for x, t in zip(a, a + b):
        if t == 0 or t == 2 * m: continue
        lo, hi = max(0, t - m), min(t, m); h = np.array([comb(m, k) * comb(m, t - k) for k in range(lo, hi + 1)], float) / comb(2 * m, int(t)); d = np.convolve(d, h); s += x - lo
    return d[int(s):].sum()
out = dict(n=n, old=float(old.mean()), bad=float(bad.mean()), sure=int(((old == 0) | (old == 1)).sum()))
for name, new in (("same", old), ("worse", bad)):
    N = 3000; ps = np.ones((N, 5)); once = np.zeros((N, 5)); w = np.ones((N, 5))
    for i in range(N):
        a = np.zeros(n, int); b = np.zeros(n, int)
        for m in range(1, 6): a += rng.random(n) < old; b += rng.random(n) < new; ps[i, m - 1] = p_shuffle(a, b, m)
    bets = np.array([.05, .1, .2, .4, .7]); W = np.ones((N, 5)); hit = np.zeros(N, bool); at = {}
    for s in range(1, 2001):
        q = rng.integers(0, n, N); x = (rng.random(N) < old[q]).astype(float) - (rng.random(N) < new[q]); W *= 1 + bets * x[:, None]; hit |= W.mean(1) >= 20
        if s in (250, 500, 1000, 2000): at[s] = float(hit.mean())
    out[name] = dict(look_05=[float((ps[:, :m] < .05).any(1).mean()) for m in range(1, 6)], look_01=[float((ps[:, :m] < .01).any(1).mean()) for m in range(1, 6)], only_last_05=float((ps[:, 4] < .05).mean()), one_run_lower=None, bet=at)
A = rng.random((20000, n)) < old; B = rng.random((20000, n)) < old; out["naive_drop"] = float((B.sum(1) < A.sum(1)).mean()); json.dump(out, open(R / "video/course/trace/gatesim.json", "w")); print(json.dumps(out, indent=1))
