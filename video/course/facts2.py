"""Time to first token with a cold and a warm prefix cache, and time per output token. Adds to facts.json."""
import json, time, urllib.request, pathlib, random, statistics as st
P = pathlib.Path("video/course/facts.json"); F = json.loads(P.read_text()); W = open("projects/3-vector-search/README.md").read().split()
def run(p, n):
    r = urllib.request.Request("http://127.0.0.1:8100/v1/chat/completions", json.dumps({"model": "llm", "messages": [{"role": "user", "content": p}], "max_tokens": n, "temperature": 0, "stream": True, "ignore_eos": True}).encode(), {"Content-Type": "application/json"}); t = time.time(); ts = []
    for l in urllib.request.urlopen(r):
        if l.startswith(b"data: {") and json.loads(l[6:])["choices"] and json.loads(l[6:])["choices"][0]["delta"].get("content"): ts.append(time.time() - t)
    return ts
run("hi", 4); O = {}
for n in (500, 1000, 2000, 4000):
    c, w = [], []
    for k in range(3): random.seed(k + n); p = f"{k}{n} " + " ".join(random.choice(W) for _ in range(n)); c.append(run(p, 2)[0]); w.append(run(p, 2)[0])
    O[n] = (round(st.median(c), 3), round(st.median(w), 3))
d = run("Tell a long story.", 200); O["tpot_ms"] = round(1000 * (d[-1] - d[0]) / (len(d) - 1), 1); F["ttft"] = O; P.write_text(json.dumps(F, indent=1)); print(O)
