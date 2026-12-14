import json, pathlib, mlx.core as mx; from mlx_lm import load
P = pathlib.Path("video/course/facts.json"); F = json.loads(P.read_text()); m, t = load("mlx-community/Qwen3-4B-Instruct-2507-4bit"); F["raw"] = {}
for p in ["The river rose overnight and my basement filled with", "The river rose overnight and my basement filled with water. I called my insurance", "Net sales are in millions. Services sold"]:
    l = m(mx.array([t.encode(p)]))[0, -1].astype(mx.float32); lp = l - mx.logsumexp(l); i = mx.argsort(-lp)[:8].tolist(); F["raw"][p] = [(t.decode([k]), round(float(lp[k]), 4), round(float(l[k]), 3)) for k in i]
P.write_text(json.dumps(F, indent=1)); print(json.dumps(F["raw"], indent=0))
