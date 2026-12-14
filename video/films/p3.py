from film import *
import random
R = ROOT / "projects/3-vector-search/results"; SW = json.loads((R / "sweep_1m.json").read_text()); ST = json.loads((R / "stress.json").read_text()); CR = json.loads((R / "cross.json").read_text()); FA = json.loads((R / "faiss.json").read_text())
rows = [r for r in SW["rows"] if r["rho"] == 0]
def get(plan, ef): return [(r["selectivity"], r["recall"], r["p50_ms"]) for r in rows if r["plan"] == plan and r["ef"] == ef]
def at(plan, ef, s): return min(get(plan, ef), key=lambda x: abs(x[0] - s))
PF, AU = get("PostFilter", 100), get("Auto", 100); V = VIOLET
rnd = random.Random(5); PT = [(rnd.gauss(.5, .22), rnd.gauss(.5, .22), rnd.random()) for _ in range(150)]; PT = [p for p in PT if .03 < p[0] < .97 and .03 < p[1] < .97]
Q = (.52, .5); ORD = sorted(range(len(PT)), key=lambda i: (PT[i][0] - Q[0]) ** 2 + (PT[i][1] - Q[1]) ** 2); OPEN = {i for i in range(len(PT)) if PT[i][2] < .1}
def cloud(g, x, y, w, h, a=1, perm=0, hit=(), k=1, r=11, judge=True):
    for i, p in enumerate(PT):
        c = blend("#9aa3b0", V if i in OPEN else "#dcdfe4", perm); g.dot(x + p[0] * w, y + p[1] * h, r * (1.25 if i in hit else 1), c, a); 
        if i in hit: g.dot(x + p[0] * w, y + p[1] * h, r + 9, (GOOD if i in OPEN else BAD) if judge else INK, a * k, 4)
    g.dot(x + Q[0] * w, y + Q[1] * h, 13, INK, a, ring=WHITE)
pc = lambda x: f"{x * 100:.0f}"
# ------------------------------------------------------------------ 1. the idea
A = Film("3a-search-with-permissions", "Search that only shows what you are allowed to see", V)
A.opening("Vector search, part 1", "Search that only shows what you’re allowed to see", "Imagine one search box over a million company documents. The catch is that nobody is allowed to read all of them.")
@A.scene("Ana works in payroll. Ben is an engineer.", "They type the same question, but they should not see the same answers.", "Getting this wrong has two faces. One is a leak: Ben reads a salary file.", "The other is quieter. Ben gets an empty page, even though good documents he can read were right there.")
def _(g, t, b):
    g.title("Same question, different answers")
    for n, (x, nm, role, c) in enumerate([(430, "Ana", "Payroll", ORANGE), (1490, "Ben", "Engineering", BLUE)]): a = ramp(t, b[0] + n * 1.2); g.person(x, 420, 130, c, a); g.text(x, 545, nm, 42, "bold", INK, a, "c"); g.text(x, 590, role, 30, "medium", MUTED, a, "c")
    a = ramp(t, b[1]); g.box(700, 330, 520, 84, WHITE, a, 42, None, 0, True); g.text(960, 384, "“pay changes this year”", 34, "medium", INK, a, "c")
    L = [("Salary bands", 0), ("Raise letter", 0), ("Pay policy", 1)]; a2 = ramp(t, b[1] + 1.3)
    for i, (n, ok) in enumerate(L): g.box(250, 640 + i * 84, 360, 68, WHITE, a2, 10, None, 0, True); g.text(280, 685 + i * 84, n, 30, "medium", INK, a2)
    k = ramp(t, b[2] + 2.6); e = ramp(t, b[3] + 1.2)
    g.box(1310, 640, 360, 68, WHITE, k * (1 - e), 10, BAD, 3); g.text(1340, 685, "Salary bands", 30, "medium", INK, k * (1 - e)); g.mark(1630, 674, False, 20, k * (1 - e)); g.text(1490, 760, "A leak", 34, "demi", BAD, k * (1 - e), "c")
    g.box(1310, 640, 360, 236, None, e, 10, "#b9bfc8", 3); g.text(1490, 745, "0 results", 38, "demi", MUTED, e, "c"); g.text(1490, 795, "But “Pay policy” is allowed", 26, "medium", MUTED, ramp(t, b[3] + 3.6), "c")
@A.scene("Here is how search by meaning works. Every document becomes a point, and similar documents sit close together.", "A question becomes a point too. The answers are its nearest neighbors.", "Now add permissions. Only the purple points are ones Ben may read.")
def _(g, t, b):
    g.title("Documents as points"); n = ramp(t, b[0] + .4, 1.4); k = ramp(t, b[1] + 1.8); cloud(g, 360, 250, 1200, 660, n, ramp(t, b[2] + 1.0, .9), ORD[:10] if t > b[1] + 1.8 and t < b[2] + .6 else (), k, judge=False)
    qa = ramp(t, b[1]); qx, qy = 360 + Q[0] * 1200, 250 + Q[1] * 660; g.line(qx + 8, qy - 12, 1290, 275, INK, 3, qa); g.box(1285, 240, 180, 56, INK, qa, 12); g.text(1375, 279, "question", 30, "demi", WHITE, qa, "c")
@A.scene("Most systems do the easy thing. Find the ten nearest, then throw away the ones Ben can't read.", f"When people can read almost everything, that works. But if Ben can read one document in a hundred, this finds only {pc(at('PostFilter', 100, .01)[1])} percent of the answers he should get.", "The search stopped too early. His documents were further out.")
def _(g, t, b):
    g.title("Find first, filter later"); near = ORD[:10]; cloud(g, 110, 260, 1000, 640, 1, 1, near if t > 1 else (), ramp(t, 1))
    a = ramp(t, b[0] + 2.8); m = sum(i in OPEN for i in near); g.text(1200, 380, "10 nearest found", 36, "medium", INK, ramp(t, 1)); g.text(1200, 436, f"{10 - m} thrown away", 36, "medium", BAD, a)
    a = ramp(t, b[1] + 4.2); g.text(1200, 640, f"{pc(at('PostFilter', 100, .01)[1])}%", 150, "bold", INK, a); g.wrap(1200, 700, "of the right answers found when a user can read 1% of documents", 32, 560, 1.35, "medium", MUTED, a)
@A.scene("We tried two better ways. The first one is a list. Each group keeps a list of its own documents, so we look only at those.", "That is perfect when the list is short, and slow when it is long.", "The second one is a walk. Start anywhere, hop from neighbor to neighbor toward the question, and check permission at every step.", "That is fast when most doors are open, and slow when nearly all of them are closed.")
def _(g, t, b):
    g.title("Two ways to search with permissions"); a = ramp(t, b[0] + .8); g.box(140, 270, 780, 620, WHITE, a, 18, None, 0, True); g.text(190, 345, "Read the list", 42, "bold", INK, a)
    for i in range(8): k = ramp(t, b[0] + 3.5 + i * .25, .4); g.box(190, 390 + i * 46, 320 * k, 28, V, a, 5)
    g.text(190, 830, "Great for short lists", 32, "medium", MUTED, ramp(t, b[1]))
    a = ramp(t, b[2]); g.box(1000, 270, 780, 620, WHITE, a, 18, None, 0, True); g.text(1050, 345, "Walk the map", 42, "bold", INK, a); N = [(1080, 740), (1180, 620), (1300, 690), (1390, 560), (1500, 640), (1590, 500), (1690, 440)]; O = [1, 0, 1, 1, 0, 1, 1]
    for u, v in [(0, 1), (0, 2), (1, 3), (2, 4), (3, 5), (4, 5), (3, 4), (5, 6)]: g.line(*N[u], *N[v], FAINT, 4, a)
    g.poly([N[0], N[1], N[3], N[5], N[6]], V, 7, a, ramp(t, b[2] + 1.8, 3.2))
    for n, o in zip(N, O): g.dot(*n, 20, V if o else "#c9ced6", a, ring=WHITE)
    g.dot(1730, 400, 14, INK, a); g.text(1050, 830, "Great when most doors are open", 32, "medium", MUTED, ramp(t, b[3]))
@A.scene("So which one should run? We count how many documents this person can read, which takes a few additions.", "Below a certain number, read the list. Above it, walk the map.", "A simple formula gives that number, and it held at every size we tested.")
def _(g, t, b):
    g.title("Pick the right one for each person"); x, y, w, h = 300, 330, 1300, 470; P = g.axes(x, y, w, h, [(.001, "0.1%"), (.01, "1%"), (.1, "10%"), (1, "100%")], [(.05, "0.05 ms"), (1, "1 ms"), (20, "20 ms")], log(.001, 1), log(.05, 60), "Share of documents this person can read", "Time per search", ramp(t, .2))
    S = [P(s, v) for s, _, v in get("Scan", 0) if s > .0009]; I = [P(s, v) for s, _, v in get("InFilter", 100) if s > .009]; g.poly(S, ORANGE, 6, 1, ramp(t, b[0] + .6, 1.4)); g.poly(I, BLUE, 6, 1, ramp(t, b[0] + 1.6, 1.4)); c = next(r["crossover"] for r in CR if r["n"] == 1000000 and r["ef"] == 100); X = P(c, 1)[0]
    a = ramp(t, b[1]); g.line(X, y, X, y + h, INK, 3, a); g.box(x, y + h + 4, X - x, 10, ORANGE, a, 4); g.box(X, y + h + 4, x + w - X, 10, BLUE, a, 4); g.text(X - 24, y + 40, "Read the list", 34, "demi", INK, a, "r"); g.text(X + 24, y + 40, "Walk the map", 34, "demi", INK, a)
    g.text(X + 24, y + h - 34, f"They cross at {c * 100:.1f}% in a library of 1 million", 28, "medium", MUTED, ramp(t, b[2]))
@A.scene(f"Back to Ben, who can read one percent. Instead of {pc(at('PostFilter', 100, .01)[1])} percent of his answers, he now gets {pc(at('Auto', 100, .01)[1])} percent, in under a thousandth of a second.", f"Then we stressed it. A hundred thousand users, one minute, access being removed the whole time. {ST['results_checked'] / 1e6:.1f} million results checked.", "Leaks found: zero.")
def _(g, t, b):
    g.title("What changed for Ben"); v = at("PostFilter", 100, .01)[1] * 100, at("Auto", 100, .01)[1] * 100; g.bars(140, 290, 1300, [("Find, then filter", v[0], "#a9b1bc"), ("Pick per person", v[1], V)], t, [b[0] + 1, b[0] + 4.5], 100, 100, label=400, h=52, size=36)
    a = ramp(t, b[1]); 
    for i, (n, l) in enumerate([("100,000", "users"), (f"{ST['revocations']:,}", "permissions removed"), (f"{ST['results_checked'] / 1e6:.1f} million", "results checked")]): q = ramp(t, b[1] + .3 + i * 1.5); g.text(140 + i * 480, 660, n, 62, "bold", INK, q); g.text(140 + i * 480, 712, l, 32, "medium", MUTED, q)
    a = ramp(t, b[2]); g.text(1600, 660, "0", 110, "bold", GOOD, a); g.text(1600, 712, "leaks", 32, "medium", MUTED, a)
A.ending("Check permission during the search, not after it.", "Part 2 shows how it was built and measured.", "So the lesson is simple. Check permission while you search, not after. In part two, we'll look at how it was built, and how it fits in a laptop's memory.")
# ------------------------------------------------------------------ 2. how it works
B = Film("3b-how-the-search-was-built", "Building permission-aware search in Rust", V)
B.opening("Vector search, part 2", "Building permission-aware search in Rust", "In part one, we searched a million documents and showed each person only what they can read. Here is how it works inside.")
MB = lambda x: x / 1e6; i8, bt, gr = MB(SW["int8_bytes"]), MB(SW["binary_bytes"]), MB(SW["graph_bytes"])
@B.scene("Start with memory. Each document is a list of three hundred and eighty-four numbers. Stored the usual way, a million of them need one and a half gigabytes.", f"We store each number in one byte instead of four. That alone saves three quarters. The map of neighbors adds {gr:.0f} megabytes, and all the permissions add only twenty.", "The saving comes from the smaller numbers, not from the language. The same trick in a C plus plus library gets close to the same size.")
def _(g, t, b):
    g.title("Memory for 1 million documents"); s = 1300 / 1700
    g.text(140, 330, "Usual format, vectors only", 32, "medium", MUTED, ramp(t, .4)); g.box(140, 355, 1536 * s * ramp(t, b[0] + 2, 1.4), 70, "#a9b1bc", 1, 6); g.text(160 + 1536 * s, 403, "1,536 MB", 38, "demi", INK, ramp(t, b[0] + 3.4))
    P = [("Vectors, 1 byte each", i8, V), ("1-bit sketch", bt, MAGENTA), ("Map of neighbors", gr, AQUA), ("Permissions", 20, ORANGE)]; x = 140; g.text(140, 520, "Ours, everything included", 32, "medium", MUTED, ramp(t, b[1]))
    for i, (n, v, c) in enumerate(P): k = ramp(t, b[1] + .6 + i * 1.6, .8); g.box(x, 545, max(0, v * s * k - 3), 70, c, 1, 4); g.dot(152, 680 + i * 48, 11, c, k); g.text(180, 691 + i * 48, f"{n}, {v:.0f} MB", 30, "medium", INK, k); x += v * s
    g.text(x + 20, 593, f"{i8 + bt + gr + 20:.0f} MB", 38, "demi", INK, ramp(t, b[1] + 6)); a = ramp(t, b[2]); g.box(980, 665, 780, 190, WHITE, a, 16, None, 0, True); g.wrap(1020, 725, f"FAISS, a C++ library, with the same one-byte vectors: {FA['info']['faiss HNSW int8']['index_mb']:.0f} MB without permissions or the sketch.", 30, 700, 1.4, "medium", INK, a)
@B.scene("Next, permissions. A person is a set of groups: a thousand on-off switches, which is only one hundred and twenty-eight bytes.", "A document lists the groups that may read it, and the groups that may not. One small function compares the two, and deny always wins.", "Every result passes through that one function. If someone loses access, their very next search uses the new switches.")
def _(g, t, b):
    g.title("One function decides"); a = ramp(t, .3); g.person(260, 400, 120, BLUE, a); g.text(260, 520, "Ben", 36, "bold", INK, a, "c"); r = random.Random(3); on = [r.random() < .2 for _ in range(96)]
    for i in range(96): off = i == 37 and t > b[2] + 4.5; on[37] = True; g.box(400 + i % 16 * 40, 330 + i // 16 * 40, 32, 32, (ORANGE if off else V) if on[i] and not off else "#dfe3e8", ramp(t, b[0] + 1 + i * .02, .2), 6)
    g.text(400, 620, "1,024 group switches, 128 bytes", 28, "medium", MUTED, ramp(t, b[0] + 2.5)); a = ramp(t, b[1]); g.page(1240, 310, 220, 280, a); g.text(1500, 370, "may read", 28, "medium", MUTED, a); g.chip(1500, 390, "engineering", V, a); g.text(1500, 490, "may not read", 28, "medium", MUTED, a); g.chip(1500, 510, "contractors", "#6b7280", a)
    a = ramp(t, b[1] + 5.5); g.box(400, 700, 1260, 150, "#16181d", a, 16); g.text(440, 765, "fn can_read(user, doc) -> bool {", 33, "regular", "#c8d3e0", a, fam="Menlo"); g.text(440, 815, "    allow(doc) meets user  &&  deny(doc) does not }", 33, "regular", WHITE, a, fam="Menlo")
@B.scene("Now the choice between reading the list and walking the map. Reading a list costs one check per document.", "Walking has to visit more and more closed doors as access shrinks, so its cost goes up as access goes down.", "Set the two costs equal, and you get a square root rule. Twelve, times the search width, times the number of documents, under a square root.", "We measured that constant at four library sizes and three search widths. It stayed between about twelve and fifteen.")
def _(g, t, b):
    g.title("A rule for when to switch"); g.text(140, 330, "List", 36, "bold", INK, ramp(t, .6)); g.text(300, 330, "cost  =  documents you can read", 36, "medium", INK, ramp(t, b[0] + 3)); g.text(140, 400, "Walk", 36, "bold", INK, ramp(t, b[1])); g.text(300, 400, "cost  =  12 × width × library ÷ documents you can read", 36, "medium", INK, ramp(t, b[1] + 2)); a = ramp(t, b[2] + 2.5); g.box(140, 450, 900, 110, V, a, 16); g.text(590, 520, "switch at  √( 12 × width × library )", 42, "demi", WHITE, a, "c")
    a = ramp(t, b[3]); P = g.axes(300, 660, 1300, 200, [(125000, "125K"), (250000, "250K"), (500000, "500K"), (1000000, "1M documents")], [(.02, "2%"), (.05, "5%"), (.15, "15%")], log(110000, 1100000), log(.02, .15), "", "Share of the library where the two costs meet", a)
    for ef, c in ((50, AQUA), (100, V), (200, ORANGE)):
        L = [P(n, math.sqrt(12 * ef / n)) for n in (125000, 250000, 500000, 1000000)]; g.poly(L, c, 3, .6 * a, ramp(t, b[3] + .6, 1.5)); [g.dot(*P(r["n"], r["crossover"]), 11, c, ramp(t, b[3] + 1.6 + i * .2, .3), ring=BG) for i, r in enumerate([r for r in CR if r["ef"] == ef])]; g.text(L[-1][0] + 60, L[-1][1] + 9, f"width {ef}", 27, "medium", MUTED, a)
w1 = [r["worst_ms"] for r in CR if r["ef"] == 100]
@B.scene("This is the quality of the answers as access shrinks. The gray line is find first, filter later. It falls apart.", "The purple line is ours. It stays flat, because it never stops until it has enough documents the person can actually read.", "The price is time. The worst case is right at the switch point, a few thousandths of a second.")
def _(g, t, b):
    g.title("Answers found, as access shrinks"); P = g.axes(330, 300, 1150, 500, [(.0001, "0.01%"), (.001, "0.1%"), (.01, "1%"), (.1, "10%"), (1, "100%")], [(0, "0%"), (.5, "50%"), (1, "100%")], log(.0001, 1), lin(0, 1), "Share of documents this person can read", "Right answers found", ramp(t, .2)); f = lambda L: [P(s, r) for s, r, _ in reversed(L)]
    g.poly(f(PF), "#8d96a3", 7, 1, ramp(t, b[0] + 2, 2)); g.poly(f(AU), V, 7, 1, ramp(t, b[1], 2)); a = ramp(t, b[0] + 3.5); g.text(1510, P(1, .8)[1] + 10, "Find, then filter", 32, "medium", MUTED, a); g.text(1510, P(1, .97)[1] - 10, "Pick per person", 32, "demi", INK, ramp(t, b[1]))
    m = max(AU, key=lambda r: r[2]); X, Y = P(m[0], m[1]); a = ramp(t, b[2]); g.dot(X, Y, 14, V, a, ring=BG); g.line(X, Y + 24, X, Y + 90, MUTED, 3, a); g.text(X + 10, Y + 132, f"slowest point: {m[2]:.1f} ms", 32, "demi", INK, a, "r")
def fp(n, s): return min([r for r in FA["rows"] if r["system"] == n], key=lambda r: abs(r["selectivity"] - s))
F1 = fp("faiss HNSW int8 ef1000", .001); M1 = at("Auto", 100, .001); F2 = fp("faiss HNSW int8 ef1000", .19); M2 = at("Auto", 100, .19)
@B.scene("How does it compare with FAISS, the library many people use? We gave FAISS the same data, and even a head start: we did not count the time to prepare its permission lists.", f"For someone who can read one document in a thousand, its wide search finds {pc(F1['recall'])} percent of the answers. Ours finds {pc(M1[1])}, and is much faster.", "For someone who can read a fifth of everything, the two are about equally good. So the gain is for people whose access is limited.")
def _(g, t, b):
    g.title("Compared with FAISS"); 
    for j, (x, h, f, m, k) in enumerate([(140, "Can read 0.1%", F1, M1, b[1]), (1010, "Can read 19%", F2, M2, b[2])]):
        a = ramp(t, k); g.box(x, 260, 770, 560, WHITE, a, 18, None, 0, True); g.text(x + 45, 335, h, 40, "bold", INK, a); g.bars(x + 30, 400, 620, [("FAISS", f["recall"] * 100, "#a9b1bc"), ("Ours", m[1] * 100, V)], t, [k + .8, k + 2.2], 100, 90, label=150, h=46); g.text(x + 45, 660, "Right answers found", 27, "medium", MUTED, a); q = ramp(t, k + 3); g.text(x + 45, 745, f"FAISS {f['p50_ms']:.1f} ms,  ours {m[2]:.2f} ms", 34, "demi", INK, q); g.text(x + 45, 785, "typical time per search", 27, "medium", MUTED, q)
@B.scene("Finally, what happens when it grows? The worst-case time follows the same square root, so a library one hundred times bigger is only about ten times slower.", "That is a projection, not a test. We measured up to one million.", f"On this laptop, it answered {round(ST['qps'], -2):,.0f} searches a second, while we kept removing people's access. Nothing leaked.")
def _(g, t, b):
    c = 12; base = w1[-1]; g.title("Growing the library"); P = g.axes(330, 300, 1150, 500, [(125000, "125K"), (1e6, "1M"), (1e7, "10M"), (1e8, "100M documents")], [(1, "1 ms"), (3, "3 ms"), (10, "10 ms"), (30, "30 ms")], log(110000, 1.2e8), log(.5, 40), "", "Slowest typical search", ramp(t, .2)); M = [P(r["n"], r["worst_ms"]) for r in CR if r["ef"] == 100]; g.poly([M[-1], P(1e8, base * 10)], V, 4, .4, ramp(t, b[0] + 3, 2)); g.poly(M, V, 7, 1, ramp(t, b[0] + .8, 1.5)); [g.dot(*q, 12, V, ramp(t, b[0] + 1 + i * .3, .3), ring=BG) for i, q in enumerate(M)]
    a = ramp(t, b[1]); q = P(1e7, base * 10 ** .5); g.text(q[0] + 30, q[1] + 60, "projected, not measured", 30, "medium", MUTED, a); g.text(M[-1][0] - 30, M[-1][1] - 40, "measured", 30, "medium", MUTED, a, "r")
B.ending("Count what a person can read, then choose how to search.", "Code, data and paper: projects/3-vector-search", "Count what a person can read, choose how to search, and let one small function guard every result. The paper and all the code are in the project folder.")
films = [A, B]
