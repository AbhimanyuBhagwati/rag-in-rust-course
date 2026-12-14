"""One head, one layer norm, one feed-forward pass: real numbers for lesson 20. envs/py/bin/python video/course/trace/enc.py"""
import json, numpy as np, torch, pathlib
from transformers import AutoTokenizer, AutoModel
R = pathlib.Path(__file__).resolve().parents[3]; M = R / "models/bge-small-en-v1.5"; tok = AutoTokenizer.from_pretrained(M); m = AutoModel.from_pretrained(M, attn_implementation="eager").eval()
s = "My basement filled with water when the river came up."; e = tok(s, return_tensors="pt"); T = tok.convert_ids_to_tokens(e.input_ids[0]); out = dict(tokens=T)
with torch.no_grad():
    o = m(**e, output_hidden_states=True, output_attentions=True); A = torch.stack(o.attentions)[:, 0]; w, r, b = T.index("water"), T.index("river"), T.index("basement")
    inner = list(range(1, 12)); C = [(float(A[l, h][x][y]), l, h, T[x], T[y]) for l in range(12) for h in range(12) for x in inner for y in inner if x != y and T[x] != "." and T[y] != "."]; C.sort(reverse=True); out["strong"] = C[:25]; out["water_river"] = sorted([(float(A[l, h][w][r]), l, h) for l in range(12) for h in range(12)], reverse=True)[:6]; out["base_water"] = sorted([(float(A[l, h][b][w]), l, h) for l in range(12) for h in range(12)], reverse=True)[:6]
    v, l, h = out["base_water"][0]; L = m.encoder.layer[l]; x = o.hidden_states[l][0]; q = L.attention.self.query(x).view(13, 12, 32)[:, h]; k = L.attention.self.key(x).view(13, 12, 32)[:, h]; V = L.attention.self.value(x).view(13, 12, 32)[:, h]; raw = q[b] @ k.T; sc = raw / 32 ** .5; p = sc.softmax(-1)
    out["head"] = dict(layer=l, head=h, q=q[b][:6].tolist(), k=k[w][:6].tolist(), raw=raw.tolist(), scaled=sc.tolist(), p=p.tolist(), check=float((p - A[l, h][b]).abs().max()), unscaled=raw.softmax(-1).tolist(), att=A[l, h].tolist())
    a = L.attention.self(x[None], output_attentions=False)[0][0]; d = L.attention.output.dense(a); y = d + x; n = L.attention.output.LayerNorm(y); up = L.intermediate.dense(n); g = torch.nn.functional.gelu(up); dn = L.output.dense(g)
    out["block"] = dict(x=x[b][:5].tolist(), add=d[b][:5].tolist(), sum=y[b][:5].tolist(), mean=float(y[b].mean()), std=float(y[b].std(unbiased=False)), xn=float(x[b].norm()), dn=float(d[b].norm()), normed=n[b][:5].tolist(), alive=float((g[b] > 0.1).float().mean()), up=up[b][:5].tolist(), gelu=g[b][:5].tolist(), down_norm=float(dn[b].norm()))
    W = m.embeddings; wi, po = W.word_embeddings(e.input_ids)[0], W.position_embeddings.weight[:13]; out["emb"] = dict(word=wi[b][:5].tolist(), pos=po[b][:5].tolist(), word_norm=float(wi[b].norm()), pos_norm=float(po[b].norm()))
    def E(t): z = tok(t, return_tensors="pt"); v = m(**z).last_hidden_state[0, 0]; return v / v.norm()
    c = E(s); out["order"] = {t: float(c @ E(t)) for t in ["My river filled with water when the basement came up.", "Flood damage to your basement is not covered.", "Rising ground water in a cellar", "The premium is due on the first day of the month.", "The bank raised its interest rates."]}
    # padding: the same sentence with 5 empty slots, masked and not masked
    ids = torch.cat([e.input_ids, torch.zeros(1, 5, dtype=torch.long)], 1); mk = torch.cat([e.attention_mask, torch.zeros(1, 5, dtype=torch.long)], 1); f = lambda m_: (lambda v: v / v.norm())(m(input_ids=ids, attention_mask=m_).last_hidden_state[0, 0]); out["pad"] = dict(masked=float(c @ f(mk)), unmasked=float(c @ f(torch.ones_like(mk))))
out["nan"] = dict(min16=str(np.float32(np.finfo(np.float32).min).astype(np.float16)), zero_times=str(np.float16(0) * np.float16(-np.inf))); json.dump(out, open(R / "video/course/trace/enc.json", "w"))
for k, v in out.items(): print(k, json.dumps(v)[:900])
