"""3D clips for the technical course. Each clip is a function of a frame number; text is added later by the 2D engine at the
anchor points written to labels.json. Usage (through video/lesson/blender.sh style): clips.py -- NAME [FIRST LAST] | NAME still F out.png"""
import bpy, json, math, os, pathlib, random, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = pathlib.Path(__file__).resolve(); src = (HERE.parents[1] / "lesson/world.py").read_text().split("# ---------------------------------------------------------------- stations")[0].replace("__file__", repr(str(HERE.parents[1] / "lesson/world.py"))); exec(src)
import numpy as np
FACT = json.loads((HERE.parent / "facts.json").read_text()); OUT = ROOT / "video/build/clips"; ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; A = {}
S.render.resolution_percentage = 100; CLIP = {}
def clip(name, n):
    def d(f): CLIP[name] = (f, n); return f
    return d
def floor(color="#dfe8f5", rad=11, loc=(0, 0, -.2)): box((600, 300, .2), (0, 60, -.5), "#f1f4f8", None, 0); disc(rad, .4, loc, color)
def look(loc, at, lens=42): cam.location = loc; cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
_rod = {}
def rod(a, b, r, color, mat=MATTE):
    def make(): bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1, vertices=14); bpy.ops.object.shade_smooth()
    o = add(bpy.data.objects.new("rod", mesh(("rod",), make)), (0, 0, 0), color, mat); span(o, a, b, r); return o
def span(o, a, b, r, k=1):
    a, b = Vector(a), Vector(b); b = a + (b - a) * k; d = b - a; L = max(d.length, 1e-4); o.location = (a + b) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.scale = (max(r, 1e-4), max(r, 1e-4), L)
def arrow(a, b, r, color): return rod(a, b, r, color), ball(r * 2.6, b, color)
def setarrow(p, a, b, r, k=1): e = Vector(a) + (Vector(b) - Vector(a)) * k; span(p[0], a, e, r if k > .01 else 0); p[1].location = e; p[1].scale = (1 if k > .01 else 1e-4,) * 3
def vis(o, k): o.scale = (max(k, 1e-4),) * 3
def tint(o, c): o.color = lin(c) if isinstance(c, str) else c
# ------------------------------------------------------------------ memory: scattered objects against one flat row
@clip("memory", 420)
def _():
    floor("#e8e2f8", 13); n = 8; rr = random.Random(11); px = [(i - 3.5) * 1.15 for i in range(n)]; P = [box((.95, .95, .5), (x, -4.2, .2), "#c9ced6", None, .08) for x in px]; spots = [(-8.2, 3.6), (4.6, 5.6), (-2.6, 1.2), (8.6, 1.4), (-5.4, 6.4), (1.6, 2.6), (-7.2, -.6), (6.4, -1.2)]
    junk = [box((rr.uniform(.6, 1.4), rr.uniform(.6, 1.4), rr.uniform(.3, .9)), (x, y, .15), "#eceef2", None, .08) for x, y in [(-9.6, 1.4), (-4.6, 3.4), (-.6, 5.6), (2.6, 7.2), (4.2, 1.2), (6.9, 3.6), (9.6, 4.2), (-7.9, 7.4), (-1.0, 3.2), (3.6, 3.9), (-5.2, 1.2), (8.9, -1.6), (.9, .2), (-3.1, 7.6), (6.2, 7.2)]]
    O = [box((1.5, 1.5, .95), (x, y, .42), ORANGE, None, .12) for x, y in spots]; R = [rod((0, 0, 0), (1, 0, 0), .03, "#8b93a3") for _ in O]; F = [(i - 3.5) * .86 for i in range(n)]; b = ball(.36, (0, 0, 2), INK)
    def f(t):
        m = ramp(t, 285, 60)
        for i in range(n):
            vis(P[i], pop(t, 4 + i * 4, 14) * (1 - ramp(t, 275, 20))); k = ramp(t, 285 + i * 3, 42); x, y = spots[i]; O[i].location = (mix(x, F[i], k), mix(y, -2.2, k), .42 + 2.6 * math.sin(math.pi * k)); q = pop(t, 50 + i * 6, 14) * mix(1, .55, k); O[i].scale = (max(q, 1e-4),) * 3; tint(O[i], mix(lin(ORANGE), lin("#7a5bd0"), k)); span(R[i], (px[i], -4.2, .5), (x, y, .9), .035 * (t < 280), ramp(t, 60 + i * 6, 16))
        for j in junk: vis(j, pop(t, 30, 20) * (1 - .0 * m))
        if t < 280: u = max(0, min(15.999, (t - 130) / 9)); i = int(u); st = lambda z: (px[z // 2], -4.2, .95) if z % 2 == 0 else (*spots[z // 2], 1.35); a, c = Vector(st(i)), Vector(st(min(15, i + 1))); w = ease(u - i); b.location = a.lerp(c, w) + Vector((0, 0, 1.1 * math.sin(math.pi * w))); vis(b, pop(t, 118, 12) * (1 - ramp(t, 276, 8)))
        else: w = max(0, min(1, (t - 358) / 34)); b.location = (mix(F[0], F[-1], w), -2.2, 1.12); vis(b, pop(t, 348, 10))
        A.update(list=(px[0] - .5, -4.2, .3), obj=(spots[1][0], spots[1][1], 1.2), row=(0, -2.2, .2), ball=b.location + Vector((0, 0, .6))); look((0, -21, 15), (0, .9, 0), 42)
    return f
# ------------------------------------------------------------------ the border between two languages
@clip("border", 400)
def _():
    box((600, 300, .2), (0, 60, -.6), "#f1f4f8", None, 0); disc(5.2, .5, (-7.4, 0, -.25), "#d6e4f7"); disc(5.2, .5, (7.4, 0, -.25), "#f6ddd0"); box((5.4, 1.5, .24), (0, 0, -.06), "#b9c0cc", None, .06); gate = box((1.9, 1.9, 2.2), (-7.6, 0, 1.1), BLUE, None, .16)
    N = [(5.0, -2.2), (6.6, .4), (5.2, 2.6), (8.2, 2.9), (8.6, -.2), (7.6, -2.9), (10.2, 1.5), (10.4, -1.8)]; E = [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (0, 5), (3, 6), (4, 6), (4, 7), (5, 7), (6, 7)]; L = [rod((*N[a], .4), (*N[b], .4), .05, "#a6afbd") for a, b in E]; D = [ball(.46, (*p, .45), "#c9ced6") for p in N]; m = ball(.34, (0, 0, 1), ORANGE); job = box((1.15, 1.15, 1.0), (0, 0, 1), ORANGE, None, .12); G = (-6.2, 0, .7)
    def f(t):
        u = (t - 50) / 26; i = int(u) if u >= 0 else -1
        for j, d in enumerate(D): a = ramp(t, 50 + j * 26 + 20, 6) * (1 - ramp(t, 196, 10)) if j < 5 else 0; c = ramp(t, 288 + j * 5, 5); tint(d, mix(lin("#c9ced6"), lin(GREEN), max(a, c)))
        if 0 <= u < 5: w = u - i; p = Vector((*N[i], 1.1)); g = Vector(G); k = ease(w * 2) if w < .5 else ease(2 - w * 2); m.location = p.lerp(g, k) + Vector((0, 0, .8 * math.sin(math.pi * k))); vis(m, 1)
        else: vis(m, 0)
        if t < 290: k = ramp(t, 225, 55); job.location = Vector((-5.2, 0, .6)).lerp(Vector((3.6, 0, .6)), k)
        else: k = ramp(t, 335, 50); job.location = Vector((3.6, 0, .6)).lerp(Vector((-5.2, 0, .6)), k); tint(job, mix(lin(ORANGE), lin(GREEN), ramp(t, 326, 8)))
        if t < 290: tint(job, ORANGE)
        vis(job, pop(t, 206, 14)); A.update(left=(-7.4, -5.4, 0), right=(7.4, -5.4, 0), gate=(-7.6, 0, 2.7), msg=m.location + Vector((0, 0, .7)), job=job.location + Vector((0, 0, 1.1)), bridge=(0, 0, .6)); look((0, -28, 14.5), (0, .2, 0), 42)
    return f
# ------------------------------------------------------------------ attention: words look at each other
@clip("attn", 260)
def _():
    floor("#dbe9fb", 12.5); w = FACT["att_tokens"][1:-1]; M = np.array(FACT["att"])[1:-1, 1:-1]; M = M / M.sum(1, keepdims=True); n = len(w); x = [(i - (n - 1) / 2) * 2.05 for i in range(n)]
    B = [box((1.7, 1.0, .7), (x[i], 0, .55), WHITE, None, .12) for i in range(n)]; U = [box((1.7, 1.0, .7), (x[i], 0, 5.3), "#e9f1fd", None, .12) for i in range(n)]; R = {(q, i): rod((x[i], 0, .95), (x[q], 0, 4.9), .02, BLUE if q == 2 else ORANGE) for q in (2, 6) for i in range(n)}
    def f(t):
        for i in range(n): vis(B[i], pop(t, i * 3, 14)); vis(U[i], pop(t, 50 + i * 2, 14)); A[f"b{i}"] = (x[i], -.5, .55); A[f"u{i}"] = (x[i], -.5, 5.3); k2, k6 = ramp(t, 80, 20) * (1 - ramp(t, 160, 14)), ramp(t, 176, 20); tint(B[i], mix(lin(WHITE), lin(BLUE), min(1, M[2, i] * 3) * k2) if t < 168 else mix(lin(WHITE), lin(ORANGE), min(1, M[6, i] * 3) * k6)); tint(U[i], mix(lin("#e9f1fd"), lin(BLUE), k2 * (i == 2)) if t < 168 else mix(lin("#e9f1fd"), lin(ORANGE), k6 * (i == 6)))
        for (q, i), o in R.items(): k = ramp(t, (80 if q == 2 else 176) + i * 2, 24) * (1 - (ramp(t, 160, 14) if q == 2 else 0)); span(o, (x[i], 0, .95), (x[q], 0, 4.9), .012 + .62 * M[q, i] if k > .01 else 0, k)
        look((0, -25 + t * .004, 5.4), (0, 0, 3.55), 38)
    return f
# ------------------------------------------------------------------ vectors on a unit sphere
def sph(lat, lon, r=1): return (r * math.cos(lat) * math.cos(lon), r * math.cos(lat) * math.sin(lon), r * math.sin(lat))
def slerp(a, b, k): a, b = Vector(a), Vector(b); w = a.angle(b); return (a * math.sin((1 - k) * w) + b * math.sin(k * w)) / math.sin(w) if w > 1e-5 else a
@clip("sphere", 360)
def _():
    floor("#d2f1ea", 9, (0, 0, -.6)); c = Vector((0, 0, 3.7)); r = 3.0; rr = random.Random(5); P = []
    for lat in (-60, -30, 0, 30, 60): la = math.radians(lat); [rod(c + Vector(sph(la, i * math.pi / 24, r)), c + Vector(sph(la, (i + 1) * math.pi / 24, r)), .008, "#b9c4d0") for i in range(48)]
    for lo in range(0, 180, 30): [rod(c + Vector(sph(i * math.pi / 24, math.radians(lo), r)), c + Vector(sph((i + 1) * math.pi / 24, math.radians(lo), r)), .008, "#b9c4d0") for i in range(48)]
    claim, flood, hail, rep = [Vector(sph(math.radians(a), math.radians(b), r)) for a, b in ((8, -112), (30, -62), (-18, -84), (52, -150))]; dots = []
    while len(dots) < 60:
        v = Vector(sph(math.asin(rr.uniform(-.8, .95)), rr.uniform(-math.pi, 0), r))
        if min((v - u).length for u in (claim, flood)) > .7: dots.append(ball(.075, c + v, GREY))
    o0 = ball(.12, c, INK); V = [arrow(c, c + v, .045, k) for v, k in ((claim, ORANGE), (flood, GREEN), (hail, BLUE))]; arc = [ball(.045, c, INK) for _ in range(22)]; tr = [ball(.05, c, ORANGE) for _ in range(18)]; goal = slerp(claim, flood, .72) * 1.0
    def f(t):
        for i, d in enumerate(dots): vis(d, pop(t, 4 + i, 14))
        k = ramp(t, 250, 70); q = slerp(claim, goal, k); setarrow(V[0], c, c + q, .045, ramp(t, 70, 26)); setarrow(V[1], c, c + flood, .045, ramp(t, 105, 26)); setarrow(V[2], c, c + hail, .045, ramp(t, 140, 26) * (1 - ramp(t, 230, 14))); a = ramp(t, 175, 30)
        for i, d in enumerate(arc): u = i / 21; d.location = c + slerp(q, flood, u).normalized() * 1.25; vis(d, a if u <= a else 0)
        for i, d in enumerate(tr): u = i / 17; d.location = c + slerp(claim, goal, u).normalized() * r; vis(d, 1 if k > u + .02 else 0)
        A.update(claim=c + q * 1.1, flood=c + flood * 1.1, hail=c + hail * 1.12, angle=c + slerp(q, flood, .5).normalized() * 1.7, start=c + claim * 1.1, origin=c); g = math.radians(-8 + t * .045); look((-3.4 + 18 * math.sin(g), -18 * math.cos(g), 6), (-3.4, 0, 3.75), 46)
    return f
# ------------------------------------------------------------------ gradient descent
@clip("valley", 240)
def _():
    h = lambda x, y: .16 * x * x + .34 * y * y + .55 * math.sin(1.25 * x + .4) * math.cos(.9 * y) + .9; n = 60; s = 5.2; V = [((i / n * 2 - 1) * s, (j / n * 2 - 1) * s * .7, 0) for j in range(n + 1) for i in range(n + 1)]; V = [(x, y, h(x, y) * .42) for x, y, _ in V]; m = bpy.data.meshes.new("v"); m.from_pydata(V, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]); [setattr(p, "use_smooth", True) for p in m.polygons]
    box((600, 300, .2), (0, 60, -.6), "#f1f4f8", None, 0); add(bpy.data.objects.new("valley", m), (0, 0, 0), "#9db9f0"); Z = lambda x, y: h(x, y) * .42 + .006
    for j in range(0, n + 1, 5): [rod(V[j * (n + 1) + i], V[j * (n + 1) + i + 1], .009, "#6f92d8") for i in range(0, n)]
    for i in range(0, n + 1, 5): [rod(V[j * (n + 1) + i], V[(j + 1) * (n + 1) + i], .009, "#6f92d8") for j in range(0, n)]
    p = [(4.3, 2.9)]
    for _ in range(11): x, y = p[-1]; e = 1e-3; gx, gy = (h(x + e, y) - h(x - e, y)) / 2 / e, (h(x, y + e) - h(x, y - e)) / 2 / e; p.append((x - .42 * gx, y - .42 * gy))
    W3 = [Vector((x, y, Z(x, y) + .2)) for x, y in p]; b = ball(.2, W3[0], ORANGE); tr = [ball(.085, w, ORANGE) for w in W3]; ar = [arrow(a, a + (q - a) * .9, .035, RED) for a, q in zip(W3, W3[1:])]
    def f(t):
        u = max(0, min(len(W3) - 1.001, (t - 50) / 14)); i = int(u); k = ease(u - i); b.location = W3[i].lerp(W3[i + 1], k); vis(b, pop(t, 5, 14))
        for j, d in enumerate(tr): vis(d, 1 if u > j + .3 else 0)
        for j, q in enumerate(ar): setarrow(q, W3[j], W3[j] + (W3[j + 1] - W3[j]) * .95, .035, (ramp(t, 24, 18) if j == 0 else 0) * (1 - ramp(t, 64, 8)))
        A.update(ball=b.location + Vector((0, 0, .45)), start=W3[0] + Vector((0, 0, .5)), end=W3[-1] + Vector((0, 0, .6))); g = math.radians(24 - t * .05); look((15 * math.sin(g), -15 * math.cos(g), 12.5), (0, 0, 1.2), 44)
    return f
# ------------------------------------------------------------------ neighbor graph, shared by hnsw and acl
def graph(n, seed, m, lo=.62, w=5.6, d=3.5):
    r = random.Random(seed); P = []
    while len(P) < n:
        q = np.array([r.uniform(-w, w), r.uniform(-d, d)])
        if (q[0] / w) ** 2 + (q[1] / d) ** 2 < 1 and all(np.hypot(*(q - p)) > lo for p in P): P.append(q)
    P = np.array(P); D = np.hypot(*(P[:, None] - P[None]).transpose(2, 0, 1)); E = set()
    for i in range(n): [E.add((min(i, int(j)), max(i, int(j)))) for j in np.argsort(D[i])[1:m + 1]]
    nb = [[] for _ in range(n)]; [(nb[a].append(b), nb[b].append(a)) for a, b in E]; return P, sorted(E), nb
@clip("hnsw", 460)
def _():
    box((600, 300, .2), (0, 60, -1.4), "#f1f4f8", None, 0); P, E, nb = graph(90, 3, 4); Zs = (0, 3.2, 6.1); q = np.array([3.3, -1.0]); r = random.Random(1); L1 = sorted(r.sample(range(90), 20)); L2 = sorted(r.sample(L1, 4)); dist = lambda i: float(np.hypot(*(P[i] - q)))
    far = max(L2, key=dist); L2 = L2 if dist(far) > 5 else L2[:3] + [max(L1, key=dist)]; far = max(L2, key=dist); L1 = sorted(set(L1) | set(L2)); U = {}
    for lv, S0 in ((1, L1), (2, L2)):
        e = set()
        for i in S0: [e.add((min(i, j), max(i, j))) for j in sorted((j for j in S0 if j != i), key=lambda j: np.hypot(*(P[i] - P[j])))[:3]]
        U[lv] = e
    pl = [disc(6.6, .08, (0, 0, z - .16), c) for z, c in zip(Zs, ("#dcd5f8", "#e4def9", "#ece8fb"))]; [setattr(p, "scale", (1, .66, 1)) for p in pl]; at3 = lambda i, lv: Vector((P[i][0], P[i][1], Zs[lv] + .02)); N = {(i, 0): ball(.1, at3(i, 0), GREY) for i in range(90)}; N.update({(i, 1): ball(.13, at3(i, 1), GREY) for i in L1}); N.update({(i, 2): ball(.15, at3(i, 2), GREY) for i in L2})
    R0 = [rod(at3(a, 0), at3(b, 0), .014, "#a79ed0") for a, b in E]; R1 = [(lv, rod(at3(a, lv), at3(b, lv), .016, "#a79ed0")) for lv in U for a, b in U[lv]]; qs = [ball(.2, (q[0], q[1], z + .1), ORANGE) for z in Zs]; path = [(far, 2)]; cur = far
    for lv in (2, 1):
        ad = {i: [] for i in range(90)}; [(ad[a].append(b), ad[b].append(a)) for a, b in U[lv]]
        while True:
            j = min(ad[cur], key=dist)
            if dist(j) >= dist(cur): break
            cur = j; path.append((cur, lv))
        path.append((cur, lv - 1))
    vis0, order, C, top = {cur}, [], [(dist(cur), cur)], [(dist(cur), cur)]
    while C:
        C.sort(); d0, x = C.pop(0)
        if len(top) >= 8 and d0 > max(top)[0]: break
        order.append(x)
        for y in nb[x]:
            if y not in vis0:
                vis0.add(y); dy = dist(y)
                if len(top) < 8 or dy < max(top)[0]: C.append((dy, y)); top = sorted(top + [(dy, y)])[:8]
    seen = [cur]; [seen.append(y) for x in order for y in nb[x] if y not in seen]; best = [i for _, i in top]; PR = [rod(at3(*a), at3(*b), .05, ORANGE) for a, b in zip(path, path[1:])]; A["n"] = None; A.pop("n"); (OUT / "hnsw.json").write_text(json.dumps(dict(hops=len(path) - 1, seen=len(seen), expanded=len(order))))
    def f(t):
        for (i, lv), o in N.items(): k = pop(t, (3 + i * .5) if lv == 0 else 110 + lv * 26 + (i % 17), 14); done = t > 330 and lv == 0; gone = 1 - ramp(t, 322, 24) if lv else 1; on = any((i, lv) == p and t > 215 + j * 100 / len(path) for j, p in enumerate(path)); s = seen.index(i) if i in seen else 999; tint(o, ORANGE if on and not done else "#c9b6ff" if done and t > 335 + s * 1.5 and not (t > 425 and i in best[:5]) and s < 999 else VIOLET if t > 425 and lv == 0 and i in best[:5] else GREY); vis(o, k * gone * (1.7 if on or (t > 425 and lv == 0 and i in best[:5]) else 1.25 if done and t > 335 + s * 1.5 and s < 999 else 1))
        for (a, b), o in zip(E, R0): span(o, at3(a, 0), at3(b, 0), .014, ramp(t, 55, 36)) if 50 < t < 96 or t < 2 else None
        for lv, o in R1: k = ramp(t, 125 + lv * 26, 20) * (1 - ramp(t, 322, 24)); o.scale = (.016 * k + 1e-4, .016 * k + 1e-4, o.scale[2])
        for lv, p in enumerate(pl): p.scale = (1 * max(1e-3, ramp(t, 0 if lv == 0 else 90 + lv * 24, 20) * (1 - ramp(t, 322, 24) if lv else 1)), .66 * max(1e-3, ramp(t, 0 if lv == 0 else 90 + lv * 24, 20) * (1 - ramp(t, 322, 24) if lv else 1)), 1)
        for lv, o in enumerate(qs): vis(o, pop(t, 196 - lv * 4, 14) * (1 - ramp(t, 322, 24) if lv else 1))
        for j, (o, (a, b)) in enumerate(zip(PR, zip(path, path[1:]))): k = ramp(t, 215 + j * 100 / len(path), 100 / len(path)); k2 = ramp(t, 322, 24); span(o, at3(*a), at3(*b), .05 * (1 - k2) if k > .01 else 0, k)
        for lv, z in enumerate(Zs): A[f"l{lv}"] = (-6.6, 0, z + .1)
        A.update(q=(q[0], q[1], Zs[2] + .5), entry=at3(far, 2) + Vector((0, 0, .45)), q0=(q[0], q[1], .5)); u = ramp(t, 90, 60); v = ramp(t, 322, 34); g = math.radians(-14 + t * .03); D = 17 + 5.5 * u - 6 * v; look((D * math.sin(g), -D * math.cos(g), 8.4 + 3.2 * u - 1.2 * v), (0, 0, .2 + 2.6 * u - 2.4 * v), 40)
    return f
# ------------------------------------------------------------------ permissions on the graph: filter after, walk, scan
@clip("acl", 480)
def _():
    floor("#e3ddfa", 8.6); P, E, nb = graph(150, 8, 4, .5, 6.6, 4.4); q = np.array([.8, -.6]); d = np.hypot(*(P - q).T); o = np.argsort(d); r = random.Random(6); ok = {int(o[6]), int(o[19]), int(o[27]), int(o[38]), int(o[52]), int(o[60]), int(o[75]), int(o[90]), int(o[105]), int(o[118]), int(o[131]), int(o[144])}; at3 = lambda i, z=.28: Vector((P[i][0], P[i][1], z)); N = [ball(.13, at3(i), VIOLET if i in ok else GREY) for i in range(150)]; RR = [rod(at3(a), at3(b), .013, "#b4abd6") for a, b in E]; Q = ball(.22, (q[0], q[1], .4), ORANGE); near = [int(i) for i in o[:10]]
    start = int(o[140]); cur = start; path = [cur]
    while True:
        j = min(nb[cur], key=lambda i: d[i])
        if d[j] >= d[cur]: break
        cur = j; path.append(cur)
    vis0, order, C, top = {cur}, [], [(d[cur], cur)], []
    while C:
        C.sort(); d0, x = C.pop(0)
        if len(top) >= 4 and d0 > top[-1][0]: break
        order.append(x); top = sorted(top + ([(d[x], x)] if x in ok else []))[:4]
        for y in nb[x]:
            if y not in vis0: vis0.add(y); C.append((d[y], y))
    ringm = [ball(.2, at3(i, .2), RED) for i in near]; PR = [rod(at3(a, .3), at3(b, .3), .045, ORANGE) for a, b in zip(path, path[1:])]; sl = sorted(ok, key=lambda i: P[i][0]); SR = [rod((q[0], q[1], .4), at3(i), .03, VIOLET) for i in sl]; res = [i for _, i in top]; (OUT / "acl.json").write_text(json.dumps(dict(walked=len(path) + len(order), got=len(res), readable=len(ok), near_ok=sum(i in ok for i in near))))
    def f(t):
        A.update(q=(q[0], q[1], .95), start=at3(start, .8))
        for i, b in enumerate(N):
            k = pop(t, 2 + i * .3, 12); z = .28; c = VIOLET if i in ok else GREY; big = 1.25 if i in ok else 1
            if 90 <= t < 170 and i in near: c = RED if i not in ok else VIOLET; big = 1.5; k *= 1 if i in ok else 1 - ramp(t, 128, 16) * .999
            if 170 <= t < 330:
                s = path.index(i) * 3 if i in path else 60 + order.index(i) * 1.6 if i in order else 999
                if t > 190 + s: c, big = (VIOLET, 1.9) if i in ok and i in res else ("#f6b48f", 1.35)
            if t >= 330: j = sl.index(i) if i in sl else 999; big = 1.9 if t > 350 + j * 6 and j < 999 else big; k *= 1 if i in ok else .75
            tint(b, c); vis(b, k * big)
        for (a, b), o_ in zip(E, RR): k = ramp(t, 40, 24) * (1 - .0); o_.scale = (.013 * k + 1e-4, .013 * k + 1e-4, o_.scale[2])
        [vis(x, 0) for x in ringm]; vis(Q, pop(t, 70, 14))
        for j, (o_, (a, b)) in enumerate(zip(PR, zip(path, path[1:]))): k = ramp(t, 190 + j * 3, 4) * (1 - ramp(t, 320, 10)); span(o_, at3(a, .3), at3(b, .3), .045 if k > .01 else 0, max(k, .01))
        for j, (o_, i) in enumerate(zip(SR, sl)): k = ramp(t, 350 + j * 6, 8); span(o_, (q[0], q[1], .4), at3(i), .03 if k > .01 else 0, max(k, .01))
        g = math.radians(-10 + t * .03); look((15.5 * math.sin(g), -15.5 * math.cos(g), 11), (0, 0, .1), 44)
    return f
# ------------------------------------------------------------------ KV cache blocks
@clip("kv", 360)
def _():
    floor("#dbe9fb", 10.5); W2, H2 = 16, 8; G2 = [((i - 7.5) * .95, (j - 3.5) * .95) for j in range(H2) for i in range(W2)]; slab = [box((.82, .82, .1), (x, y, .05), "#eef1f5", None, .03) for x, y in G2]; cube = [box((.74, .74, .62), (x, y, .42), BLUE, None, .08) for x, y in G2]
    ev = []; free = list(range(len(G2))); col2 = dict(a=BLUE, b=ORANGE, c=AQUA, d=MAGENTA, e=YELLOW); own = {}
    def take(t, r, n, gap): [(ev.append((t + i * gap, free[0], r)), own.setdefault(r, []).append(free.pop(0))) for i in range(n)]
    def give(t, r): [ev.append((t, s, None)) for s in own[r]]; free.extend(own.pop(r)); free.sort()
    take(20, "a", 26, .9); take(60, "b", 14, .9); take(90, "c", 34, .9); take(130, "a", 5, 11); take(133, "b", 6, 11); take(136, "c", 6, 11); give(205, "b"); take(222, "d", 24, .9); take(262, "e", 12, .9); take(280, "a", 4, 12); take(283, "c", 4, 12); ev.sort(key=lambda e: e[0])
    def f(t):
        st = {}; [st.__setitem__(s, (r, a)) for a, s, r in ev if a <= t]
        for s, c in enumerate(cube):
            r, a = st.get(s, (None, 0)); k = pop(t, a, 9) if r else (1 - ramp(t, a, 9) if s in st else 0); vis(c, k); tint(c, col2[r]) if r else None
        A.update(grid=(-7.9, -3.9, 0), top=(0, 3.9, .8)); A["used"] = (float(sum(1 for v in st.values() if v[0])), 0, 0); g = math.radians(-16 + t * .045); look((17 * math.sin(g), -17 * math.cos(g), 12.5), (0, -.2, 0), 42)
    return f
# ------------------------------------------------------------------ the teacher, as transparent sprites: pose x blink x mouth
POSES = ["rest", "wave1", "wave2", "point", "think"]
@clip("robot", len(POSES) * 2 * 5)
def _():
    S.render.film_transparent = True; S.render.resolution_x = S.render.resolution_y = 640; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; r = Robot((0, 0, 0)); r.root.location = (0, 0, 0)
    def f(t):
        p, e, m = POSES[t // 10], t // 5 % 2, t % 5; l = m / 4; s = lambda n: p == n; r.head.rotation_euler = (0, .1 if s("think") else 0, .3 if s("point") else -.25 if s("think") else 0)
        for y in r.eye: y.scale = (1, .35, .12 if e else 1)
        r.mouth.scale = (1 - .25 * l, 1, .6 + 2.1 * l); r.arm[0].rotation_euler = (0, .3, 0); r.arm[1].rotation_euler = (0, -2.4 + (.3 if s("wave2") else -.1), 0) if p.startswith("wave") else (-1.1, -1.1, 0) if s("point") else (-1.9, .35, 0) if s("think") else (0, -.3, 0); look((0, -12, 2.4), (0, 0, 2.1), 62)
    return f
draw, n = CLIP[NAME]; f = draw(); D = OUT / NAME; D.mkdir(parents=True, exist_ok=True); ext = "png" if NAME == "robot" else "jpg"
if ext == "jpg": S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 93
def anchors():
    bpy.context.view_layer.update(); o = {}
    for k, v in A.items():
        if k == "used": o[k] = [v[0], 0]; continue
        p = world_to_camera_view(S, cam, Vector(v)); o[k] = [round(p.x, 4), round(1 - p.y, 4)]
    return o
if ARGS[1] == "still":
    for a in ARGS[2].split(","): f(int(a)); S.render.filepath = ARGS[3].replace("%", a); bpy.ops.render.render(write_still=True)
else:
    a, b = int(ARGS[1]), min(int(ARGS[2]), n); L = {}
    for t in range(n):  # anchors for every frame are cheap
        if a == 0: f(t); L[t] = anchors()
    if a == 0: (OUT / f"{NAME}.labels.json").write_text(json.dumps(L))
    for t in range(a, b):
        p = D / f"{t:04d}.{ext}"
        if not p.exists(): f(0) if t == a else None; f(t); S.render.filepath = str(p); bpy.ops.render.render(write_still=True)
