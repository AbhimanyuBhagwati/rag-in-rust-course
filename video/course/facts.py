"""Real numbers for the basics lessons, measured on the models this repo uses. Writes video/course/facts.json."""
import json, math, urllib.request, glob, pathlib, numpy as np, torch
from transformers import AutoTokenizer, AutoModel
F = {}; Q = glob.glob(str(pathlib.Path.home() / ".cache/huggingface/hub/models--mlx-community--Qwen3-4B-Instruct-2507-4bit/snapshots/*"))[0]
tk = AutoTokenizer.from_pretrained(Q); S = "Services revenue was 109,158 million dollars."; ids = tk.encode(S); F["tokens"] = [(tk.decode([i]), i) for i in ids]
F["tok2"] = {w: [tk.decode([i]) for i in tk.encode(w)] for w in ["unbelievable", "indemnification", "109158", "reranker"]}
def chat(u, **k):
    r = urllib.request.Request("http://127.0.0.1:8100/v1/chat/completions", json.dumps({"model": "llm", "messages": [{"role": "user", "content": u}], **k}).encode(), {"Content-Type": "application/json"}); return json.load(urllib.request.urlopen(r))
p = "Finish with one word only. My basement filled with"; c = chat(p, max_tokens=1, temperature=0, logprobs=True, top_logprobs=8)["choices"][0]; F["next"] = [(x["token"], x["logprob"]) for x in c["logprobs"]["content"][0]["top_logprobs"]]; F["next_prompt"] = p
F["t0"] = [chat("Invent a name for a pet robot. Reply with the name only.", max_tokens=8, temperature=0, seed=i)["choices"][0]["message"]["content"] for i in range(6)]
F["t1"] = [chat("Invent a name for a pet robot. Reply with the name only.", max_tokens=8, temperature=1.3, seed=i)["choices"][0]["message"]["content"] for i in range(6)]
F["price"] = [(t, chat("Services sold $109,158 (in millions). " + t, max_tokens=60, temperature=0)["choices"][0]["message"]["content"]) for t in ["How much is that in dollars? Digits only."]]
M = "models/bge-small-en-v1.5"; bt = AutoTokenizer.from_pretrained(M); bm = AutoModel.from_pretrained(M, attn_implementation="eager").eval()
def emb(x):
    with torch.no_grad(): o = bm(**bt(x, return_tensors="pt", padding=True)); return torch.nn.functional.normalize(o.last_hidden_state[:, 0], dim=-1).numpy()
T = ["My basement filled with water when the river came up.", "Direct physical loss by or from flood.", "The insurer pays for hail damage to crops.", "The quarterly report is due on Friday."]; E = emb(T); F["sim_texts"] = T; F["sim"] = (E @ E.T).round(3).tolist(); F["vec"] = E[0][:8].round(3).tolist(); F["norm"] = float(np.linalg.norm(E[0]))
s = "the river bank flooded after the bank raised its rates"; x = bt(s, return_tensors="pt")
with torch.no_grad(): o = bm(**x, output_attentions=True, output_hidden_states=True)
F["att_tokens"] = bt.convert_ids_to_tokens(x["input_ids"][0]); A = torch.stack(o.attentions)[:, 0]; F["att"] = A.mean(1)[3].numpy().round(3).tolist()
i, j = 3, 7; hs = [h[0] for h in o.hidden_states]; F["bank"] = [round(float(torch.cosine_similarity(h[i], h[j], dim=0)), 3) for h in hs]; F["bank_idx"] = [F["att_tokens"][i], F["att_tokens"][j]]
F["nparams_bge"] = sum(p.numel() for p in bm.parameters())
import sys; sys.path.insert(0, "."); L = {}
for f in sorted(glob.glob("bench/llm_*.jsonl")): L[pathlib.Path(f).stem] = [json.loads(l) for l in open(f)]
F["bench"] = L; pathlib.Path("video/course/facts.json").write_text(json.dumps(F, indent=1)); F.pop("bench"); print(json.dumps(F)); print(json.dumps(L)[:3000])
