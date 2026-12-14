"""Extra tools for the technical lessons: real source code, equations, 3D clips with labels, the talking robot, decision tables and
questions to check yourself. Built on video/lib/film.py."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
from film import *
import film, textwrap
CL = HERE / "build/clips"; EQ = HERE / "build/eq"; LATEX = str(next(pathlib.Path.home().glob("Library/TinyTeX/bin/*/pdflatex"))); MONO = "Menlo"; FACT = json.loads((HERE / "course/facts.json").read_text())
KW = set("pub fn let mut for in if else match while loop return struct impl self Self use where as break continue const enum move unsafe async await def import from lambda and or not None True False class with".split())
TOK = re.compile(r"(//.*|#(?!\[).*)|(\"[^\"]*\")|(\b\d[\d_.]*(?:f32|f64|u8|u32|i32|usize)?\b)|([A-Za-z_][A-Za-z0-9_]*!?)|(\s+)|(.)")
CC = dict(c="#7d8897", s="#9fe0b4", n="#ffc078", k="#8fb8ff", t="#d7b3ff", f="#7fe0e0", x="#e8ecf2")
def src(path, start, n=None, end=None, skip=0):
    """Lines of a real file in this repo, from the first line that contains `start`."""
    L = (ROOT / path).read_text().split("\n"); i = [k for k, l in enumerate(L) if start in l][skip]; j = i + n if n else next(k for k in range(i, len(L)) if end in L[k]) + 1; return textwrap.dedent("\n".join(L[i:j])).replace("\t", "    ")
@functools.lru_cache(400)
def image(p): return skia.Image.open(str(p))
@functools.lru_cache(8)
def labels(n): return json.loads((CL / f"{n}.labels.json").read_text())
def eqfile(tex, dpi=420):
    p = EQ / (hashlib.sha1(tex.encode()).hexdigest()[:16] + ".png")
    if not p.exists():
        EQ.mkdir(parents=True, exist_ok=True); b = EQ / (p.stem + f".{os.getpid()}"); b.mkdir(exist_ok=True); (b / "e.tex").write_text(r"\documentclass{article}\usepackage{amsmath,amssymb}\begin{document}\setbox0\hbox{$\displaystyle " + tex + r"$}\pdfpagewidth=\dimexpr\wd0+4pt\relax\pdfpageheight=\dimexpr\ht0+\dp0+4pt\relax\pdfhorigin=2pt\pdfvorigin=2pt\shipout\vbox{\box0}\end{document}")
        r = subprocess.run([LATEX, "-interaction=nonstopmode", "-halt-on-error", "e.tex"], cwd=b, capture_output=True, text=True); assert r.returncode == 0, tex + r.stdout[-600:]
        subprocess.run(["/opt/homebrew/bin/pdftocairo", "-png", "-transp", "-r", str(dpi), "-singlefile", "e.pdf", "e"], cwd=b, check=True); (b / "e.png").rename(p); [f.unlink() for f in b.iterdir()]; b.rmdir()
    return p
SM = skia.SamplingOptions(skia.CubicResampler.Mitchell())
class K(G):
    def at(s, film, i, P, t): s.film, s.i, s.P, s.t, s.b, s.T = film, i, P, t, P[i]["beats"], P[i]["start"] + t
    def on(s, i, d=.5, pre=.1): return ramp(s.t, s.b[i] - pre, d) if i < len(s.b) else 0.
    def eq(s, x, y, tex, h=None, a=1, color=INK, al="l", size=1.0):
        """Typeset math, vertically centered on y. `size` 1 matches 34 px text."""
        if a <= 0: return 0
        m = image(eqfile(tex)); k = size * 34 / 10 * 72.27 / 420 * 1.28; k = min(k, (1790 - x) / m.width()) if al == "l" else k; w, hh = m.width() * k, m.height() * k; x -= {"l": 0, "c": .5, "r": 1}[al] * w; p = skia.Paint(AntiAlias=True, Alphaf=min(1, a)); p.setColorFilter(skia.ColorFilters.Blend(col(color), skia.BlendMode.kSrcIn)); s.c.drawImageRect(m, skia.Rect.MakeXYWH(x, y - hh / 2, w, hh), SM, p); return w
    def mono(s, x, y, t, size=26, color=INK, a=1, al="l", w="regular"): s.text(x, y, t, size, w, color, a, al, MONO)
    def code(s, x, y, w, text, a=1, hl=None, size=None, name="", maxsize=25, lead=1.5, cut=None):
        """Dark code panel. `hl` is a list of line numbers to keep bright; the rest dims. Returns the panel height."""
        if a <= 0: return 0
        L = [l if not cut or len(l) <= cut else l[:cut - 2] + " …" for l in text.split("\n")]; n = max(len(l) for l in L); size = size or min(maxsize, (w - 60) / n / .602, (936 - y - (64 if name else 40)) / len(L) / lead); lh = size * lead; top = 50 if name else 26; h = top + lh * len(L) + 14; s.box(x, y, w, h, "#171b23", a, 16, None, 0, True)
        if name: s.text(x + 28, y + 36, name, 20, "medium", "#8b95a5", a, fam=MONO)
        for i, l in enumerate(L):
            on = hl is None or i in hl; X = x + 30; Y = y + top + lh * (i + .72); u = a * (1 if on else .34)
            if hl is not None and on: s.box(x + 10, Y - size * 1.05, w - 20, lh, "#2b3445", a, 6)
            for c, q, d, t, sp, o in TOK.findall(l):
                z = c or q or d or t or sp or o; k = "c" if c else "s" if q else "n" if d else ("k" if t in KW else "t" if t[:1].isupper() else "x") if t else "x"; s.text(X, Y, z, size, "regular", CC[k], u, fam=MONO) if not sp else None; X += size * .602 * len(z)
        return h
    def clip(s, name, f, a=1, zoom=1.0, cx=.5, cy=.5):
        """Draw frame `f` of a 3D clip full screen. Returns a function that maps a label to pixels."""
        L = labels(name); n = len(L); f = min(n - 1, max(0, f)); m = image(CL / name / f"{int(f):04d}.jpg"); p = skia.Paint(AntiAlias=True, Alphaf=a); w, h = W * zoom, H * zoom; ox, oy = (W - w) * cx, (H - h) * cy; s.c.drawImageRect(m, skia.Rect.MakeXYWH(ox, oy, w, h), SM, p); q = L[str(int(f))]; return lambda k: (ox + q[k][0] * w, oy + q[k][1] * h) if k != "used" else q[k][0]
    def play(s, *keys): return next((mix(f0, f1, min(1, max(0, (s.t - t0) / max(t1 - t0, 1e-3)))) for (t0, f0), (t1, f1) in reversed(list(zip(keys, keys[1:]))) if s.t >= t0), keys[0][1])
    def label(s, x, y, t, color=INK, a=1, size=28, al="c"):
        if a <= 0: return
        w = s.width(t, size, "demi") + 28; x0 = x - {"l": 0, "c": .5, "r": 1}[al] * w; s.box(x0, y - size * .95, w, size * 1.5, WHITE, a * .92, 9, None, 0, True); s.text(x0 + 14, y + size * .16, t, size, "demi", color, a)
    def robot(s, x, y, size=420, pose="rest", a=1):
        """x, y is the middle of the feet line. The mouth follows the voice."""
        if a <= 0: return
        q = int(s.T * 12); E = s.film.env; l = E[min(len(E) - 1, q)] if len(E) else 0; p = dict(rest=0, wave=1 + int(s.T * 3) % 2, point=3, think=4)[pose]; m = image(CL / "robot" / f"{p * 10 + (5 if s.T % 4.1 < .14 else 0) + min(4, int(l * 4.99)):04d}.png"); dy = 6 * math.sin(s.T * 1.9); s.c.drawImageRect(m, skia.Rect.MakeXYWH(x - size / 2, y - size * .86 + dy, size, size), SM, skia.Paint(AntiAlias=True, Alphaf=min(1, a)))
    def bullets(s, x, y, items, first=0, width=1500, size=34, gap=26, color=None, a=1, dot=True):
        for i, t in enumerate(items):
            k = s.on(first + i) * a if first is not None else a; X = x + (34 if dot else 0)
            if dot: s.dot(x + 8, y - size * .34, 7, color or s.film.accent, k)
            y = s.wrap(X, y, t, size, width, 1.34, "medium", INK, k) + gap
        return y
    def table(s, x, y, head, rows, widths, size=28, a=1, rh=None, hl=None, first=None, mono=False):
        """rows of strings. `first`: beat at which row 0 appears, one row per beat."""
        rh = rh or size * 2.0; X = [x + sum(widths[:i]) for i in range(len(widths))]; tw = sum(widths)
        for j, h in enumerate(head): s.text(X[j] + 16, y + rh * .66, h, size * .86, "demi", MUTED, a)
        s.line(x, y + rh, x + tw, y + rh, FAINT, 2.5, a)
        for i, r in enumerate(rows):
            k = a * (1 if first is None else s.on(first + i)); yy = y + rh * (i + 1)
            if hl is not None and i in (hl if isinstance(hl, (list, set, tuple)) else [hl]): s.box(x, yy + 3, tw, rh - 5, blend(WHITE, s.film.accent, .16), k, 8)
            for j, v in enumerate(r): s.text(X[j] + 16, yy + rh * .66, v, size, "demi" if j == 0 else "medium", INK, k, fam=MONO if mono and j else "Avenir Next")
        return y + rh * (len(rows) + 1)
    def state(s, x, y, w, rows, title="state", size=26, a=1, rh=None):
        """Debugger panel. rows: (name, value, changed). Changed values light up."""
        if a <= 0: return y
        rh = rh or size * 1.9; h = 62 + rh * len(rows) + 14; s.box(x, y, w, h, WHITE, a, 16, None, 0, True); s.text(x + 26, y + 42, title, 23, "demi", MUTED, a); nw = max([s.width(str(r[0]), size, "regular", MONO) for r in rows] + [10]) + 30
        for i, r in enumerate(rows):
            yy = y + 62 + i * rh; ch = len(r) > 2 and r[2]
            if ch: s.box(x + 12, yy + 2, w - 24, rh - 4, blend(WHITE, s.film.accent, .18), a, 8)
            s.text(x + 26, yy + rh * .68, r[0], size, "regular", MUTED, a, fam=MONO); v = str(r[1]); z = min(size, size * (w - 60 - nw) / max(1, s.width(v, size, "regular", MONO))); s.text(x + 26 + nw, yy + rh * .68, v, z, "regular", s.film.accent if ch else INK, a, fam=MONO)
        return y + h
    def step(s, *marks):
        """Index of the last mark (seconds) that has passed, or -1."""
        return max([i for i, m in enumerate(marks) if s.t >= m] + [-1])
    def spread(s, i, n, pre=.3, post=.6):
        """n moments spread evenly over spoken line i."""
        a = s.b[i] + pre; z = (s.b[i + 1] if i + 1 < len(s.b) else s.P[s.i]["dur"] - 1) - post; return [a + (z - a) * k / max(n, 1) for k in range(n)]
    def flow(s, y, boxes, starts, x=140, w=1640, h=130, gap=56, size=30, colors=None):
        n = len(boxes); bw = (w - gap * (n - 1)) / n
        for i, (t, sub) in enumerate(boxes):
            k = ramp(s.t, starts[i]); X = x + i * (bw + gap); c = (colors or {}).get(i); s.box(X, y, bw, h, c or WHITE, k, 14, None, 0, True); s.text(X + bw / 2, y + (h * .47 if sub else h * .58), t, size, "demi", WHITE if c else INK, k, "c"); s.text(X + bw / 2, y + h * .77, sub, size * .74, "medium", WHITE if c else MUTED, k, "c")
            if i: s.arrow(X - gap + 8, y + h / 2, X - 8, y + h / 2, MUTED, 4, k)
class Lesson(Film):
    pen = K
    def __init__(s, name, title, accent, number, speed=1.0): super().__init__(name, title, accent, "af_heart", speed); s.number = number; s.env = []
    def plan(s):
        import soundfile as sf, numpy as np
        P, D = super().plan(); env = np.zeros(int(D * 12) + 4)
        for p in P:
            for w, t in p["wavs"]:
                x, r = sf.read(w, dtype="f4"); n = r // 12; v = [float(np.sqrt((x[i:i + n] ** 2).mean())) for i in range(0, len(x), n)]; m = max(v + [1e-6]); o = int(t * 12); env[o:o + len(v)] = np.minimum(1, np.array(v) / m * 1.15)[:len(env) - o]
        s.env = env.tolist(); P[0]["env"] = s.env; return P, D
    def frame(s, c, i, P, f):
        s.env = P[0]["env"]; super().frame(c, i, P, f)
    def open(s, part, title, *lines, learn=()):
        n = len(lines)
        @s.scene(*lines, lead=.6)
        def _(g, t, b):
            g.box(0, 0, W, H, s.accent, 1, 0); g.text(140, 250, f"Lesson {s.number}  ·  {part}", 34, "demi", WHITE, .85 * ramp(t, .1)); y = g.wrap(140, 350 + 24 * (1 - ramp(t, .2, .8)), title, 84, 1080, 1.14, "bold", WHITE, ramp(t, .2, .8)); st = b[1] if n > 1 else 1.5; e = b[2] if n > 2 else st + 3
            for j, l in enumerate(learn): k = ramp(t, st + j * max(.4, (e - st) / max(len(learn), 1)) if n > 2 else st + j * .7); g.dot(152, y + 22 + j * 58, 8, WHITE, k * .9); g.text(184, y + 34 + j * 58, l, 34, "medium", WHITE, k)
            g.robot(1560, 900, 760, "wave" if t < 3.2 else "rest", ramp(t, .2))
    def decide(s, title, rows, lines, why=None, cols=("Option", "Good", "Bad"), widths=(420, 600, 620), size=29):
        """Decision table. rows: (option, good, bad). `why` = (chosen row, reason). One line per row, then one or more about the choice."""
        n = len(rows)
        @s.scene(*lines)
        def _(g, t, b):
            g.chip(140, 92, "Decision", s.accent, 1, 24); g.text(140, 214, title, 52, "bold", INK); pick = g.on(n) if len(b) > n else 0; y = 262; rh = min(112, (560 if why else 640) / (n + .7)); X = [140, 140 + widths[0], 140 + widths[0] + widths[1]]
            for j, h in enumerate(cols): g.text(X[j] + 18, y + 34, h, 25, "demi", MUTED)
            g.line(140, y + 52, 140 + sum(widths), y + 52, FAINT, 2.5)
            for i, r in enumerate(rows):
                k = g.on(i); yy = y + 58 + i * rh; ch = why and i == why[0]
                if ch: g.box(140, yy + 2, sum(widths), rh - 6, blend(WHITE, s.accent, .2), pick, 10)
                for j, v in enumerate(r): z = size if g.width(v, size, "medium") <= widths[j] - 30 or j == 0 else size * .92; two = g.width(v, z, "demi" if j == 0 else "medium") > widths[j] - 30; g.wrap(X[j] + 18, yy + rh / 2 + (z * .36 if not two else -z * .3), v, z, widths[j] - 30, 1.25, "demi" if j == 0 else "medium", INK, k)
            if why: g.wrap(140, min(880, y + 58 + n * rh + 64), why[1], 33, 1640, 1.3, "demi", INK, pick)
    def ask(s, question, points, spoken_q=None, answers=(), pause=3.5):
        """A question to check yourself: the robot asks, waits, then answers. `points` are shown, `answers` are spoken (one each)."""
        assert len(points) == len(answers), question
        @s.scene(spoken_q or "Check yourself. " + question, pause, *answers)
        def _(g, t, b):
            g.chip(140, 92, "Check yourself", s.accent, 1, 24); y = g.wrap(140, 230, question, 48, 1180, 1.25, "bold", INK, ramp(t, .2)); w0 = b[1] - pause if len(b) > 1 else 1e9; u = (t - w0) / pause
            if 0 < u < 1: cx, cy = 190, y + 70; g.dot(cx, cy, 42, FAINT, 1, 9); p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(cx - 42, cy - 42, cx + 42, cy + 42), -90, 360 * u); g.c.drawPath(p, g.paint(s.accent, 1, 9)); g.text(262, cy + 12, "Try it before I answer", 34, "demi", MUTED)
            y += 46
            for j, q in enumerate(points): k = g.on(1 + j); g.dot(152, y - 12, 8, s.accent, k); y = g.wrap(184, y, q, 33, 1130, 1.32, "medium", INK, k) + 22
            g.robot(1600, 900, 560, "think" if 0 < u < 1 else "point" if t < w0 else "rest")
    def close(s, big, *lines, sub=""):
        @s.scene(*lines, tail=1.4)
        def _(g, t, b): g.box(0, 0, W, H, s.accent, 1, 0); g.text(140, 270, "Remember", 34, "demi", WHITE, .85); y = g.wrap(140, 370, big, 66, 1120, 1.2, "bold", WHITE, ramp(t, .2, .8)); g.wrap(140, y + 16, sub, 32, 1100, 1.4, "medium", WHITE, .9 * ramp(t, 1)); g.robot(1560, 900, 760, "wave" if t > g.P[g.i]["dur"] - 3 else "rest")
# ---------------------------------------------------------------- pronunciation, so narration can be written normally
SAYS = [(r"vLLM", "V L L M"), (r"LLMs", "L L Ms"), (r"LLM", "L L M"), (r"HNSW", "H N S W"), (r"BM25", "B M twenty-five"), (r"NDCG", "N D C G"), (r"MRR", "M R R"), (r"IDF", "I D F"), (r"TTFT", "T T F T"), (r"KV", "K V"), (r"XBRL", "X B R L"), (r"SIMD", "simdee"), (r"int8", "int eight"), (r"f16", "F sixteen"), (r"f32", "F thirty-two"), (r"mmap", "em map"), (r"Qwen", "Kwen"), (r"FAISS", "face"), (r"softmax", "soft max"), (r"logits", "low jits"), (r"logit", "low jit"), (r"McNemar", "Mack Neemar"), (r"SEC", "S E C"), (r"HTML", "H T M L"), (r"PDF", "P D F"), (r"BERT", "bert"), (r"bge", "B G E"), (r"MLP", "M L P"), (r"GPU", "G P U"), (r"CPU", "C P U"), (r"GB", "gigabytes"), (r"MB", "megabytes"), (r"KB", "kilobytes"), (r"ms\b", "milliseconds"), (r"API", "A P I"), (r"CI\b", "C I"), (r"ACL", "A C L"), (r"RRF", "R R F"), (r"\bef\b", "E F"), (r"Cargo", "cargo"), (r"argsort", "arg sort"), (r"p50", "P fifty"), (r"p99\.9", "P ninety-nine point nine"), (r"p99", "P ninety-nine"), (r"NaN", "nan"), (r"MiniLM", "Mini L M"), (r"ACORN", "acorn"), (r"tokenizer", "tokenizer")]
def spoken2(l):
    l = SAY.sub(r"\2", l)
    for a, b in SAYS: l = re.sub(a if a.startswith(r"\b") else r"\b" + a, b, l)
    return l
film.spoken = spoken2
def trace(n): return json.loads((HERE / f"course/trace/{n}.json").read_text())
def lines(S, *w): return [i for i, l in enumerate(S.split("\n")) if any(x in l for x in w)]
def between(S, a, z): n = S.split("\n"); i = next(k for k, l in enumerate(n) if a in l); j = next(k for k, l in enumerate(n) if z in l and k >= i); return list(range(i, j + 1))
def softmax(z, T=1.0): m = max(z); e = [math.exp((v - m) / T) for v in z]; s = sum(e); return [v / s for v in e]
