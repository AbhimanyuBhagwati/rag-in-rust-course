"""A small film engine. A scene is a list of narration lines plus a draw function; each line becomes speech, and the
draw function is told when every line starts, so pictures always move with the voice."""
import skia, math, hashlib, json, os, re, subprocess, sys, functools, pathlib
from concurrent.futures import ProcessPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent.parent; ROOT = HERE.parent; W, H, FPS = 1920, 1080, 30
BG, INK, MUTED, FAINT, PALE, WHITE = "#f6f7f9", "#16181d", "#5b616b", "#d5d9df", "#e9ecf0", "#ffffff"
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = "#257de0 #f47230 #00b894 #f2a600 #ee7fac #008a17 #6a4ce2 #ec4647".split()
GOOD, BAD = "#0a8f1e", "#dc3c3d"
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def ramp(t, a, d=.6): return ease((t - a) / d) if d else float(t >= a)
def mix(a, b, k): return a + (b - a) * k
def col(h, a=1.0): h = h.lstrip("#"); return skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * min(1, max(0, a))))
def blend(a, b, k): f = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]; return "#" + "".join("%02x" % round(mix(x, y, k)) for x, y in zip(f(a), f(b)))
WT = dict(regular=400, medium=500, demi=600, bold=700)
@functools.lru_cache(None)
def font(size, w="regular", fam="Avenir Next"): f = skia.Font(skia.Typeface(fam, skia.FontStyle(WT[w], 5, skia.FontStyle.kUpright_Slant)), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
@functools.lru_cache(None)
def has(ch, fam): return font(30, "regular", fam).unicharToGlyph(ord(ch)) != 0
def runs(t, fam):
    """Split text where the font has no glyph (arrows, math), so another font can draw those."""
    out = []
    for ch in t:
        f = fam if ch.isascii() or has(ch, fam) else next((x for x in ("Helvetica Neue", "STIX Two Math", "Arial Unicode MS", "Apple Symbols") if has(ch, x)), fam)
        if out and out[-1][0] == f: out[-1][1] += ch
        else: out.append([f, ch])
    return out
class G:
    """Drawing surface. Every call takes `a`, an opacity, so anything can fade in."""
    def __init__(s, c): s.c = c
    def at(s, film, i, P, t): pass
    def paint(s, color, a=1, stroke=0): p = skia.Paint(AntiAlias=True, Color=col(color, a)); (p.setStyle(skia.Paint.kStroke_Style), p.setStrokeWidth(stroke), p.setStrokeCap(skia.Paint.kRound_Cap), p.setStrokeJoin(skia.Paint.kRound_Join)) if stroke else None; return p
    def width(s, t, size, w="regular", fam="Avenir Next"): return font(size, w, fam).measureText(t) if t.isascii() else sum(font(size, w, f).measureText(x) for f, x in runs(t, fam))
    def text(s, x, y, t, size=34, w="regular", color=INK, a=1, al="l", fam="Avenir Next"):
        if a <= 0 or not t: return
        x -= {"l": 0, "c": .5, "r": 1}[al] * s.width(t, size, w, fam)
        for f, z in ([[fam, t]] if t.isascii() else runs(t, fam)): f = font(size, w, f); s.c.drawString(z, x, y, f, s.paint(color, a)); x += f.measureText(z)
    def wrap(s, x, y, t, size=34, width=800, lead=1.35, w="regular", color=INK, a=1, al="l", fam="Avenir Next"):
        out, cur = [], ""
        for z in t.split():
            if cur and s.width(cur + " " + z, size, w, fam) > width: out.append(cur); cur = z
            else: cur = (cur + " " + z).strip()
        for i, l in enumerate(out + [cur]): s.text(x, y + i * size * lead, l, size, w, color, a, al, fam)
        return y + (len(out) + 1) * size * lead
    def box(s, x, y, w, h, color=WHITE, a=1, r=14, stroke=None, sw=2.5, shadow=False):
        if a <= 0 or w <= 0 or h <= 0: return
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
        if shadow: p = s.paint("#1b2430", a * .13); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)); s.c.drawRRect(rr.makeOffset(0, 6), p)
        if color: s.c.drawRRect(rr, s.paint(color, a))
        if stroke: s.c.drawRRect(rr, s.paint(stroke, a, sw))
    def line(s, x1, y1, x2, y2, color=INK, sw=4, a=1, k=1):
        if a > 0 and k > 0: s.c.drawLine(x1, y1, mix(x1, x2, k), mix(y1, y2, k), s.paint(color, a, sw))
    def arrow(s, x1, y1, x2, y2, color=MUTED, sw=4, a=1, k=1, head=16):
        if a <= 0 or k <= 0: return
        x, y = mix(x1, x2, k), mix(y1, y2, k); t = math.atan2(y2 - y1, x2 - x1); s.line(x1, y1, x - math.cos(t) * head * .7, y - math.sin(t) * head * .7, color, sw, a)
        p = skia.Path(); p.moveTo(x, y); [p.lineTo(x - head * math.cos(t + d), y - head * math.sin(t + d)) for d in (.5, -.5)]; p.close(); s.c.drawPath(p, s.paint(color, a))
    def dot(s, x, y, r, color=INK, a=1, stroke=0, ring=None):
        if a <= 0: return
        if ring: s.c.drawCircle(x, y, r + 3, s.paint(ring, a))
        s.c.drawCircle(x, y, r, s.paint(color, a, stroke))
    def poly(s, pts, color=INK, sw=5, a=1, k=1):
        if a <= 0 or len(pts) < 2: return
        n = (len(pts) - 1) * k; p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:int(n) + 1]]
        if int(n) + 1 < len(pts): f = n - int(n); u, v = pts[int(n)], pts[int(n) + 1]; p.lineTo(mix(u[0], v[0], f), mix(u[1], v[1], f))
        s.c.drawPath(p, s.paint(color, a, sw))
    def mark(s, x, y, ok, r=24, a=1):
        s.dot(x, y, r, GOOD if ok else BAD, a); p = s.paint(WHITE, a, r * .2); pth = skia.Path()
        if ok: pth.moveTo(x - r * .42, y + r * .02); pth.lineTo(x - r * .1, y + r * .34); pth.lineTo(x + r * .44, y - r * .32)
        else: pth.moveTo(x - r * .34, y - r * .34); pth.lineTo(x + r * .34, y + r * .34); pth.moveTo(x + r * .34, y - r * .34); pth.lineTo(x - r * .34, y + r * .34)
        s.c.drawPath(pth, p)
    def person(s, x, y, size=60, color=BLUE, a=1):
        if a <= 0: return
        s.dot(x, y - size * .42, size * .27, color, a); s.c.save(); s.c.clipRect(skia.Rect.MakeXYWH(x - size, y - size * .08, size * 2, size * .56)); s.c.drawOval(skia.Rect.MakeXYWH(x - size * .5, y - size * .08, size, size * 1.15), s.paint(color, a)); s.c.restore()
    def lock(s, x, y, size=40, color=INK, a=1):
        if a <= 0: return
        s.c.drawArc(skia.Rect.MakeXYWH(x - size * .28, y - size * .62, size * .56, size * .7), 180, 180, False, s.paint(color, a, size * .11)); s.box(x - size * .42, y - size * .25, size * .84, size * .66, color, a, size * .12)
    def page(s, x, y, w, h, a=1, lines=6, color=WHITE, head=True, stroke=None):
        s.box(x, y, w, h, color, a, 10, stroke, 4, True); p = w * .12; g = (h - p * 2) / lines
        for i in range(lines): s.box(x + p, y + p + i * g, (w - 2 * p) * (.55 if i == 0 and head else [1, .92, .97, .7][i % 4]), g * .34, MUTED if i == 0 and head else FAINT, a, 4)
    def card(s, x, y, w, h, title, sub="", a=1, color=None, size=34):
        s.box(x, y, w, h, color or WHITE, a, 16, None, 0, True); ink, m = (WHITE, WHITE) if color else (INK, MUTED)
        n = 0 if not sub else 1; s.text(x + w / 2, y + h / 2 + size * .35 - n * size * .55, title, size, "demi", ink, a, "c")
        if sub: s.text(x + w / 2, y + h / 2 + size * .95, sub, size * .68, "medium", m, a, "c")
    def chip(s, x, y, t, color=BLUE, a=1, size=26, fill=True, al="l"):
        w = s.width(t, size, "demi") + size * 1.3; x = x - {"l": 0, "c": .5, "r": 1}[al] * w; s.box(x, y, w, size * 1.75, color if fill else WHITE, a, size * .4, None if fill else color); s.text(x + size * .65, y + size * 1.22, t, size, "demi", WHITE if fill else INK, a); return w
    def title(s, t, sub="", a=1): s.text(140, 150, t, 58, "bold", INK, a); s.text(140, 205, sub, 32, "medium", MUTED, a)
    def bars(s, x, y, w, rows, t, starts, hi=None, gap=92, fmt="{:.0f}%", label=430, h=40, size=32):
        """rows: (name, value, color). `starts` is one time per bar."""
        hi = hi or max(r[1] for r in rows)
        for i, (n, v, c) in enumerate(rows):
            k = ramp(t, starts[i], .9); a = ramp(t, starts[i], .3); yy = y + i * gap; s.text(x + label - 24, yy + h * .74, n, size, "medium", INK, a, "r"); bw = (w - label) * v / hi * k; s.box(x + label, yy, max(bw, 3 if a else 0), h, c, a, 5); s.text(x + label + bw + 18, yy + h * .78, fmt.format(v * k), size + 2, "demi", INK, a)
    def axes(s, x, y, w, h, xt, yt, fx, fy, xl="", yl="", a=1):
        """fx, fy map data to 0..1. Returns a function from data to pixels."""
        P = lambda u, v: (x + fx(u) * w, y + h - fy(v) * h)
        for v, l in yt: yy = P(xt[0][0], v)[1]; s.line(x, yy, x + w, yy, "#dfe3e8", 2, a); s.text(x - 18, yy + 10, l, 27, "medium", MUTED, a, "r")
        for u, l in xt: s.text(P(u, yt[0][0])[0], y + h + 44, l, 27, "medium", MUTED, a, "c")
        s.text(x + w / 2, y + h + 92, xl, 29, "medium", MUTED, a, "c"); s.text(x, y - 30, yl, 29, "medium", MUTED, a); return P
def log(lo, hi): return lambda v: (math.log(max(v, 1e-12)) - math.log(lo)) / (math.log(hi) - math.log(lo))
def lin(lo, hi): return lambda v: (v - lo) / (hi - lo)
# ---------------------------------------------------------------- speech
SAY = re.compile(r"\{([^|}]*)\|([^}]*)\}")  # {shown|spoken}
def shown(l): return SAY.sub(r"\1", l)
def spoken(l): return SAY.sub(r"\2", l)
_K = None
def speak(line, voice, speed):
    import soundfile as sf
    global _K; p = HERE / "build/tts" / (hashlib.sha1(f"{voice}|{speed}|{spoken(line)}".encode()).hexdigest()[:16] + ".wav"); p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        if _K is None: from kokoro_onnx import Kokoro; _K = Kokoro(str(HERE / "voice/kokoro-v1.0.onnx"), str(HERE / "voice/voices-v1.0.bin"))
        a, r = _K.create(spoken(line), voice=voice, speed=speed, lang="en-us"); sf.write(p, a, r)
    i = sf.info(str(p)); return str(p), i.frames / i.samplerate
# ---------------------------------------------------------------- film
class Film:
    pen = G
    def __init__(s, name, title, accent, voice="af_heart", speed=1.0): s.name, s.title, s.accent, s.voice, s.speed, s.scenes = name, title, accent, voice, speed, []
    def scene(s, *lines, lead=.5, gap=.38, tail=.9, dark=False):
        def d(f): s.scenes.append(dict(lines=lines, f=f, lead=lead, gap=gap, tail=tail, dark=dark)); return f
        return d
    def opening(s, kicker, title, line):
        @s.scene(line, dark=True, lead=.7)
        def _(g, t, b):
            g.text(140, 420, kicker, 36, "demi", WHITE, .8 * ramp(t, .1)); y = g.wrap(140, 420 + 110 + 30 * (1 - ramp(t, .25, .8)), title, 96, 1560, 1.14, "bold", WHITE, ramp(t, .25, .8)); g.line(140, y - 10, 140 + 220 * ramp(t, .6, 1), y - 10, WHITE, 8, .9)
    def ending(s, big, sub, *lines):
        @s.scene(*lines, dark=True, tail=1.6)
        def _(g, t, b): y = g.wrap(140, 420, big, 78, 1600, 1.18, "bold", WHITE, ramp(t, .2, .8)); g.wrap(140, y + 20, sub, 34, 1500, 1.4, "medium", WHITE, .85 * ramp(t, 1, .8))
    def plan(s):
        t0 = 0; P = []
        for k in s.scenes:
            t = k["lead"]; b, cap, wav = [], [], []
            for l in k["lines"]:
                if isinstance(l, (int, float)): t += l; continue  # a silent pause
                w, d = speak(l, s.voice, s.speed); b.append(t); wav.append((w, t0 + t)); parts = chunks(shown(l)); n = sum(map(len, parts)); u = t
                for c in parts: e = u + d * len(c) / n; cap.append((u, e, c)); u = e
                t += d + k["gap"]
            D = round((t - k["gap"] + k["tail"]) * FPS) / FPS; P.append(dict(start=t0, dur=D, beats=b, caps=cap, wavs=wav)); t0 += D
        return P, t0
    def frame(s, c, i, P, f):
        k, p, t = s.scenes[i], P[i], f / FPS; bg = s.accent if k["dark"] else BG; c.clear(col(bg)); g = s.pen(c); g.at(s, i, P, t); k["f"](g, t, p["beats"])
        for a, e, txt in p["caps"]:
            if a - .05 <= t < e + (.3 if e == p["caps"][-1][1] else 0): g.box(W / 2 - g.width(txt, 33, "medium") / 2 - 26, 968, g.width(txt, 33, "medium") + 52, 62, "#16181d", .86, 12); g.text(W / 2, 1010, txt, 33, "medium", WHITE, 1, "c"); break
        q = min(ramp(t, 0, .3), ramp(p["dur"] - t, 0, .3))
        if q < 1: c.drawRect(skia.Rect.MakeWH(W, H), g.paint(BG, 1 - q))
    def still(s, i, t, out):
        P, _ = s.plan(); sf = skia.Surface(W, H)
        with sf as c: s.frame(c, i, P, int(t * FPS) if t >= 0 else int((P[i]["dur"] + t) * FPS))
        sf.makeImageSnapshot().save(out, skia.kPNG)
def chunks(l, n=74):
    out, cur = [], ""
    for w in l.split():
        if cur and (len(cur) + len(w) + 1 > n or (len(cur) > 34 and cur[-1] in ",.;:?")): out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    if out and len(cur) < 14 and len(out[-1]) + len(cur) < n + 12: out[-1] += " " + cur; return out
    return out + [cur]
def load(path): import importlib.util as u; sys.path[:0] = [str(HERE / "lib"), str(HERE / "course"), str(ROOT)]; m = u.spec_from_file_location("f_" + pathlib.Path(path).stem, path); x = u.module_from_spec(m); m.loader.exec_module(x); return x.films
def render(a):
    path, j, i, P, a0, a1, out = a; F = load(path)[j]; sf = skia.Surface(W, H); import numpy as np
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "1", out], stdin=subprocess.PIPE)
    for f in range(a0, a1):
        with sf as c: F.frame(c, i, P, f)
        pr.stdin.write(sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    pr.stdin.close(); assert pr.wait() == 0; return out
def ts(x): return "%02d:%02d:%02d,%03d" % (x // 3600, x // 60 % 60, x % 60, x * 1000 % 1000)
def make(path, j, workers=12):
    F = load(path)[j]; P, D = F.plan(); B = HERE / "build" / F.name; B.mkdir(parents=True, exist_ok=True); jobs = []
    for i, p in enumerate(P):
        n = round(p["dur"] * FPS)
        for a in range(0, n, 150): jobs.append((str(path), j, i, P, a, min(n, a + 150), str(B / f"{i:02d}_{a:05d}.mp4")))
    with ProcessPoolExecutor(workers) as e: segs = list(e.map(render, jobs))
    (B / "list.txt").write_text("".join(f"file '{x}'\n" for x in segs)); import soundfile as sf, numpy as np
    au = np.zeros(int((D + .5) * 24000), "f4")
    for p in P:
        for w, t in p["wavs"]: x, r = sf.read(w, dtype="f4"); assert r == 24000; o = int(t * r); au[o:o + len(x)] += x
    sf.write(B / "voice.wav", au, 24000); caps = [(p["start"] + a, p["start"] + e, c) for p in P for a, e, c in p["caps"]]; O = HERE / "out" / ("course" if "course" in str(path) else ""); srt = O / f"{F.name}.srt"; srt.write_text("".join(f"{n + 1}\n{ts(a)} --> {ts(e)}\n{c}\n\n" for n, (a, e, c) in enumerate(caps)))
    out = O / f"{F.name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(B / "list.txt"), "-i", str(B / "voice.wav"), "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", "-metadata", f"title={F.title}", "-movflags", "+faststart", "-shortest", str(out)], check=True); print(f"{out.name}: {D:.0f}s")
if __name__ == "__main__":
    if sys.argv[1] == "still": load(sys.argv[2])[int(sys.argv[3])].still(int(sys.argv[4]), float(sys.argv[5]), sys.argv[6])
    elif sys.argv[1] == "sheet":  # one frame per narration line, to check layouts before rendering
        F = load(sys.argv[2])[int(sys.argv[3])]; P, D = F.plan(); ims = []
        for i, p in enumerate(P):
            for q in ([p["beats"][k + 1] - .1 for k in range(len(p["beats"]) - 1)] + [p["dur"] - .4]):
                s = skia.Surface(W, H)
                with s as c: F.frame(c, i, P, int(q * FPS))
                ims.append(s.makeImageSnapshot())
        cols = 3; w = 640; h = 360; rows = -(-len(ims) // cols); s = skia.Surface(cols * w, rows * h); p = skia.Paint(AntiAlias=True)
        with s as c: [c.drawImageRect(m, skia.Rect.MakeXYWH(n % cols * w, n // cols * h, w - 4, h - 4), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p) for n, m in enumerate(ims)]
        s.makeImageSnapshot().save(sys.argv[4], skia.kPNG); print(f"{F.name}: {D:.0f}s, {len(ims)} frames")
    elif sys.argv[1] == "ends":  # the last frame of every scene: ends film.py out.png [first scene] [last scene]
        F = load(sys.argv[2])[0]; P, D = F.plan(); ims = []; R = list(range(len(P)))[slice(*map(int, sys.argv[4:6]))] if len(sys.argv) > 4 else range(len(P))
        for i in R:
            s = skia.Surface(W, H)
            with s as c: F.frame(c, i, P, int((P[i]["dur"] - .45) * FPS))
            ims.append(s.makeImageSnapshot())
        cols, w, h = 3, 660, 371; rows = -(-len(ims) // cols); s = skia.Surface(cols * w, rows * h); p = skia.Paint(AntiAlias=True)
        with s as c: [c.drawImageRect(m, skia.Rect.MakeXYWH(n % cols * w, n // cols * h, w - 4, h - 4), skia.SamplingOptions(skia.CubicResampler.Mitchell()), p) for n, m in enumerate(ims)]
        s.makeImageSnapshot().save(sys.argv[3], skia.kPNG); print(f"{F.name}: {D:.0f}s, {len(P)} scenes")
    else: [make(pathlib.Path(sys.argv[2]).resolve(), j) for j in (range(len(load(sys.argv[2]))) if len(sys.argv) < 4 else [int(sys.argv[3])])]
