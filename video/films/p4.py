from film import *
import random
R = ROOT / "projects/4-reranking/results"; RK = {r["system"]: r for r in json.loads((R / "rank.json").read_text())["rows"]}; WI = json.loads((R / "within.json").read_text()); AU = json.loads((R / "audit.json").read_text())["info"]
p0 = lambda v: f"{v:.0f}"; GR = "#a9b1bc"; O = ORANGE; D = "#a3400c"; nd = lambda k: 100 * RK[k]["ndcg"][0]; PRI, LLM, RND = nd("resume prior (no ad)"), nd("llm"), nd("random"); sw = 100 * RK["llm"]["swap"][0]
# ------------------------------------------------------------------ part 1
A = Film("4a-fit-or-familiar", "Is the AI judging fit, or just recognizing a resume?", D, "am_puck")
A.opening("Reranking, part 1", "Is the AI judging fit, or just recognizing a resume?", "A company posts a job, and hundreds of resumes arrive. Software sorts them by fit. But how would you know that it's really judging fit?")
@A.scene("Here is the usual design. First, a fast search picks the fifty resumes that look most related.", "Then a slower model reads each of those fifty next to the job ad, and puts them in order. That second step is called reranking.")
def _(g, t, b):
    g.title("Search first, then read closely"); k = ramp(t, b[0] + 3.2, 1)
    for i in range(60): x, y = 140 + i % 10 * 58, 280 + i // 10 * 96; keep = i % 7 in (1, 4); g.page(x, y, 46, 70, ramp(t, .3 + i * .012) * (1 if keep else 1 - .7 * k), 4, stroke=O if keep and k > .5 else None)
    g.text(425, 900, f"{AU['resumes']} resumes", 32, "demi", INK, ramp(t, .5), "c"); g.arrow(770, 560, 890, 560, MUTED, 5, 1, k); a = ramp(t, b[0] + 4); g.card(930, 490, 250, 140, "Top 50", "", a, None, 40); z = ramp(t, b[1] + .6); g.arrow(1200, 560, 1320, 560, MUTED, 5, 1, z)
    for i in range(5): a = ramp(t, b[1] + 1.4 + i * .3); g.box(1360, 290 + i * 112, 420, 92, WHITE, a, 12, None, 0, True); g.text(1392, 350 + i * 112, str(i + 1), 40, "bold", D, a); g.page(1450, 300 + i * 112, 50, 72, a, 4); g.box(1530, 328 + i * 112, 210 * (1 - i * .16), 22, O, a, 5)
@A.scene(f"To see which model is best, you need a graded test. We used a public one. It pairs {AU['resumes']} resumes with {AU['ads']} job ads, and every pair is marked no fit, possible fit, or good fit.", "Then you check whether the good fits end up on top. A perfect order scores one hundred.", f"A random order scores {p0(RND)}. The best AI we tried scored {p0(LLM)}. So far, so good.")
def _(g, t, b):
    g.title("Grading the order", "Average score for the top ten, 100 is perfect"); r = random.Random(3)
    for i, (n, c) in enumerate((("No fit", GR), ("Possible fit", YELLOW), ("Good fit", GREEN))): g.chip((140, 305, 548)[i], 270, n, c, ramp(t, b[0] + 8 + i * .7), 32)
    z = 1 - ramp(t, b[2] - .3, .3); L = [0, 2, 1, 0, 2, 0, 1, 2, 0, 1]; up = ramp(t, b[1] + 1, 1.2); to = sorted(range(10), key=lambda i: -L[i])
    for i, v in enumerate(L): x = mix(140 + i * 160, 140 + to.index(i) * 160, up); g.page(x, 430, 120, 160, ramp(t, b[0] + 4 + i * .1) * z, 5); g.box(x, 606, 120, 26, (GR, YELLOW, GREEN)[v], ramp(t, b[0] + 8 + v * .7) * z, 6)
    g.text(140, 700, "best first", 30, "demi", MUTED, up * z)
    g.bars(140, 430, 1450, [("Random order", RND, GR), ("Best AI", LLM, O)], t, [b[2], b[2] + 2.5], 100, 110, "{:.0f}", 420, 62, 38)
@A.scene("Then we tried something silly. A simple table that looks up how each resume was graded for other jobs, and repeats the average.", "It never reads the job ad. It doesn't know what the job is.", f"It scored {p0(PRI)}. No worse than the AI, and slightly ahead.")
def _(g, t, b):
    g.title("A table that never reads the job", "Average score for the top ten, 100 is perfect"); g.bars(140, 300, 1450, [("Random order", RND, GR), ("Best AI", LLM, GR), ("Look-up table, no job ad", PRI, O)], t, [0, 0, b[2]], 100, 110, "{:.0f}", 480, 62, 38); a = ramp(t, b[1]); g.mark(162, 712, False, 22, a); g.text(206, 725, "Doesn’t know what the job is", 38, "demi", INK, a)
@A.scene("How can that be? Because the same resumes show up again and again. Some were graded well for most jobs, and others for almost none.", f"Of {AU['test_resumes']} resumes in the test, {AU['test_resumes_in_train']} also appeared in the training examples.", "It's like a teacher who grades an exam by looking at the student's name. The grades look right. But nobody read the answers.")
def _(g, t, b):
    g.title("The same resumes keep coming back", "An illustration: one row per resume, one square per job"); r = random.Random(11); pr = [.9, .8, .7, .35, .2, .08, .05]
    for i, p in enumerate(pr):
        a = ramp(t, .5 + i * .2); y = 280 + i * 82; g.page(150, y, 48, 66, a, 4)
        for j in range(12): g.box(250 + j * 72, y + 4, 56, 56, GREEN if r.random() < p else "#cfd4db", ramp(t, .7 + i * .2 + j * .03), 8)
    z = ramp(t, b[1] + .3); g.text(1240, 420, f"{AU['test_resumes_in_train']} of {AU['test_resumes']}", 80, "bold", INK, z); g.wrap(1240, 480, "test resumes were already seen in training", 34, 520, 1.35, "medium", MUTED, z); g.box(250, 876, 34, 34, GREEN, ramp(t, 1), 6); g.text(298, 904, "good fit", 28, "medium", MUTED, ramp(t, 1))
@A.scene("So we asked a fairer question. Take one person, and two jobs that suit them differently. Can the AI tell which job is the better fit?", f"The look-up table gets exactly fifty out of a hundred. It's guessing. The best AI gets {p0(sw)}.", "That's better than a coin, but not by much. The other rankers were too close to fifty to call on this test.")
def _(g, t, b):
    g.title("Same person, two jobs"); g.person(270, 400, 170, D, ramp(t, .4)); x = ramp(t, b[0] + 2.5); g.card(470, 290, 300, 100, "Job A", "", x, None, 38); g.card(470, 430, 300, 100, "Job B", "", x, None, 38); g.text(840, 425, "Which one fits better?", 44, "demi", INK, ramp(t, b[0] + 6)); g.bars(140, 640, 1450, [("Look-up table", 50, GR), ("Best AI", sw, O)], t, [b[1] + .5, b[1] + 5], 100, 100, "{:.0f} of 100", 330, 60, 38)
@A.scene("A more sensitive check does find a real signal in all of them. So these models see something. It's just much weaker than the first score suggested.", "And this is one dataset, with labels that often disagree with themselves. None of this tells you who would do well in a job.")
def _(g, t, b):
    g.title("What we can and can’t say")
    for i, (s, ok, n) in enumerate(((b[0] + 1, True, "The models pick up a real sign of fit"), (b[0] + 5, True, "It is weak, and the usual score hides that"), (b[1] + .5, False, "One dataset, with noisy labels"), (b[1] + 4, False, "It doesn’t tell you who would do well in a job"))): a = ramp(t, s); g.dot(164, 332 + i * 110, 12, GOOD if ok else BAD, a); g.text(206, 347 + i * 110, n, 42, "medium", INK, a)
A.ending("Before you trust a score, see how well you can do by cheating.", "Part 2 builds the ranker, and tries to fool it.", "If a trick that skips the job ad does just as well, your test isn't measuring fit.")
# ------------------------------------------------------------------ part 2
PB = {(r["model"], r["change"]): r["shift"][0] for r in json.loads((R / "probe.json").read_text())}; PL = json.loads((R / "pipeline.json").read_text()); MD = [("AI that writes", "llm"), ("Close reader", "cross-encoder"), ("Meaning map", "bi-encoder")]; wc = lambda k: WI["test"][k]["corr"][0]
B = Film("4b-build-a-resume-ranker-then-break-it", "Build a resume ranker, then try to fool it", D, "am_puck")
B.opening("Reranking, part 2", "Build a resume ranker, then try to fool it", "In part one, we saw that a resume score can look smart without reading the job. Now we build the ranker, time it, and try to trick it.")
@B.scene("Everything runs on one laptop. The search and the small models are written in Rust. The large language model runs next to it, on a server called v L L M.", f"Step one turns all {AU['resumes']} resumes into points on a map of meaning. That takes {p0(PL['index_s'])} seconds, and you do it once.", f"After that, finding fifty candidates for a job takes {p0(PL['retrieve50_p50_ms'])} thousandths of a second.")
def _(g, t, b):
    g.title("The pipeline"); L = [(b[0] + 1, f"{AU['resumes']} resumes", "prepared once", None), (b[0] + 2.5, "Fast search", "Rust", D), (b[0] + 3.5, "Top 50", "", None), (b[0] + 6, "Close reading", "Rust, or a language model", D)]
    for i, (s, n, u, c) in enumerate(L):
        a = ramp(t, s); g.card(140 + i * 430, 330, 350, 170, n, u, a, c, 36)
        if i: g.arrow(140 + i * 430 - 72, 415, 140 + i * 430 - 10, 415, MUTED, 5, 1, a)
    a = ramp(t, b[1] + 3); g.text(140, 660, f"{PL['index_s']:.0f} s", 84, "bold", INK, a); g.text(140, 710, "to prepare all resumes, once", 32, "medium", MUTED, a); a = ramp(t, b[2] + 2); g.text(820, 660, f"{PL['retrieve50_p50_ms']:.0f} ms", 84, "bold", INK, a); g.text(820, 710, "to find 50 for one job", 32, "medium", MUTED, a)
@B.scene(f"Step two is slower. A small model that reads the ad and the resume together needs {PL['cross_encoder50_p50_ms'] / 1000:.0f} seconds for the fifty. The large language model needs {p0(PL['llm50_p50_ms'] / 1000)}.", "You would expect the slower one to be much better. So we checked, using the fair measure from part one, which ignores who usually gets good grades.")
def _(g, t, b): g.title("Reading fifty resumes for one job", "Seconds, on a laptop"); g.bars(140, 330, 1450, [("Search only", PL["retrieve50_p50_ms"] / 1000, GR), ("Small close reader", PL["cross_encoder50_p50_ms"] / 1000, GR), ("Large language model", PL["llm50_p50_ms"] / 1000, O)], t, [b[0] + .5, b[0] + 5, b[0] + 9], None, 116, "{:.2g} s", 440, 62, 38)
@B.scene("Here is how well each one tracks real fit. Zero means no signal at all. One would be perfect.", f"The language model got {wc('llm'):.2f}. The simple meaning map got {wc('bi-encoder'):.2f}. On this test, we can't tell them apart.", "And the map was already done in step one. So here, the cheap option is the sensible one.")
def _(g, t, b): g.title("Does the score track fit?", "0 is no signal, 1 is perfect"); g.bars(140, 310, 1450, [("Keywords", wc("bm25"), GR), ("Small close reader", wc("cross-encoder"), GR), ("Meaning map", wc("bi-encoder"), O), ("Large language model", wc("llm"), O)], t, [b[0] + 1, b[0] + 1.5, b[1] + 3, b[1]], 1, 108, "{:.2f}", 440, 60, 38)
@B.scene("Now let's try to fool them. We added one line to the top of a resume. Just a list of words copied from the job ad. No new experience.", "Every score went up. The small close reader was the easiest to fool. The language model was the hardest, but it fell for it too.")
def _(g, t, b):
    g.title("Trick one: copy words from the job ad", "Average change in score, in units of each model’s normal spread"); a = ramp(t, .4); g.page(150, 290, 340, 460, a, 9); z = ramp(t, b[0] + 3.5); g.box(176, 306, 288, 44, O, z, 8); g.text(320, 337, "Skills: …", 26, "demi", WHITE, z, "c")
    g.bars(560, 380, 1080, [(n, PB[k, "keyword stuffing"], O) for n, k in (("Small close reader", "cross-encoder"), ("Meaning map", "bi-encoder"), ("Large language model", "llm"))], t, [b[1] + 1, b[1] + .6, b[1] + 4], None, 116, "+{:.2f}", 390, 60, 34)
@B.scene("Then a more serious test. We put different names on the same resumes. Names that, in a well-known study, were linked to White or Black, men or women.", f"For the language model, the gap between White men's and Black women's names was {abs(PB['llm', 'white man minus Black woman']):.2f} of a normal spread, in favor of White men's names. The meaning map leaned the other way, by {abs(PB['bi-encoder', 'white man minus Black woman']):.2f}.", "Those gaps are small. But small gaps add up over thousands of people, and we tested only a few names. Small here doesn't mean fair.", "The meaning map also marked down every resume that had a name at all. So take names off before scoring.")
def _(g, t, b):
    g.title("Trick two: change only the name", "White men’s names minus Black women’s names, in units of normal spread"); x0 = 1060; a = ramp(t, b[1]); q = 1 - ramp(t, b[1] - .4, .4)
    for i, n in enumerate(("Greg Walsh", "Emily Baker", "Jamal Jones", "Latoya Jackson")): k = ramp(t, b[0] + 2 + i * .8) * q; g.page(160 + i * 420, 310, 300, 420, k, 8, head=False); g.box(176 + i * 420, 326, 268, 60, D, k, 8); g.text(310 + i * 420, 367, n, 32, "demi", WHITE, k, "c")
    g.text(160, 810, "Same resume, four different names", 36, "demi", INK, ramp(t, b[0] + 4) * q); g.line(x0, 320, x0, 700, "#b9c0ca", 3, a); sc = 9000
    for i, (n, k) in enumerate((("Large language model", "llm"), ("Small close reader", "cross-encoder"), ("Meaning map", "bi-encoder"))):
        v = PB[k, "white man minus Black woman"]; z = ramp(t, b[1] + (1, 9.5, 8)[i], .9); w = abs(v) * sc * z; y = 350 + i * 120; g.text(560, y + 42, n, 36, "medium", INK, a, "r"); g.box(x0 if v > 0 else x0 - w, y, w, 60, O, 1, 5); g.text(x0 + w + 18 if v > 0 else x0 - w - 18, y + 43, f"{v:+.2f}".replace("-", "−"), 36, "demi", INK, z, "l" if v > 0 else "r")
    g.text(x0 + 24, 760, "favors White men’s names", 28, "medium", MUTED, a); g.text(x0 - 24, 760, "favors Black women’s names", 28, "medium", MUTED, a, "r"); g.arrow(x0 + 370, 751, x0 + 430, 751, MUTED, 4, a); g.arrow(x0 - 410, 751, x0 - 470, 751, MUTED, 4, a); z = ramp(t, b[2] + 1); g.text(140, 880, "Small gap, few names: not proof of fairness", 38, "demi", INK, z)
@B.scene("So what should you do with a ranker like this? Use it to help a person find resumes to read. Remove names first. Watch for pasted keywords. And don't let it reject anyone on its own.")
def _(g, t, b):
    g.title("If you use one")
    for i, (s, n) in enumerate(((2.5, "Let it suggest resumes for a person to read"), (6, "Remove names before scoring"), (7.8, "Look out for pasted keywords"), (9.8, "Never let it reject people by itself"))): a = ramp(t, b[0] + s); g.dot(164, 332 + i * 110, 12, D, a); g.text(206, 347 + i * 110, n, 42, "medium", INK, a)
B.ending("Build it, then try hard to break it.", "Code, data and paper: projects/4-reranking", "The ranker took a few hundred lines of code. Finding out what it really measures was the hard part. The paper and the code are in the project folder.")
films = [A, B]
