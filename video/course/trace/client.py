"""Experiments with the running model server, for lessons 27 and 28. Start serving/serve.sh first. envs/py/bin/python video/course/trace/client.py"""
import json, time, pathlib, statistics as st, urllib.request, glob
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).resolve().parent; R = H.parents[2]; U = "http://127.0.0.1:8100/v1/chat/completions"; P = json.load(open(H / ".prompts.json")); T = json.load(open(H / "trip.json")); out = {}
def call(s, u, stream=False, **k):
    b = dict(model="llm", messages=[dict(role="system", content=s), dict(role="user", content=u)], max_tokens=120, temperature=0.0, seed=0, stream=stream); b.update(k)
    if stream: b["stream_options"] = {"include_usage": True}
    t = time.perf_counter(); r = urllib.request.urlopen(urllib.request.Request(U, json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=900)
    if not stream: v = json.load(r); c = v["choices"][0]; return dict(text=c["message"]["content"], why=c["finish_reason"], ms=1e3 * (time.perf_counter() - t), usage=v["usage"])
    toks = []; use = None
    for l in r:
        if not l.startswith(b"data: ") or b"[DONE]" in l: continue
        v = json.loads(l[6:]); use = v.get("usage") or use
        for c in v["choices"]:
            if c["delta"].get("content"): toks.append((c["delta"]["content"], 1e3 * (time.perf_counter() - t)))
    return dict(tokens=toks, usage=use, ms=1e3 * (time.perf_counter() - t))
call("Hi", "Say hello."); call("Hi", "Say hello again.")  # warm up
s, u = T["system"], T["user"]
out["trip"] = [call(s, u, True) for _ in range(3)]; print([(round(x["tokens"][0][1]), round(x["ms"]), x["usage"]) for x in out["trip"]], "".join(x[0] for x in out["trip"][0]["tokens"]))
w = P[53]; ask = lambda **k: call(w[0], "Explain in one sentence what a cache is.", max_tokens=60, **k)["text"]
out["repeat"] = dict(zero=[ask() for _ in range(12)], same_seed=[ask(temperature=.7, seed=1) for _ in range(12)], seeds=[ask(temperature=.7, seed=i) for i in range(12)])
with ThreadPoolExecutor(12) as e: out["repeat"]["zero_busy"] = [x.result() for x in [e.submit(ask) for _ in range(12)]]
print({k: len(set(v)) for k, v in out["repeat"].items()})
busy = lambda i: call(*P[i])["text"]; alone = [busy(i) for i in range(40, 70)]; 
with ThreadPoolExecutor(16) as e: crowd = list(e.map(busy, range(40, 70)))
out["batch_changes"] = dict(n=30, different=sum(a != b for a, b in zip(alone, crowd))); print(out["batch_changes"])
out["conc"] = []
for j, c in enumerate([1, 2, 4, 8, 16, 32]):
    # a different first line each time, so that no reply profits from an earlier run's prefix cache
    q = [(f"Run {j}. " + a, b) for a, b in P[:48]]; t = time.perf_counter()
    with ThreadPoolExecutor(c) as e: r = list(e.map(lambda x: call(*x), q))
    z = time.perf_counter() - t; m = sorted(x["ms"] for x in r); out["conc"].append(dict(c=c, s=z, rps=len(q) / z, p50=st.median(m), p95=m[int(.95 * len(m))], out_tps=sum(x["usage"]["completion_tokens"] for x in r) / z)); print(out["conc"][-1])
sch = {"type": "object", "properties": {"answer": {"type": "string", "maxLength": 200}, "found": {"type": "boolean"}, "excerpt": {"type": "integer", "minimum": 1, "maximum": 4}}, "required": ["answer", "found", "excerpt"], "additionalProperties": False}
def ok(t):
    try: v = json.loads(t)
    except Exception: return "not JSON"
    return "ok" if isinstance(v, dict) and isinstance(v.get("answer"), str) and isinstance(v.get("found"), bool) and type(v.get("excerpt")) is int and 1 <= v["excerpt"] <= 4 and set(v) == set(sch["properties"]) else "wrong fields"
X = [(a + " Reply as JSON with the fields answer (text), found (true or false), and excerpt (number of the excerpt used, 1 to 4).", b) for a, b in P[:40]]; out["schema"] = {}
for n, k in (("asked nicely", {}), ("with a schema", dict(response_format=dict(type="json_schema", json_schema=dict(name="out", schema=sch)))), ("schema, 20 tokens", dict(max_tokens=20, response_format=dict(type="json_schema", json_schema=dict(name="out", schema=sch))))):
    with ThreadPoolExecutor(8) as e: r = list(e.map(lambda x: call(*x, **k), X))
    v = [ok(x["text"]) for x in r]; out["schema"][n] = dict({w: v.count(w) for w in ("ok", "wrong fields", "not JSON")}, cut=sum(x["why"] == "length" for x in r), ms=st.median(x["ms"] for x in r), example=next((x["text"] for x, y in zip(r, v) if y != "ok"), r[0]["text"])); print(n, out["schema"][n])
n = ms = b = 0; per = {}
for f in glob.glob(str(R / "data/cache/*.jsonl")):
    k = 0
    for l in open(f):
        try: v = json.loads(l); ms += v[1]["ms"]; k += 1
        except Exception: pass
    per[pathlib.Path(f).name] = k; n += k; b += pathlib.Path(f).stat().st_size
out["cache"] = dict(replies=n, hours=ms / 3.6e6, bytes=b, files=per); print(out["cache"]); json.dump(out, open(H / "client.json", "w"))
