"""Shared by lessons 29-35: the measured results, and one colour for each language."""
from kit import *
RU, PY, NP, GR = "#c2571a", "#3f6fb5", "#8fb0dc", "#c9ced6"
TX, WK, MA, SH = "bench/versus/text.py", "bench/versus/walk.py", "bench/versus/mistakes/", "crates/versus/src/text.rs"
RES = [json.loads(l) for l in (ROOT / "bench/versus/results.jsonl").read_text().split("\n") if l.strip()]
def R(**kw):
    """The last result line that matches."""
    r = [x for x in RES if all(k in x if v is ... else x.get(k) == v for k, v in kw.items())]; assert r, kw; return r[-1]
def legend(g, y=205, a=1, third=None):
    x = 140
    for c, n in [(PY, "Python"), (RU, "Rust")] + ([(NP, third)] if third else []): g.box(x, y - 24, 30, 30, c, a, 6); g.text(x + 42, y, n, 28, "demi", INK, a); x += 90 + g.width(n, 28, "demi")
def pair(g, left, right, t=99, a1=1, a2=1, hl=None, hr=None, y=250, w=805, size=24, names=("Python", "Rust")):
    """Python on the left, Rust on the right."""
    h1 = g.code(140, y, w, left, a1, hl, name=names[0], maxsize=size); h2 = g.code(1780 - w, y, w, right, a2, hr, name=names[1], maxsize=size)
    g.box(140, y, w, 6, PY, a1, 3); g.box(1780 - w, y, w, 6, RU, a2, 3); return y + max(h1 or 0, h2 or 0)
def error(g, x, y, w, text, a=1, size=23):
    """What the compiler says: red first line, the rest plain."""
    if a <= 0: return 0
    L = text.split("\n"); size = min(size, (w - 56) / max(len(l) for l in L) / .602); h = size * 1.45 * len(L) + 36; g.box(x, y, w, h, "#2a1618", a, 14)
    for i, l in enumerate(L): c = "#ff9b93" if l.startswith("error") else "#ffc078" if "^" in l else "#8fb8ff" if set(l.strip()) <= set("|- ") else "#f0e6e6"; g.text(x + 28, y + 20 + size * 1.45 * (i + .75), l, size, "bold" if l.startswith("error") else "regular", c, a, fam=MONO)
    return h
def out(g, x, y, t, ok=None, a=1, size=32):
    """One line of program output."""
    g.mark(x + 20, y - 11, ok, 19, a) if ok is not None else None; g.text(x + (54 if ok is not None else 0), y, t, size, "bold", GOOD if ok else BAD if ok is False else INK, a, fam=MONO)
