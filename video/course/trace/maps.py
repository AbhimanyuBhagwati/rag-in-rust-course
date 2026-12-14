"""Real 2-D maps (principal components) of the neighborhoods in graph.json. envs/py/bin/python video/course/trace/maps.py"""
import json, numpy as np, pathlib
R = pathlib.Path(__file__).resolve().parents[3]; G = json.load(open(R / "video/course/trace/graph.json")); B = np.memmap(R / "data/wiki/base.vec", np.float32, "r", 16).reshape(-1, 384); Q = np.memmap(R / "data/wiki/queries.vec", np.float32, "r", 16).reshape(-1, 384)
T = [json.loads(l)[0] for l in open(R / "data/wiki/titles.jsonl")][:100000]
def flat(V, c): X = V - c; u, s, vt = np.linalg.svd(X - X.mean(0), full_matrices=False); return X @ vt[:2].T, float((s[:2] ** 2).sum() / (s ** 2).sum())
I = G["insert"]; me = I["node"][0]; ids = [i for i in I["candidates"] if i != me][:120]; P, v = flat(np.array(B[ids]), B[me]); P = P / abs(P).max()
out = dict(insert=dict(me=me, share=v, nodes=[[i, T[i], round(float(x), 4), round(float(y), 4)] for i, (x, y) in zip(ids, P)]))
out["walks"] = []
for w in G["walks"]:
    S = w["one"]["steps"]; n = [s[5] for s in S]; out["walks"].append(dict(access=w["access"], ids=n, titles=[T[i] for i in n[:400]]))
allid = sorted({i for w in out["walks"] for i in w["ids"]}); P, v = flat(np.array(B[allid]), Q[30]); P = P / abs(P).max(); pos = {i: p for i, p in zip(allid, P)}
for w in out["walks"]: w["xy"] = [[round(float(z), 4) for z in pos[i]] for i in w["ids"]]; del w["ids"]
json.dump(out, open(R / "video/course/trace/maps.json", "w")); print("insert share", out["insert"]["share"], "walk share", v, len(allid))
