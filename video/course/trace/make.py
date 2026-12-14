"""Traces that need Python: the encoder layer by layer, half precision, and the reranker's digit and centering. envs/py/bin/python video/course/trace/make.py"""
import json, numpy as np, torch, pathlib, sys
from transformers import AutoTokenizer, AutoModel
R = pathlib.Path(__file__).resolve().parents[3]; out = {}
M = R / "models/bge-small-en-v1.5"; tok = AutoTokenizer.from_pretrained(M); m = AutoModel.from_pretrained(M, attn_implementation="eager").eval()
s = "My basement filled with water when the river came up."; e = tok(s, return_tensors="pt"); T = tok.convert_ids_to_tokens(e.input_ids[0])
with torch.no_grad(): o = m(**e, output_hidden_states=True, output_attentions=True)
H = torch.stack(o.hidden_states)[:, 0]; N = H / H.norm(dim=-1, keepdim=True); w = T.index("basement"); r = T.index("water")
out["enc"] = dict(text=s, tokens=T, ids=e.input_ids[0].tolist(), shape=list(H.shape), cls=o.last_hidden_state[0, 0, :8].tolist(), norm=float(o.last_hidden_state[0, 0].norm()),
    sim_basement_water=[float(N[l, w] @ N[l, r]) for l in range(H.shape[0])], moved=[float(1 - N[l, w] @ N[0, w]) for l in range(H.shape[0])],
    cls_att=[o.attentions[l][0].mean(0)[0].tolist() for l in range(12)], params={k: sum(p.numel() for n, p in m.named_parameters() if f(n)) for k, f in dict(embeddings=lambda n: "embeddings" in n, attention=lambda n: "attention" in n, mlp=lambda n: "encoder" in n and "attention" not in n, total=lambda n: "pooler" not in n).items()})
out["pieces"] = {x: tok.tokenize(x) for x in ["basement", "deductible", "mortgagee", "ANADEFLTFUND", "109,158"]}
# half precision
f = np.float16; out["half"] = dict(max=float(np.finfo(f).max), tiny=float(np.finfo(f).tiny), near1=float(np.nextafter(f(1), f(2)) - 1), near384=float(np.nextafter(f(384), f(1e4)) - 384))
h = AutoModel.from_pretrained(M, torch_dtype=torch.float16).eval()
with torch.no_grad(): a = o.last_hidden_state[0, 0]; b = h(**e).last_hidden_state[0, 0].float(); out["half"]["cos"] = float(torch.nn.functional.cosine_similarity(a, b, dim=0)); out["half"]["max_diff"] = float((a / a.norm() - b / b.norm()).abs().max())
# reranker: digit probabilities for a few test pairs, taken from the cache of the real run
rows = []
for l in open(R / "data/cache/p4.jsonl"):
    k, v = json.loads(l)
    if len(v.get("top", [])) >= 10: rows.append(v["top"])
    if len(rows) > 400: break
def dig(t): return {x.strip(): float(np.exp(p)) for x, p in t if x.strip() in list("0123456789")}
D = [dig(t) for t in rows]; ent = [sum(p > .04 for p in d.values()) for d in D]; i = int(np.argmax(ent)); exp = lambda d: sum(int(k) * p for k, p in d.items()) / sum(d.values())
out["digit"] = dict(p=D[i], expected=exp(D[i]), top=max(D[i], key=D[i].get), n=len(D), distinct_digit=len({max(d, key=d.get) for d in D}), distinct_expected=len({round(exp(d), 4) for d in D}), hist={str(k): sum(max(d, key=d.get) == str(k) for d in D) for k in range(10)})
S = json.load(open(R / "projects/4-reranking/results/scores.json")); P = np.array([p[:3] for p in S["pairs"]]); t = np.array([p[3] for p in S["pairs"]])
# a small block of real grades: three jobs and three resumes judged together
import itertools, collections
g = {(a, b): c for a, b, c in P[t].tolist()}; L = np.array(S["scores"]["llm"]); G = {(a, b): L[i] for i, (a, b, c) in enumerate(P.tolist()) if t[i]}; byr = collections.defaultdict(set); [byr[b].add(a) for a, b in g]
best = None
for q in itertools.combinations(sorted(byr, key=lambda b: -len(byr[b]))[:60], 3):
    c = set.intersection(*(byr[b] for b in q))
    for js in itertools.combinations(sorted(c)[:8], 3):
        v = np.array([[g[j, b] for b in q] for j in js]); z = v - v.mean(1, keepdims=True) - v.mean(0) + v.mean(); sc = (len(set(v.flatten())), float(abs(z).sum()))
        if best is None or sc > best[0]: best = (sc, v.tolist(), z.tolist(), [[round(float(G[j, b]), 2) for b in q] for j in js])
out["block"] = best and dict(grades=best[1], centered=best[2], llm=best[3])
out["counts"] = dict(pairs=len(P), test=int(t.sum()), jobs=len(set(P[:, 0].tolist())), resumes=len(set(P[:, 1].tolist())))
json.dump(out, open(R / "video/course/trace/py.json", "w")); print(json.dumps({k: (v if k != "enc" else {a: b for a, b in v.items() if a != "cls_att"}) for k, v in out.items()}, indent=0)[:5200])
