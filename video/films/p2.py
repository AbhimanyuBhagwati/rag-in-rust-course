from film import *
import random
R = ROOT / "projects/2-embeddings/results"; D = {k: json.loads((R / f"eval_{m}.json").read_text()) for k, m in dict(S="bge-small-en-v1.5", B="bge-base-en-v1.5", L="all-MiniLM-L6-v2").items()}; CV = json.loads((R / "curve_bge-small-en-v1.5.json").read_text())
def r5(k, w, s): return 100 * next(r for r in D[k]["rows"] if r["wording"] == w and r["system"] == s)["r5"][0]
TS = json.loads((R / "time_bge-small-en-v1.5.json").read_text())["adapter_train_s"]; p0 = lambda v: f"{v:.0f}"; GR = "#a9b1bc"; AMB = AQUA
bm = (r5("S", "close", "bm25"), r5("S", "plain", "bm25")); de = (r5("S", "close", "dense"), r5("S", "plain", "dense")); ad = r5("S", "plain", "dense+adapter"); rw = r5("S", "plain", "dense+rewrite"); bad, bde = r5("B", "plain", "dense+adapter"), r5("B", "plain", "dense")
def bubble(g, x, y, w, h, who, lines, a=1, color=WHITE, ink=INK, size=36):
    g.box(x, y, w, h, color, a, 22, None, 0, True); g.text(x + 34, y + 52, who, 27, "demi", MUTED if ink == INK else WHITE, a * (1 if ink == INK else .85))
    for i, l in enumerate(lines): g.text(x + 34, y + 108 + i * size * 1.4, l, size, "medium", ink, a)
rnd = random.Random(4); PTS = [(rnd.uniform(.04, .96), rnd.uniform(.05, .95)) for _ in range(70)]; PTS = [p for p in PTS if math.dist(p, (.72, .36)) > .13]
def field(g, x, y, w, h, a):
    g.box(x, y, w, h, WHITE, a, 18, None, 0, True); [g.dot(x + u * w, y + v * h, 9, "#c3cad3", a) for u, v in PTS]; return lambda u, v: (x + u * w, y + v * h)
# ------------------------------------------------------------------ part 1
A = Film("2a-same-claim-different-words", "Why search can't find your insurance clause, and a small fix", "#00785f", "am_michael")
A.opening("Embeddings, part 1", "Why search can’t find your insurance clause", "You tell your insurance company that your basement filled with water. Somewhere in the policy, one paragraph decides what happens next. Finding it is harder than it sounds.")
@A.scene("You say: my basement filled with water when the river came up.", "The policy says: direct physical loss by or from flood. It's about the same thing, but the two share almost no words.", "So a search that matches words has very little to match.")
def _(g, t, b):
    g.title("Two ways to say one thing"); bubble(g, 140, 280, 760, 300, "You", ["“My basement filled with", "water when the river", "came up.”"], ramp(t, b[0] + .2)); bubble(g, 1020, 280, 760, 300, "The policy", ["“…direct physical loss", "by or from flood…”"], ramp(t, b[1] + .2), "#00785f", WHITE); a = ramp(t, b[2]); g.text(960, 720, "Words in common: almost none", 46, "demi", INK, a, "c")
@A.scene("Modern search tries to get around this. A model turns every paragraph into a point on a map of meaning. Texts with similar meanings land close together.", "Your message becomes a point too. The search returns the paragraphs nearest to it.", "But these models learned from ordinary web pages. They have seen little of how a farmer's text message connects to a crop insurance rule. So your point lands in slightly the wrong place.")
def _(g, t, b):
    g.title("A map of meaning"); P = field(g, 140, 250, 1180, 660, ramp(t, .4)); a = ramp(t, b[1] + .5); q = P(.40, .62); tg = P(.72, .36); g.dot(*tg, 15, AMB, ramp(t, b[2] + 5)); g.text(tg[0] + 26, tg[1] + 10, "the right paragraph", 28, "demi", INK, ramp(t, b[2] + 5)); g.dot(*q, 16, ORANGE, a); g.text(q[0], q[1] + 52, "your message", 28, "demi", INK, a, "c"); g.dot(*q, 130 * ramp(t, b[1] + 2, 1), ORANGE, a * .7, 3)
    for i, (c, n) in enumerate((("#c3cad3", "a policy paragraph"), (ORANGE, "your message"), (AMB, "the right paragraph"))): z = [ramp(t, .8), a, ramp(t, b[2] + 5)][i]; g.dot(1390, 330 + i * 70, 12, c, z); g.text(1420, 341 + i * 70, n, 31, "medium", INK, z)
@A.scene(f"We tested this with {D['S']['clauses']:,} real paragraphs from American flood and crop insurance. An AI wrote each situation twice. Once in the policy's words. Once in everyday words.", f"With the policy's words, matching keywords found the right paragraph in its top five {p0(bm[0])} percent of the time. With everyday words, {p0(bm[1])} percent.", f"The meaning map did a bit better, but it also dropped. From {p0(de[0])} percent to {p0(de[1])}.")
def _(g, t, b):
    g.title("Same situation, different words", "Right paragraph in the top five"); g.text(140, 320, "Matching keywords", 34, "demi", INK, ramp(t, b[1])); g.bars(140, 345, 1450, [("Policy words", bm[0], GR), ("Everyday words", bm[1], ORANGE)], t, [b[1] + 1, b[1] + 7], 100, 78, label=340, h=52, size=36)
    g.text(140, 600, "Map of meaning", 34, "demi", INK, ramp(t, b[2])); g.bars(140, 625, 1450, [("Policy words", de[0], GR), ("Everyday words", de[1], ORANGE)], t, [b[2] + 2.6, b[2] + 4.4], 100, 78, label=340, h=52, size=36)
@A.scene("Here is the fix. Leave the map alone, and learn how to move the message.", "We show a small program pairs of messages and the paragraphs they belong to. It learns one rule for nudging any message toward where policy language lives.", "Then we test it on paragraphs it has never seen.")
def _(g, t, b):
    g.title("Don’t redraw the map. Move the message."); P = field(g, 140, 250, 1180, 660, ramp(t, .2)); k = ramp(t, b[0] + 2.5, 2); u, v = mix(.40, .70, k), mix(.62, .40, k); g.dot(*P(.72, .36), 15, AMB); g.text(P(.72, .36)[0] + 28, P(.72, .36)[1] + 4, "the right paragraph", 28, "demi"); g.arrow(*P(.40, .62), *P(u, v), ORANGE, 4, .5, 1, 0); g.dot(*P(u, v), 16, ORANGE); g.dot(*P(.40, .62), 14, ORANGE, .35)
    for i, (s, n) in enumerate(((b[1] + .5, "630 example situations"), (b[1] + 5, f"one rule, {D['S']['adapter_kb']} kilobytes"), (b[2], "tested on 381 new ones"))): a = ramp(t, s); g.mark(1390, 340 + i * 76, True, 20, a); g.text(1428, 352 + i * 76, n, 31, "medium", INK, a)
@A.scene(f"It worked. With everyday words, the right paragraph was in the top five {p0(ad)} percent of the time, up from {p0(de[1])}.", f"Training took about {p0(TS)} seconds on a laptop. The rule is smaller than one phone photo.", "We also tried something more popular. Asking a larger AI to rewrite each message in insurance language first. It took seconds per message, and it didn't help in our test.")
def _(g, t, b): g.title("Everyday words, new situations", "Right paragraph in the top five"); g.bars(140, 310, 1450, [("Keywords", bm[1], GR), ("Map of meaning", de[1], GR), ("Map, AI rewrites message", rw, GR), ("Map, message moved", ad, BLUE)], t, [b[0], b[0] + .5, b[2] + 3, b[0] + 2], 100, 108, label=500, h=58, size=36); a = ramp(t, b[1]); g.text(140, 820, f"Trained in {p0(TS)} seconds on a laptop", 38, "demi", INK, a)
SH = json.loads((R / "eval_shift_bge-small-en-v1.5.json").read_text()); s5 = lambda s: 100 * next(r for r in SH["rows"] if r["system"] == s)["r5"][0]
@A.scene("Then we made the test harder. A different AI wrote new messages, in its own style, like quick texts from a phone.", f"The nudge still helped, but much less. {p0(s5('dense'))} percent went up to {p0(s5('dense+adapter'))}.", "So the rule learns two things. How policy language works, and how the people in its examples talk. Teach it with messages from your own customers.")
def _(g, t, b):
    g.title("A different writer", "Right paragraph in the top five"); g.text(140, 320, "Same writer as the examples", 34, "demi", INK, ramp(t, .3)); g.bars(140, 345, 1450, [("Map of meaning", de[1], GR), ("Message moved", ad, BLUE)], t, [.4, .8], 100, 78, label=340, h=52, size=36)
    g.text(140, 600, "A different writer", 34, "demi", INK, ramp(t, b[1])); g.bars(140, 625, 1450, [("Map of meaning", s5("dense"), GR), ("Message moved", s5("dense+adapter"), BLUE)], t, [b[1] + 2.4, b[1] + 4], 100, 78, label=340, h=52, size=36)
@A.scene("Some honest limits. The test messages were written by an AI, not by real customers. And finding the right paragraph isn't the same as deciding a claim. A person should still do that.")
def _(g, t, b):
    g.title("What this doesn’t show")
    for i, (s, n) in enumerate(((1.5, "Test messages were written by an AI, not by customers"), (5.5, "Finding the clause is not deciding the claim"), (8, "Only US flood and crop insurance"))): a = ramp(t, b[0] + s); g.dot(160, 330 + i * 100, 10, INK, a); g.text(200, 345 + i * 100, n, 42, "medium", INK, a)
A.ending("When two groups use different words, teach the search to translate.", "Part 2 shows how the fix works, and how small it can get.", "So before you buy a bigger model, try teaching the one you have how your customers talk.")
# ------------------------------------------------------------------ part 2
B = Film("2b-a-small-matrix-in-rust", "How a half-megabyte matrix fixed search", "#00785f", "am_michael")
B.opening("Embeddings, part 2", "How a half-megabyte matrix fixed search", "In part one, a tiny rule moved messages closer to the right policy clause. Here is what that rule is, how we trained it, and how to store millions of clauses cheaply.")
@B.scene("An embedding is just a list of numbers. Ours has three hundred and eighty-four. Think of it as an address on the map.", "The rule is a grid of three hundred and eighty-four by three hundred and eighty-four numbers. Multiply, add the result to the original address, and you get the corrected address.", "The grid starts as all zeros. So before training, it changes nothing. It can only earn its place.")
def _(g, t, b):
    g.title("The rule is one grid of numbers"); a = ramp(t, .4); r = random.Random(2)
    for i in range(14): g.box(200, 270 + i * 40, 90, 34, blend("#e9ecf0", ORANGE, r.random()), a, 5)
    g.text(245, 890, "message", 30, "demi", INK, a, "c"); k = ramp(t, b[1] + .4); tr = ramp(t, b[2] + 4, 2)
    for i in range(14):
        for j in range(14): g.box(520 + j * 40, 270 + i * 40, 34, 34, blend("#e9ecf0", BLUE, r.random() * .9 * tr), k, 5)
    g.text(800, 890, "384 × 384 grid", 30, "demi", INK, k, "c"); g.text(405, 560, "×", 70, "demi", MUTED, k, "c"); m = ramp(t, b[1] + 4); g.arrow(1120, 545, 1290, 545, MUTED, 5, 1, m)
    for i in range(14): g.box(1330, 270 + i * 40, 90, 34, blend("#e9ecf0", AMB, r.random()), m, 5)
    g.text(1375, 890, "corrected", 30, "demi", INK, m, "c")
@B.scene("Training works like a game. Show it a message. It should pick the right clause out of all of them.", "If it picks wrong, shift the grid slightly, so that the right clause scores higher. Then show it the next one.", "We wrote the training by hand in Rust. No Python, and no machine learning framework. It runs on the normal processor.")
def _(g, t, b):
    g.title("A guessing game"); bubble(g, 140, 270, 640, 210, "Training message", ["“We stopped picking the corn", "and let it rot.”"], ramp(t, .3)); k = ramp(t, b[1] + 2, 3); L = [("Replanting payment", .74, .55), ("Late planting", .62, .46), ("Abandoned crop", .5, .86), ("Insurance dates", .4, .3), ("Written agreement", .33, .28)]
    for i, (n, u, v) in enumerate(L): a = ramp(t, b[0] + 3 + i * .25); c = BLUE if i == 2 else GR; g.text(1180, 322 + i * 92, n, 32, "demi" if i == 2 else "medium", INK, a, "r"); g.box(1210, 286 + i * 92, 560 * mix(u, v, k) * a, 52, c, a, 5)
    g.text(1210, 790, "score for each clause (illustration)", 28, "medium", MUTED, ramp(t, b[0] + 4)); a = ramp(t, b[2] + 1); g.text(140, 640, "Training code: Rust only", 38, "demi", INK, a); g.text(140, 696, "No GPU, no framework", 32, "medium", MUTED, a)
@B.scene("We also watched how many examples it needs. Twenty-five already helped.", "A few hundred helped a lot, and the line was still climbing.")
def _(g, t, b):
    g.title("How many examples does it need?", "Right clause in the top five, everyday words"); ns = sorted({r["claims"] for r in CV if r["claims"]}); ys = [100 * sum(r["r5"] for r in CV if r["claims"] == n) / 3 for n in ns]; base = 100 * CV[0]["r5"]; a = ramp(t, .2)
    P = g.axes(260, 300, 1100, 470, [(25, "25"), (100, "100"), (400, "400"), (630, "630")], [(55, "55%"), (60, "60%"), (65, "65%"), (70, "70%"), (75, "75%")], log(22, 700), lin(54, 77), "training situations", "", a); g.line(*P(22, base), *P(700, base), GR, 5, a); g.text(P(700, base)[0] + 14, P(700, base)[1] + 10, "no grid", 30, "demi", MUTED, a); k = ramp(t, b[0] + 3, 5); pts = [P(n, y) for n, y in zip(ns, ys)]; g.poly(pts, BLUE, 7, 1, k); n = int(k * (len(pts) - 1) + .001); [g.dot(*q, 11, BLUE, 1 if k else 0, 0, BG) for q in pts[:n + 1]]; g.text(pts[-1][0] + 24, pts[-1][1] + 10, "with grid", 30, "demi", INK, ramp(t, b[0] + 7.5))
@B.scene("One detail matters a lot for a fair test. Insurance policies copy paragraphs from each other, sometimes word for word.", "If one copy is in the training set and another is in the test, the score looks better than it should. So we grouped near copies into families, and kept each family on one side only.")
def _(g, t, b):
    g.title("Keep the test honest"); s = ramp(t, b[1] + 4, 1.2); cs = [BLUE, AMB, ORANGE, MAGENTA, VIOLET, YELLOW]
    for f in range(6):
        for j in range(3): x0, y0 = 480 + (f * 3 + j) % 6 * 165, 300 + (f * 3 + j) // 6 * 170; left = f in (0, 2, 3, 5); i = [0, 2, 3, 5].index(f) if left else [1, 4].index(f); x1, y1 = (190 + j * 150 + (i % 2) * 480, 360 + i // 2 * 190) if left else (1290 + j * 150, 360 + i * 190); g.page(mix(x0, x1, s), mix(y0, y1, s), 110, 140, ramp(t, .3 + (f * 3 + j) * .05), 5); g.box(mix(x0, x1, s), mix(y0, y1, s), 110, 16, cs[f] if t > b[1] else GR, ramp(t, .3 + (f * 3 + j) * .05), 6)
    g.text(640, 330, "Training", 34, "demi", INK, s, "c"); g.text(1495, 330, "Test", 34, "demi", INK, s, "c"); g.line(1190, 300, 1190, 760, FAINT, 4, s)
d1 = r5("S", "plain", "adapter 1-bit"); d8 = r5("S", "plain", "adapter int8"); d2 = r5("S", "plain", "adapter 1-bit+int8")
@B.scene("Now, storage. Normally each number takes thirty-two bits. A million clauses would need about one and a half gigabytes.", f"With eight bits per number, it's a quarter of that, and the accuracy is the same. With a single bit, it's thirty-two times smaller, but accuracy falls to {p0(d1)} percent.", "There's a neat trick. Use the one-bit version to pick a hundred candidates quickly. Then use the eight-bit version to order them. You get the full accuracy back.")
def _(g, t, b):
    g.title("How small can the map get?", "Gigabytes for one million clauses"); L = [("32 bits", 1.536, ad, GR, b[0] + 1), ("8 bits", .384, d8, BLUE, b[1]), ("1 bit", .048, d1, ORANGE, b[1] + 5), ("1 bit, then 8 bits", .432, d2, BLUE, b[2] + 2)]; g.bars(140, 330, 1150, [(n, v, c) for n, v, _, c, _ in L], t, [x[4] for x in L], None, 118, "{:.2f} GB", 360, 60, 36); g.text(1640, 290, "right in top five", 29, "medium", MUTED, ramp(t, 1), "c")
    for i, (n, v, acc, c, s) in enumerate(L): g.text(1640, 330 + i * 118 + 46, f"{acc:.0f}%", 48, "bold", ORANGE if i == 2 else INK, ramp(t, s + .6), "c")
@B.scene(f"A bigger embedding model helps too. It went from {p0(bde)} to {p0(bad)} percent with its own grid.", f"But look at this. The small model with a grid beats the big model without one, and its map is half the size.")
def _(g, t, b): g.title("Small model plus grid, or big model?", "Right clause in the top five, everyday words"); g.bars(140, 320, 1450, [("Small model", de[1], GR), ("Big model", bde, GR), ("Small model + grid", ad, BLUE), ("Big model + grid", bad, BLUE)], t, [b[0], b[0] + .6, b[1] + 1, b[0] + 2], 100, 108, label=430, h=58, size=36)
import statistics as st
EM = [json.loads(l) for l in (R / "embed.jsonl").read_text().splitlines()]; em = lambda e, k: st.median(r[k] for r in EM if r["engine"].startswith(e) and r["device"] in ("metal", "mps"))
@B.scene("So is Rust always faster? No. Turning text into points is the heavy step, and it runs on the graphics chip.", f"There, the Python library handled {p0(em('sentence', 'texts_per_s'))} texts a second, and our Rust program {p0(em('rust', 'texts_per_s'))}. Python was almost twice as fast.", f"Rust used less than half the memory, and it was ready in a fraction of a second instead of {em('sentence', 'startup_s'):.0f}. So use Rust for quick searches, and Python to process a big library once.")
def _(g, t, b):
    g.title("Where Rust lost", "Turning 4,000 texts into points on the graphics chip"); P = ("Python", "sentence"), ("Rust", "rust")
    for j, (n, k, f, s) in enumerate((("Texts per second, more is better", "texts_per_s", "{:.0f}", b[1]), ("Peak memory", "peak_rss_mb", "{:.0f} MB", b[2]), ("Seconds to start", "startup_s", "{:.1f} s", b[2] + 3))): y = 300 + j * 205; g.text(140, y, n, 32, "demi", INK, ramp(t, s)); g.bars(140, y + 22, 1300, [(a, em(e, k), GR if a == "Python" else AMB) for a, e in P], t, [s + .4, s + .8], None, 70, f, 220, 46, 34)
B.ending("Moving the question is cheaper than rebuilding the library.", "Code, data and paper: projects/2-embeddings", "The clauses never had to be processed again. Only the question moves. The paper and all the code are in the project folder.")
films = [A, B]
