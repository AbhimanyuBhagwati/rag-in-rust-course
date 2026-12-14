from film import *
R = ROOT / "projects/1-chunking/results"; IN = [x for x in json.loads((R / "intact.json").read_text()) if x["n"] == 512]; QS = json.loads((R / "qa_summary.json").read_text()); SP = [json.loads(l) for l in (R / "speed.jsonl").read_text().splitlines()]; UN = json.loads((R / "units.json").read_text())
def keep(m): r = next(x for x in IN if x["method"] == m)["filings"]; return 100 * sum(f["all"] for f in r) / sum(f["facts"] for f in r)
def nchunks(m): return sum(f["chunks"] for f in next(x for x in IN if x["method"] == m)["filings"])
O, BO, E = QS["oracle"], QS["both_oracle"], QS["both_e2e"]; p0 = lambda v: f"{v:.0f}"; GR = "#a9b1bc"
ROWS = [("iPhone", "209,586", "201,183", "200,583"), ("Mac", "33,708", "29,984", "29,357"), ("iPad", "28,023", "26,694", "28,300"), ("Wearables, Home", "35,686", "37,005", "39,845"), ("Services (1)", "109,158", "96,169", "85,200")]
def table(g, x, y, a=1, title=True, unit=True, head=True, rows=range(5), note=True, w=860, rh=58, hl=None, hc=YELLOW, bg=WHITE, inline=False, size=28):
    n = sum([title, unit, head, note]) + len(rows); h = n * rh + 40; g.box(x, y, w, h, bg, a, 14, None, 0, True); cy = y + 20; cx = [x + 30, x + w * .56, x + w * .77, x + w - 30] if not inline else [x + 30, x + w * .46, x + w * .62, x + w * .78]
    def mark(k): 
        if hl and k in hl: g.box(x + 14, cy + 6, w - 28, rh - 10, hc, a * .28, 8)
    if title: mark("title"); g.text(x + 30, cy + rh * .66, "Net sales by category", size + 2, "bold", INK, a); cy += rh
    if unit: mark("unit"); g.text(x + 30, cy + rh * .66, "(dollars in millions)", size - 1, "medium", MUTED, a); cy += rh
    if head: mark("head"); [g.text(cx[i + 1], cy + rh * .66, t, size, "demi", INK, a, "r") for i, t in enumerate(("2025", "2024", "2023"))]; g.line(x + 24, cy + rh - 2, x + w - 24, cy + rh - 2, FAINT, 2, a); cy += rh
    for r in rows:
        mark(r); g.text(cx[0], cy + rh * .66, ROWS[r][0], size, "regular", INK, a); [g.text(cx[i + 1], cy + rh * .66, ROWS[r][i + 1], size, "regular", INK, a, "r") for i in range(3)]
        if inline: g.text(x + w - 30, cy + rh * .66, "in millions", size - 2, "demi", BLUE, a, "r")
        cy += rh
    if note: mark("note"); g.text(x + 30, cy + rh * .62, "(1) Includes amortization of bundled services", size - 5, "regular", MUTED, a); cy += rh
    return h
# ------------------------------------------------------------------ part 1
A = Film("1a-tables-that-keep-their-meaning", "Why AI misreads tables, and how to cut them properly", BLUE)
A.opening("Chunking, part 1", "Why AI misreads tables, and how to cut them properly", "Ask an AI about a company's annual report, and it can be wrong by a factor of a million. Often, the mistake happens before the AI reads a single word.")
@A.scene("Here is a small table, based on Apple's annual report. Sales for each kind of product.", "To understand one number, you need four other things. The row name. The year at the top. The line that says dollars in millions. And the footnote.", "Together they say: services sold one hundred and nine billion dollars in twenty twenty-five.")
def _(g, t, b):
    g.title("One number needs its neighbors"); hl = []; k = t - b[1]
    for s, n in ((2.4, 4), (3.6, "head"), (5.4, "unit"), (7.8, "note")): hl += [n] if k > s else []
    table(g, 140, 260, ramp(t, .3), hl=hl); X = 1090
    for i, (s, n) in enumerate(((2.4, "Row name"), (3.6, "Year"), (5.4, "Unit"), (7.8, "Footnote"))): a = ramp(k, s); g.mark(X + 20, 350 + i * 76, True, 20, a); g.text(X + 62, 362 + i * 76, n, 36, "medium", INK, a)
    a = ramp(t, b[2]); g.box(X, 660, 690, 130, BLUE, a, 16); g.text(X + 345, 742, "Services, 2025: $109 billion", 42, "demi", WHITE, a, "c")
@A.scene("An AI can't read a whole report at once. So the report is first cut into small pieces, called chunks.", "Most tools cut by size. They count words, and cut wherever the count runs out.", "So a table gets sliced in half. Look at what is left in the second piece.")
def _(g, t, b):
    g.title("Reports are cut into pieces"); a = ramp(t, .3); k = ramp(t, b[1] + 1.5, .8); s = ramp(t, b[2] + .4, 1)
    for i in range(3): g.page(150 + i * 26, 270 + i * 18, 400, 540, a, 12)
    d = 46 * s; table(g, 760, 250, a, rows=range(2), note=False); g.box(760, 250 + 5 * 58 + 40 - 20 + d, 1, 1, None, 0)
    table(g, 760, 250 + 5 * 58 + 24 + d, a, title=False, unit=False, head=False, rows=range(2, 5), note=True)
    if k > 0 and s < 1: g.line(720, 562, 720 + 940 * k, 562, BAD, 6, 1 - s)
@A.scene("No year. No unit. Is that one hundred and nine thousand dollars, or one hundred and nine billion?", "The AI has to guess. Or it says it can't find the answer.", "We checked this on fifty-five real annual reports, about a hundred and thirty-five thousand numbers. " f"With cutting by size, only {p0(keep('fixed'))} percent of numbers kept everything needed to read them.")
def _(g, t, b):
    g.title("What the AI actually sees"); table(g, 140, 270, ramp(t, .2), title=False, unit=False, head=False, rows=range(2, 5), note=True, hl=[4], hc=ORANGE)
    for i, (n, s) in enumerate((("Which year?", .4), ("Which unit?", 1.4))): g.chip(1090, 300 + i * 80, n, ORANGE, ramp(t, b[0] + s), 34)
    g.text(1090, 530, "$109 thousand?  $109 billion?", 38, "demi", INK, ramp(t, b[0] + 3)); a = ramp(t, b[2] + 6.2); g.text(140, 760, f"{p0(keep('fixed'))}%", 150, "bold", INK, a); g.wrap(510, 700, "of numbers kept their row name, year, unit and footnote when the report was cut by size", 34, 760, 1.35, "medium", MUTED, a)
@A.scene("The fix is simple to say. Never separate a number from the things that explain it.", "When a big table must be split, every piece carries a copy of the title, the unit, the column years, and the footnotes its rows use.", "It's like numbering the pages of a letter. Drop them on the floor, and each page still tells you where it belongs.")
def _(g, t, b):
    g.title("Every piece carries its own context"); s = ramp(t, b[1], 1); table(g, 140, 260, ramp(t, .3), rows=range(2), note=False, hl=["title", "unit", "head"] if t > b[1] + 2 else [], hc=BLUE, w=780)
    table(g, 1000, 260, s, rows=range(2, 5), note=True, hl=["title", "unit", "head", "note"] if t > b[1] + 2 else [], hc=BLUE, w=780)
    g.text(140, 800, "Blue lines are copied into every piece that needs them.", 34, "medium", MUTED, ramp(t, b[1] + 3))
@A.scene(f"With cutting by size, {p0(keep('fixed'))} percent of numbers keep their context. With the most popular smart splitter, {p0(keep('recursive'))} percent.", f"With ours, {keep('bound'):.1f} percent. That is what it was built to do, so the real question is: do the answers get better?")
def _(g, t, b): g.title("Numbers that keep their context"); g.bars(140, 320, 1400, [("Cut by size", keep("fixed"), GR), ("Popular splitter", keep("recursive"), GR), ("Ours", keep("bound"), BLUE)], t, [b[0] + .8, b[0] + 5, b[1] + .4], 100, 120, label=420, h=58, size=38)
best = BO["bound+inline"]
@A.scene(f"We asked a small AI model five hundred and seventy-nine questions, and handed it the right piece each time. With the popular splitter, {p0(BO['recursive']['right'][0])} percent of its answers were fully right. With ours, {p0(BO['bound']['right'][0])}.", "Hardly better. It read the digits correctly more often. Then it ignored the line that said millions.", f"So we tried one more thing. We wrote the unit at the end of every row. Right answers went up to {p0(best['right'][0])} percent. And that gain held on new questions the method had never seen.")
def _(g, t, b):
    g.title("Fully right answers, from the right piece"); g.bars(140, 290, 1400, [("Popular splitter", BO["recursive"]["right"][0], GR), ("Ours", BO["bound"]["right"][0], BLUE), ("Ours, unit on every row", best["right"][0], BLUE)], t, [b[0] + 8, b[0] + 12, b[2] + 5], 60, 104, label=520, h=54, size=36)
    table(g, 560, 640, ramp(t, b[2] + 1), title=False, unit=False, head=False, rows=range(3, 5), note=False, inline=True, w=1000)
H = QS["oracle_30b"]
@A.scene("Was the cutting to blame, or the small AI? We gave the same new questions to a much bigger one.", f"The bigger AI did notice the heading. It went from {p0(H['recursive']['right'][0])} percent to {p0(H['bound']['right'][0])} with our pieces alone. Writing the unit on every row added only a little more.", "So a small AI needs the unit right beside the number. A bigger one mostly needs it to be in the piece at all.")
def _(g, t, b):
    g.title("A bigger AI reads the heading", "Fully right answers on 288 new questions, 30-billion-parameter model"); g.bars(140, 310, 1400, [("Popular splitter", H["recursive"]["right"][0], GR), ("Ours", H["bound"]["right"][0], BLUE), ("Ours, unit on every row", H["bound+inline"]["right"][0], BLUE)], t, [b[1] + 2, b[1] + 4, b[1] + 8.5], 60, 104, label=520, h=54, size=36)
A.ending("Having the information nearby is not the same as using it. Put it where it can’t be missed.", "Part 2 shows how it was built, how fast it is, and what didn’t work.", "So there are two lessons. Keep a table together with its explanation. And if something really matters, put it right next to the number.")
# ------------------------------------------------------------------ part 2
rs1 = min(x["seconds"] for x in SP if x["pipeline"].startswith("rust") and x["threads"] == 1); rs14 = min(x["seconds"] for x in SP if x["pipeline"].startswith("rust") and x["threads"] == 14); py1 = next(x for x in SP if x["pipeline"].startswith("python") and x["threads"] == 1); py14 = next(x for x in SP if x["pipeline"].startswith("python") and x["threads"] == 14); rm = min(x["peak_rss_mb"] for x in SP if x["pipeline"].startswith("rust") and x["threads"] == 1)
B = Film("1b-how-the-table-chunker-was-built", "Building a table-aware chunker in Rust", BLUE)
B.opening("Chunking, part 2", "Building a table-aware chunker in Rust", "In part one, we saw how tables lose their meaning when they are cut. Here is how we built a tool that keeps them together, and how we tested it.")
@B.scene("The first problem is that annual reports don't label their tables. A web page can mark a cell as a heading. These files never do.", "So the parser looks for clues. Years near the top mean a header. The words in millions mean a unit. A small raised number is a footnote mark.", "Then it links every footnote mark to its note, even when the note sits below the table.")
def _(g, t, b):
    g.title("Finding structure that isn’t labeled"); table(g, 140, 250, ramp(t, .3), hl=[x for s, x in ((1.6, "head"), (4.2, "unit"), (7.0, 4)) if t > b[1] + s] + (["note"] if t > b[2] + 1 else []))
    for i, (s, n, d, y) in enumerate(((1.6, "Header", "row of years above the first data row", 340), (4.2, "Unit", "words like “in millions”", 470), (7.0, "Footnote mark", "small raised text such as (1)", 600))): a = ramp(t, b[1] + s); g.text(1080, y, n, 38, "demi", INK, a); g.text(1080, y + 46, d, 30, "medium", MUTED, a)
    a = ramp(t, b[2] + 1); g.text(1080, 730, "Linked note", 38, "demi", INK, a); g.text(1080, 776, "found by its matching mark", 30, "medium", MUTED, a)
@B.scene("How do we know the parser is right? Public companies must tag their numbers for the regulator. Each tag says the exact value, the period and the unit.", "Those hidden tags became our answer key. No AI wrote the questions' answers, and no AI graded them.", "The column year we found agreed with the official tag ninety-six percent of the time. Not perfect. About one unit in six, we could not find at all.")
def _(g, t, b):
    g.title("An answer key from the companies themselves"); a = ramp(t, .4); g.box(140, 290, 660, 200, WHITE, a, 16, None, 0, True); g.text(180, 350, "On the page", 30, "medium", MUTED, a); g.text(180, 430, "109,158", 70, "bold", INK, a); g.arrow(830, 390, 940, 390, MUTED, 5, 1, ramp(t, b[0] + 3)); a = ramp(t, b[0] + 4); g.box(970, 290, 810, 290, "#16181d", a, 16)
    for i, l in enumerate(("value    109158000000", "period   2024-09-29 to 2025-09-27", "unit     US dollars", "segment  Services")): g.text(1010, 355 + i * 56, l, 32, "regular", "#dbe4ee", ramp(t, b[0] + 5 + i * .7), fam="Menlo")
    for i, (n, l, s) in enumerate((("96%", "header year matches the tag", b[2] + 2), ("82%", "of numbers have a unit we can find", b[2] + 6))): a = ramp(t, s); g.text(140 + i * 700, 740, n, 88, "bold", INK, a); g.text(140 + i * 700, 795, l, 30, "medium", MUTED, a)
@B.scene("Why Rust? Because this step runs on everything. Fifty-five reports are two hundred and eighty-four megabytes of messy web pages.", f"A common Python setup took {py1['seconds']:.0f} seconds on one processor core. Rust took {rs1:.1f}. That is about twelve times faster, and Rust is doing more work, because it also finds the structure.", f"It used {rm:.0f} megabytes of memory instead of {py1['peak_rss_mb']:.0f}. On all fourteen cores, the whole set takes a quarter of a second.")
def _(g, t, b):
    g.title("Cutting 55 annual reports"); g.text(140, 300, "Seconds, one core", 32, "medium", MUTED, ramp(t, b[1])); g.bars(140, 325, 1450, [("Python", py1["seconds"], GR), ("Rust", rs1, BLUE)], t, [b[1] + .5, b[1] + 4], None, 76, "{:.1f} s", 230, 50, 36); a = ramp(t, b[2]); g.text(140, 580, "Peak memory, one core", 32, "medium", MUTED, a); g.bars(140, 605, 1450, [("Python", py1["peak_rss_mb"], GR), ("Rust", rm, BLUE)], t, [b[2] + .2, b[2] + .8], None, 76, "{:.0f} MB", 230, 50, 36); g.text(140, 830, f"All 14 cores: Python {py14['seconds']:.1f} s, Rust {rs14:.2f} s", 34, "demi", INK, ramp(t, b[2] + 5))
@B.scene("Then we removed one ingredient at a time, to see which one matters.", f"Without footnotes, {p0(O['bound-notes']['right'][0])} percent right. Without column headers, {p0(O['bound-header']['right'][0])}. Without the unit, only {p0(O['bound-unit']['right'][0])}.", "The unit is one short line, and it matters more than anything else.")
def _(g, t, b): g.title("Take one thing away", "Fully right answers when handed the right piece, first 291 questions"); g.bars(140, 310, 1450, [("Everything", O["bound"]["right"][0], BLUE), ("No footnotes", O["bound-notes"]["right"][0], GR), ("No title", O["bound-title"]["right"][0], GR), ("No column headers", O["bound-header"]["right"][0], GR), ("No unit", O["bound-unit"]["right"][0], ORANGE)], t, [b[0] + 1, b[1] + .6, b[1] + 2, b[1] + 3.4, b[1] + 6], 40, 100, label=430, h=54, size=36)
@B.scene("Then came the test that matters most. Now the AI first has to find the right piece on its own, and then answer.", f"The popular splitter got {p0(E['recursive']['right'][0])} percent fully right. Our best version got {p0(E['bound+inline']['right'][0])}. That gap is too small to be sure it's real.", "Here is why. For about two questions out of three, the right piece was never found. A perfect piece doesn't help if nobody picks it up.")
def _(g, t, b):
    g.title("Find it first, then answer", "Fully right answers when the model must search the report"); g.bars(140, 330, 1400, [("Popular splitter", E["recursive"]["right"][0], GR), ("Ours, unit on every row", E["bound+inline"]["right"][0], BLUE)], t, [b[1] + .6, b[1] + 4], 60, 110, label=500, h=58, size=36)
    a = ramp(t, b[2] + 1); ev = E["bound+inline"]["evidence"][0]
    for i in range(30): g.box(140 + i * 54, 660, 42, 56, BLUE if i < ev * .3 else "#d5d9df", ramp(t, b[2] + 1 + i * .03, .2), 6)
    g.text(140, 775, f"Right piece found for {ev:.0f}% of questions", 34, "demi", INK, a)
@B.scene(f"There is also a cost. Our method makes {nchunks('bound') / nchunks('recursive'):.1f} times as many pieces, because it starts a new one at every table. More pieces means a bigger search index.", "And we only tested one kind of document, from fifty-five large American companies. PDF files would need a different reader.")
def _(g, t, b):
    g.title("What it costs"); g.bars(140, 320, 1400, [("Popular splitter", nchunks("recursive"), GR), ("Ours", nchunks("bound"), BLUE)], t, [b[0] + .6, b[0] + 2], None, 100, "{:,.0f}", 430, 54, 36); g.text(570, 555, "pieces for 55 reports", 30, "medium", MUTED, ramp(t, b[0] + 1))
    for i, n in enumerate(("55 large US companies", "Web-page filings only, no PDF", "Mostly one small AI, checked on one bigger")): a = ramp(t, b[1] + i * 1.6); g.dot(156, 668 + i * 62, 8, INK, a); g.text(184, 680 + i * 62, n, 34, "medium", INK, a)
B.ending("A good piece is necessary, but it has to be found, and it has to be read.", "Code, data and paper: projects/1-chunking", "So a good chunker is one link in a chain. It has to keep the meaning, the search has to find it, and the model has to read it. The paper and all the code are in the project folder.")
films = [A, B]
