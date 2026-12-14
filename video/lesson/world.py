"""The lesson's 3D world, rendered with Blender:
  Blender -b --factory-startup -P .../video/lesson/world.py -- still SCENE SECONDS out.png
  Blender -b --factory-startup -P .../video/lesson/world.py -- render FIRST_FRAME LAST_FRAME
Nothing is keyframed. Every frame is computed from the narration time, and a frame equal to the one before is linked, not rendered."""
import bpy, json, math, os, pathlib, random, sys
from mathutils import Vector
ROOT = pathlib.Path(__file__).resolve().parents[2]; B = ROOT / "video/build/lesson"; PLAN = json.loads((B / "plan.json").read_text()); FPS, SC, LOUD, N = PLAN["fps"], {p["name"]: p for p in PLAN["scenes"]}, PLAN["loud"], PLAN["num"]
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = "#257de0 #f47230 #00b894 #f2a600 #ee7fac #0a8f1e #6a4ce2 #dc3c3d".split(); INK, GREY, PALE, WHITE, MUTED = "#16181d", "#a9b1bc", "#dfe3e9", "#ffffff", "#5b616b"
def lin(h): return tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))) + (1.,)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def ramp(t, a, d=.7): return ease((t - a) / d)
def pop(t, a, d=.5):
    x = min(1, max(0, (t - a) / d)); return 0 if x <= 0 else 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2
def mix(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * k
# ---------------------------------------------------------------- scene setup
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = bpy.context.collection
S.render.engine = "BLENDER_EEVEE"; S.render.resolution_x, S.render.resolution_y = 1920, 1080; S.eevee.taa_render_samples = 24; S.view_settings.view_transform = "Standard"; S.render.film_transparent = False; S.render.use_persistent_data = True
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; bg = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = lin("#eef1f5"); bg.inputs[1].default_value = .66
nt = W.node_tree; sky = nt.nodes.new("ShaderNodeBackground"); sky.inputs[0].default_value = lin(os.environ.get("SKY", "#f7f9fc")); lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMixShader"); wo = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD"); nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(sky.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], wo.inputs[0])
def material(name, rough, emit):
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; b = next(n for n in T.nodes if n.type == "BSDF_PRINCIPLED"); o = T.nodes.new("ShaderNodeObjectInfo"); T.links.new(o.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit: T.links.new(o.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit; b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    return m
MATTE, INKM = material("matte", .55, 0), material("ink", .9, 0); GLOW = material("glow", .5, .9)
def sun(rot, power, size, shadow=True): l = bpy.data.lights.new("sun", "SUN"); l.energy, l.angle, l.use_shadow = power, size, shadow; o = bpy.data.objects.new("sun", l); o.rotation_euler = rot; C.objects.link(o)
sun((math.radians(48), math.radians(14), math.radians(28)), 2.3, .25); sun((math.radians(62), 0, math.radians(-50)), .5, .5, False)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); C.objects.link(cam); S.camera = cam; cam.data.clip_end = 400
FONT = {k: bpy.data.fonts.load(str(ROOT / f"video/build/fonts/AvenirNext{v}.ttf")) for k, v in dict(b="Bold", d="DemiBold", m="Medium").items()}
# ---------------------------------------------------------------- objects
ST, OBJ, HOME = {}, [], {}; _mesh = {}; CUR = [None]
def add(o, loc, color, mat=MATTE, par=None):
    C.objects.link(o); o.location = loc; o.color = lin(color); o.data.materials.append(mat) if o.data and not len(o.data.materials) else None; o.parent = par; OBJ.append(o); o["st"] = CUR[0] or ""; HOME[o.name] = (tuple(loc), tuple(o.rotation_euler)); return o
def mesh(key, make):
    if key not in _mesh: make(); o = bpy.context.object; _mesh[key] = o.data; bpy.data.objects.remove(o)
    return _mesh[key]
def box(size, loc, color, par=None, r=.08, mat=MATTE):
    def make():
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(scale=True)
        if r: bpy.ops.object.shade_smooth(); m = o.modifiers.new("b", "BEVEL"); m.width = min(r, min(size) * .48); m.segments = 5; m.harden_normals = True; bpy.ops.object.modifier_apply(modifier="b")
    return add(bpy.data.objects.new("box", mesh(("box", size, r), make)), loc, color, mat, par)
def ball(rad, loc, color, par=None, mat=MATTE, seg=28):
    def make(): bpy.ops.mesh.primitive_uv_sphere_add(radius=rad, segments=seg, ring_count=seg // 2); bpy.ops.object.shade_smooth()
    return add(bpy.data.objects.new("ball", mesh(("ball", rad, seg), make)), loc, color, mat, par)
def disc(rad, h, loc, color, par=None):
    def make(): bpy.ops.mesh.primitive_cylinder_add(radius=rad, depth=h, vertices=96); o = bpy.context.object; bpy.ops.object.shade_smooth(); m = o.modifiers.new("b", "BEVEL"); m.width = min(.12, h * .4); m.segments = 4; m.limit_method = "ANGLE"; m.harden_normals = True; bpy.ops.object.modifier_apply(modifier="b")
    return add(bpy.data.objects.new("disc", mesh(("disc", rad, h), make)), loc, color, MATTE, par)
def text(s, loc, size=.6, color=INK, al="CENTER", w="d", par=None, depth=.02):
    d = bpy.data.curves.new("text", "FONT"); d.body = s; d.font = FONT[w]; d.size = size; d.align_x = al; d.align_y = "CENTER"; d.extrude = depth; d.resolution_u = 5; o = bpy.data.objects.new("text", d); o.rotation_euler = (math.pi / 2, 0, 0); return add(o, loc, color, INKM, par)
def empty(loc, par=None): o = bpy.data.objects.new("e", None); C.objects.link(o); o.location = loc; o.parent = par; OBJ.append(o); o["st"] = CUR[0] or ""; HOME[o.name] = (tuple(loc), (0, 0, 0)); return o
def put(o, loc=None, rot=None, s=None, color=None, body=None):
    key = (loc and tuple(round(v, 3) for v in loc), rot and tuple(round(v, 3) for v in rot), s if s is None else (round(s, 3) if not isinstance(s, (tuple, list)) else tuple(round(v, 3) for v in s)), color, body)
    if ST.get(o.name) == key: return
    ST[o.name] = key
    if loc: o.location = loc
    if rot: o.rotation_euler = rot
    if s is not None: z = (s,) * 3 if not isinstance(s, (tuple, list)) else s; o.scale = tuple(max(v, .0001) for v in z)
    if color: o.color = lin(color) if isinstance(color, str) else color
    if body is not None: o.data.body = body
def home(o): return HOME[o.name][0]
def off(o, dx=0, dy=0, dz=0): h = home(o); return (h[0] + dx, h[1] + dy, h[2] + dz)
def page(loc, par=None, w=1.0, h=1.4, strip=None):
    p = box((w, .08, h), loc, WHITE, par, .05); n = 5
    for i in range(n): box((w * (.45 if i == 0 else (.76, .7, .76, .55)[i % 4]), .02, h * .07), (-w * (.5 - .12) + w * (.45 if i == 0 else (.76, .7, .76, .55)[i % 4]) / 2, -.045, h * (.33 - i * .165)), MUTED if i == 0 else "#cdd3db", p, 0)
    if strip: p["strip"] = box((w, .1, h * .14), (0, 0, -h * .62), strip, p, .03).name
    return p
class Robot:
    """The teacher: a head with a screen, a body and two arms, floating a little above the floor."""
    def __init__(s, loc, color=BLUE, blind=False):
        s.root = empty(loc); s.body = box((1.5, 1.1, 1.5), (0, 0, 1.25), WHITE, s.root, .42); box((.62, .06, .3), (0, -.56, 1.35), color, s.root, .1); s.head = empty((0, 0, 2.35), s.root); box((2.1, 1.5, 1.5), (0, 0, .55), WHITE, s.head, .5); box((1.66, .16, 1.04), (0, -.72, .55), INK, s.head, .22)
        s.eye = [ball(.17, (x, -.82, .68), "#8fe3ff" if not blind else GREY, s.head, GLOW) for x in (-.38, .38)]; s.mouth = box((.5, .05, .1), (0, -.83, .28), "#8fe3ff" if not blind else GREY, s.head, .04, GLOW); box((.07, .07, .4), (0, 0, 1.45), GREY, s.head, .02); s.tip = ball(.14, (0, 0, 1.7), color, s.head); s.band = box((1.9, .2, .46), (0, -.8, .68), RED, s.head, .08) if blind else None
        s.arm = [empty((x, -.05, 1.65), s.root) for x in (-.9, .9)]
        for a in s.arm: box((.3, .3, .95), (0, 0, -.42), PALE, a, .14); ball(.2, (0, 0, -.95), color, a)
    def pose(s, T, t, k=1, loc=None, talk=True, look=0, wave=0, point=0, turn=0):
        q = math.floor(T * 12) / 12; l = LOUD[min(len(LOUD) - 1, int(T * 12))] if talk else 0; h = loc or home(s.root); put(s.root, (h[0], h[1], h[2] + .16 + .05 * math.sin(q * 1.9)), (0, 0, turn), k); put(s.head, rot=(.03 * math.sin(q * 1.3), .05 * math.sin(q * .8), look + .08 * math.sin(q * .6)))
        b = .12 if q % 4.1 < .14 else 1; [put(e, s=(1, .35, b)) for e in s.eye]; put(s.mouth, s=(1 - .25 * l, 1, .6 + 2.1 * l)); put(s.arm[0], rot=(0, .28 + .04 * math.sin(q * 1.9), 0)); put(s.arm[1], rot=(-1.25 * point, -.28 - 2.35 * wave - .1 * point + (.3 * math.sin(q * 9) * wave), 0))
class Bars:
    """Upright bars on the floor with a value above and a name below."""
    def __init__(s, x, rows, hi, height=3.6, w=1.1, gap=1.9, y=0, fmt="{:.0f}%", par=None, size=.6):
        s.fmt, s.h, s.items = fmt, height / hi, []; s.base = box((gap * (len(rows) - 1) + w + 1.1, 1.5, .95), (x + gap * (len(rows) - 1) / 2, y, .47), WHITE, par, .08)
        for i, (n, v, c) in enumerate(rows): X = x + i * gap; s.items.append((box((w, .8, 1), (X, y, .5), c, par, .06), text(fmt.format(v), (X, y - .45, 0), size, INK, w="b", par=par), [text(l, (X, y - .78, (.66 if "\n" in n else .48) - j * .34), .31, INK, par=par) for j, l in enumerate(n.split("\n"))], v, X, y))
    def show(s, t, starts, d=1.0, hide=0):
        put(s.base, s=ramp(t, starts[0] - .5, .5) * (1 - hide))
        for (b, n, ls, v, X, y), a in zip(s.items, starts):
            k = ramp(t, a, d) * (1 - hide); h = max(v * s.h * k, .02); z = .95; on = 1 if t > a and hide < 1 else 0; put(b, (X, y, z + h / 2), s=(1, 1, h) if on else 0); put(n, (X, y - .42, z + h + .42), s=on, body=s.fmt.format(v * k)); [put(l, s=on * ramp(t, a, .4)) for l in ls]
# ---------------------------------------------------------------- stations, 44 units apart
X = {n: i * 44. for i, n in enumerate(("hello", "why", "five", "cut", "map", "door", "rank", "gate", "rust", "quiz", "bye"))}; TINT = dict(hello="#dbe9fb", why="#dbe9fb", five="#e9ecf1", cut="#d6e6fa", map="#d2f1ea", door="#e3ddfa", rank="#fbe3d6", gate="#e3ddfa", rust="#fbe3d6", quiz="#fdeecb", bye="#dbe9fb"); DRAW = {}; GROUND = os.environ.get("GROUND", "#f2f3f4")
box((1400, 300, .2), (220, 60, -.5), GROUND, None, 0)
def station(name, width=9.4):
    def d(f): CUR[0] = name; o = empty((X[name], 0, 0)); disc(width, .4, (0, 0, -.2), TINT[name], o); DRAW[name] = f(o); CUR[0] = None
    return d
def at(p, i, word, pre=0): l = p["lines"][i]; k = l.lower().find(word.lower()); assert k >= 0, (word, l); return p["beats"][i] + (p["ends"][i] - p["beats"][i]) * k / len(l) - pre
def shot(name, loc, look, lens=42): return (X[name] + loc[0], loc[1], loc[2]), (X[name] + look[0], look[1], look[2]), lens
def blendshot(a, b, k): return mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)
@station("hello")
def _(o):
    r = Robot((X["hello"] - 3.2, 0, 0)); P = [(-.2, BLUE), (1.5, AQUA), (3.2, VIOLET), (4.9, ORANGE), (6.6, MAGENTA)]; b = [box((1.25, 1.25, 1.25), (x, .6, .65), c, o, .18) for x, c in P]; n = [text(str(i + 1), (x, -.06, .65), .75, WHITE, par=o, w="b") for i, (x, _) in enumerate(P)]; h = text("Your AI, with your documents", (3.2, .5, 3.4), .62, INK, par=o, w="b")
    def draw(T, t, p):
        r.pose(T, t, wave=ramp(t, .6, .5) * (1 - ramp(t, 3.6, .6)), look=.25 * ramp(t, 4.5)); a = at(p, 1, "five small"); put(h, s=pop(t, max(5.2, p["beats"][1] + .2))); [put(q, s=pop(t, a + i * .22)) for i, q in enumerate(b)]; [put(q, s=pop(t, a + .1 + i * .22)) for i, q in enumerate(n)]
        return blendshot(shot("hello", (-3.2, -10, 2.8), (-3.2, 0, 2.15)), shot("hello", (1.2, -16.5, 4), (1.2, 0, 2.2)), ramp(t, 3.4, 2.2))
    return draw
@station("why")
def _(o):
    r = Robot((X["why"] - 3.4, 0, 0)); sh = [box((6.4, 1.3, .16), (4, .4, z), "#c9b79c", o, .03) for z in (.5, 2.25, 4.0)]; pg = [page((1.5 + (i % 6) * 1.0, .3, 1.32 + i // 6 * 1.75), o, .82, 1.4) for i in range(12)]; q = [text("How much did services earn?", (-3.4, -.4, 5.35), .48, INK, par=o), text("?", (-5.6, -.4, 3.9), 1.3, ORANGE, par=o, w="b"), text("?", (-1.2, -.4, 4.2), 1.0, ORANGE, par=o, w="b")]; an = text("$109 billion", (-3.4, -.4, 5.35), .68, GREEN, par=o, w="b"); rag = text("Find.  Read.  Answer.", (3.9, -.3, 5.9), .62, BLUE, par=o, w="b"); pick = [2, 7, 10]
    def draw(T, t, p):
        a = at(p, 1, "search your"); h = at(p, 1, "hand the"); ans = at(p, 1, "answers from"); r.pose(T, t, look=.5 * ramp(t, a) * (1 - ramp(t, ans)), point=.9 * ramp(t, h) * (1 - ramp(t, ans))); g = at(p, 0, "simply guess"); put(q[0], s=pop(t, at(p, 0, "ask about")) * (1 - ramp(t, ans - .2, .3))); [put(z, s=pop(t, g + i * .2) * (1 - ramp(t, p["beats"][1], .4))) for i, z in enumerate(q[1:])]; put(an, s=pop(t, ans + .5)); put(rag, s=pop(t, p["beats"][2] + .3))
        for i, z in enumerate(pg):
            if i in pick: j = pick.index(i); k = ramp(t, a + j * .35, .5); m = ramp(t, h + j * .25, 1.1); e = (-2.1 + j * .42, -1.5 - j * .12, 1.65 + j * .12); s0 = off(z, 0, -.7 * k, .1 * k); l = mix(s0, e, m); put(z, (l[0], l[1], l[2] + 1.6 * math.sin(math.pi * m)), (0, 0, -.18 * m), 1)
        return blendshot(shot("why", (-1.2, -14.5, 4.2), (-1.2, 0, 3.3)), shot("why", (.6, -17, 4.2), (.6, 0, 2.75)), ramp(t, p["beats"][1], 1.6))
    return draw
JOBS = [("Cut", BLUE, "cut the doc"), ("Map", AQUA, "place them"), ("Doors", VIOLET, "check who"), ("Rank", ORANGE, "rank the"), ("Test", MAGENTA, "and test it")]
@station("five", 10.6)
def _(o):
    P = [empty((-7.2 + i * 3.6, 0, 0), o) for i in range(5)]; [disc(1.45, .9, (0, 0, .45), c, e) for e, (_, c, _) in zip(P, JOBS)]; [text(n, (0, -1.5, .45), .5, WHITE, par=e, w="b") for e, (n, _, _) in zip(P, JOBS)]; y = -.1
    a = [box((1.5, .12, .3), (0, y, 1.3 + i * .36 + (.35 if i > 1 else 0)), WHITE if i != 4 else BLUE, P[0], .04) for i in range(5)]; rr = random.Random(4); [ball(.13, (rr.uniform(-.8, .8), rr.uniform(-.5, .5), 1.3 + rr.uniform(0, 1.7)), AQUA if i < 3 else GREY, P[1]) for i in range(16)]; box((1.2, .16, 1.9), (0, y, 1.9), WHITE, P[2], .05); ball(.11, (.4, y - .12, 1.9), VIOLET, P[2]); [box((1.5 - i * .34, .3, .36), (0, y, 2.45 - i * .48), ORANGE if i == 0 else PALE, P[3], .06) for i in range(3)]; [box((.16, .3, 1.8), (x, y, 1.8), INK, P[4], .03) for x in (-.75, .75)]; box((1.66, .34, .2), (0, y, 2.7), MAGENTA, P[4], .05); box((1.3, .12, .14), (0, y, 1.6), RED, P[4], .04)
    def draw(T, t, p):
        for e, (n, c, w) in zip(P, JOBS): put(e, s=pop(t, at(p, 0, w, -.1), .6))
        return blendshot(shot("five", (0, -20, 5.6), (0, 0, 1.6)), shot("five", (-7.2, -8, 2.8), (-7.2, 0, 1.6)), ramp(t, p["beats"][1] + 1.2, 2.4))
    return draw
TB = [("Net sales", "", "", ""), ("(dollars in millions)", "", "", ""), ("", "2025", "2024", "2023"), ("iPhone", "209,586", "201,183", "200,583"), ("Mac", "33,708", "29,984", "29,357"), ("iPad", "28,023", "26,694", "28,300"), ("Services", "109,158", "96,169", "85,200")]
def row(i, z, par, x=0):
    b = box((7.4, .22, .62), (x, 0, z), ("#ffffff" if i > 2 else "#f7d58a" if i else "#ffffff"), par, .05); cols = TB[i]; size = .34
    if cols[0]: text(cols[0], (-3.5, -.13, 0), size, INK if i != 1 else MUTED, "LEFT", "b" if i == 0 else "m", b)
    [text(c, (-.35 + j * 1.55, -.13, 0), size, INK, "CENTER", "b" if i == 2 else "m", b) for j, c in enumerate(cols[1:]) if c]; return b
@station("cut", 12.5)
def _(o):
    z = lambda i: 5.2 - i * .68; R = [row(i, z(i), o, -3.4) for i in range(7)]; blade = box((9.6, .9, .05), (-3.4, 0, 0), RED, o, 0); H = [row(i, 0, o, 5.4) for i in range(3)]; q = [text(s, (5.4, -.2, 1.0 - i * .0), .62, ORANGE, par=o, w="b") for i, s in enumerate(("$109 thousand?   $109 billion?",))]; qm = text("Is that enough?", (5.4, -.2, .75), .75, INK, par=o, w="b"); C2 = 22.; b = Bars(C2 - 2.9, [("Popular\ncutter", N["cut"][0], GREY), ("Heading on\nevery piece", N["cut"][1], BLUE), ("Unit on\nevery row", N["cut"][2], BLUE)], 34, 3.0, 1.5, 2.9, 0, par=o); s1 = empty((C2, 0, 6.0), o); sr = row(6, 0, s1); tag = box((2.0, .24, .62), (4.8, 0, 0), BLUE, s1, .06); text("in millions", (0, -.14, 0), .34, WHITE, par=tag, w="b"); disc(8.6, .4, (C2, 0, -.2), TINT["cut"], o); cap = text("Fully right answers", (C2, -.2, 5.15), .4, MUTED, par=o)
    def draw(T, t, p):
        c = at(p, 0, "lands in", .1); k = ramp(t, c, .55); put(blade, (-3.4, -3 + 3 * k, z(4) - .34), (0, 0, .12 * (1 - k)), (1 if t > c - .3 else 0) * (1 - ramp(t, c + 1.2, .3))); m = ramp(t, c + .9, 1.3); lift = ramp(t, at(p, 2, "copies"), 1.0); g = 1 - ramp(t, p["beats"][3] - .2, .5)
        for i, r in enumerate(R):
            if i < 5: put(r, off(r, 0, 0, -.2 * m), s=1)
            else: h = home(r); put(r, (h[0] + 8.8 * m, h[1], h[2] + (1.15 + .0 * lift) * m), s=1, color=("#fbd3bd" if i == 6 and t > p["beats"][1] and lift < .5 else "#ffffff"))
        for i, r in enumerate(H): kk = ramp(t, at(p, 2, "copies") + .12 * i, 1.0); e = (5.4, 0, 5.05 - i * .68); put(r, mix((-3.4, -.4, z(i) - .2), e, kk) if kk else (-3.4, .6, z(i)), s=1 if kk > 0 else 0, color="#bcd6f7")
        put(q[0], s=pop(t, at(p, 1, "so is this")) * (1 - ramp(t, p["beats"][2], .3))); put(qm, s=pop(t, at(p, 2, "is that enough")) * g); u = p["beats"][4]; b.show(t, (at(p, 3, "went from") - .6, at(p, 3, "percent to") - .2, at(p, 4, "now it was") + .2)); put(cap, s=ramp(t, p["beats"][3] + .6)); put(s1, s=pop(t, u + .1)); put(tag, (4.8, 0, 0), s=pop(t, at(p, 4, "in millions") + .1))
        A = shot("cut", (-3.4, -13.5, 4.2), (-3.4, 0, 2.9)); Z = shot("cut", (1, -20, 4.4), (1, 0, 2.7)); Y = shot("cut", (C2, -20.5, 4.6), (C2 + .4, 0, 2.7)); return blendshot(blendshot(A, Z, ramp(t, c + .7, 1.6)), Y, ramp(t, p["beats"][3] - .1, 2.0))
    return draw
@station("map", 11.5)
def _(o):
    piv = empty((-3.4, 0, 3.3), o); r = random.Random(8); V = []
    while len(V) < 170:
        v = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
        if v.length < 1: V.append(Vector((v.x * 4.6, v.y * 3.2, v.z * 2.7)))
    tg = Vector((1.5, -1.9, .95)); st = Vector((-1.3, -2.4, -.8)); V = [v for v in V if (v - tg).length > 1.0 and (v - st).length > .8 and not (v.y < -1.2 and abs(v.x) < 2.6)]; [ball(.13, tuple(v), "#b9c2cd", piv, seg=16) for v in V]; tb = ball(.3, tuple(tg), AQUA, piv); mb = ball(.3, tuple(st), ORANGE, piv); gh = ball(.2, tuple(st), "#f8c3a4", piv); steps = [ball(.07, tuple(st.lerp(tg, i / 9)), ORANGE, piv) for i in range(1, 9)]
    l1 = text("direct physical loss by flood", (-1.9, -2.6, 5.15), .42, "#007a62", par=o); l2 = text("my basement filled with water", (-5.0, -2.6, 1.75), .42, "#c9500f", par=o); b = Bars(5.4, [("Before", N["emb"][0], GREY), ("With the\nnudge", N["emb"][1], AQUA)], 100, 4.2, 1.5, 2.8, 0, par=o); cap = text("Right paragraph in top five", (6.8, -.2, 5.9), .42, MUTED, par=o)
    def draw(T, t, p):
        q = math.floor(T * 12) / 12; put(piv, rot=(0, 0, .07 * math.sin(q * .35)), s=ramp(t, .4, 1.0)); w = p["beats"][1]; put(mb, tuple(st.lerp(tg - Vector((.5, 0, .25)), ramp(t, at(p, 2, "nudges"), 1.4))), s=pop(t, w + .5)); put(tb, s=pop(t, at(p, 1, "the policy says"))); put(l2, s=pop(t, w + .8) * (1 - ramp(t, at(p, 2, "nudges"), .4))); put(l1, s=pop(t, at(p, 1, "the policy says") + .2)); put(gh, s=1 if t > at(p, 2, "nudges") else 0)
        for i, s in enumerate(steps): put(s, s=pop(t, at(p, 2, "learned one") + i * .1, .3) if i < 7 else 0)
        put(cap, s=ramp(t, p["beats"][3])); b.show(t, (at(p, 3, "percent of", .9), at(p, 3, "with the nudge") + .3)); return blendshot(shot("map", (-3.4, -14.5, 4.2), (-3.4, 0, 3.2)), shot("map", (2.1, -21, 4.6), (2.1, 0, 3.1)), ramp(t, p["beats"][3] - .5, 1.8))
    return draw
@station("door", 12)
def _(o):
    n, m = 25, 14; r = random.Random(5); my = {(3, 11), (20, 10), (6, 2)}; qx, qz = 12, 6; G = {}
    for i in range(n):
        for j in range(m): G[i, j] = box((.36, .5, .36), (-9.2 + i * .43, 0, .5 + j * .43), VIOLET if (i, j) in my else "#c6cdd7", o, .05)
    near = sorted((k for k in G if k not in my), key=lambda k: (k[0] - qx) ** 2 + (k[1] - qz) ** 2)[:10]; Q = ball(.3, (-9.2 + qx * .43, -1.0, .5 + qz * .43), ORANGE, o); ql = text("your question", (-9.2 + qx * .43, -1.3, .5 + qz * .43 + 1.35), .4, "#b5440b", par=o); b = Bars(4.6, [("Throw away\nafterwards", N["door"][0], GREY), ("Check during\nthe search", N["door"][1], VIOLET)], 100, 4.2, 1.5, 3.3, 0, par=o); cap = text("Your right answers, found", (6.25, -.2, 6.1), .42, MUTED, par=o); lk = text("0 leaks", (6.25, -.4, 7.0), .8, GREEN, par=o, w="b")
    def draw(T, t, p):
        put(Q, s=pop(t, p["beats"][1] + .2)); put(ql, s=pop(t, p["beats"][1] + .4) * (1 - ramp(t, p["beats"][2], .4))); a = at(p, 1, "ten nearest"); f = at(p, 1, "throw away"); v = at(p, 3, "walk the map") + .3
        for i, k in enumerate(near): z = ramp(t, a + i * .05, .3); d = max(0, t - f - i * .07); h = home(G[k]); back = ramp(t, p["beats"][3] + .2, .6); gone = d > 1.0 and back == 0; y = -.9 * z * (1 - back); put(G[k], (h[0], y, h[2] - 5 * min(d, 1.0) ** 2 * (1 - back)), s=0 if gone else 1, color=ORANGE if z > .5 and back < .5 else "#c6cdd7")
        for i, k in enumerate(sorted(my)): z = ramp(t, v + i * .3, 1.0); g = 1 + .35 * ramp(t, at(p, 0, "purple"), .4) * (1 - ramp(t, at(p, 0, "purple") + .7, .5)); h = home(G[k]); e = (-5.5 + i * 1.3, -2.2, 1.2); put(G[k], mix((h[0], -.25, h[2]), e, z), s=g + 1.2 * z)
        b.show(t, (p["beats"][2] + .3, at(p, 3, "now it finds") + .4)); put(cap, s=ramp(t, p["beats"][2])); put(lk, s=pop(t, at(p, 4, "not one leak"))); return blendshot(shot("door", (-4, -19, 4.8), (-4, 0, 3.1)), shot("door", (-.2, -23.5, 5), (-.2, 0, 3.4)), ramp(t, p["beats"][2] - .6, 1.6))
    return draw
@station("rank", 12)
def _(o):
    r1 = Robot((X["rank"] - 8.2, 0, 0), ORANGE); r2 = Robot((X["rank"] - 8.2, 0, 0), GREY, True); g = [2, 0, 1, 2, 0, 1, 0]; col = [GREY, YELLOW, GREEN]; pg = [page((-5.2 + i * 1.3, 0, 1.9), o, 1.05, 1.5, col[v]) for i, v in enumerate(g)]; od = sorted(range(7), key=lambda i: (-g[i], i)); best = text("best first", (-5.2, -.2, .35), .4, MUTED, par=o); job = box((2.6, .12, 1.0), (-5.0, 0, 4.9), ORANGE, o, .08); text("Job ad", (0, -.08, 0), .46, WHITE, par=job, w="b"); no = text("never reads it", (-1.9, -.2, 4.9), .46, RED, par=o)
    b = Bars(5.4, [("Random\norder", N["rank"][0], GREY), ("Best AI", N["rank"][1], ORANGE), ("Blindfolded\ncheater", N["rank"][2], RED)], 100, 4.4, 1.2, 2.2, 0, "{:.0f}", par=o); cap = text("Score out of 100", (7.6, -.2, 5.75), .42, MUTED, par=o); f = [text("A fairer test", (7.6, -.2, 5.2), .56, INK, par=o, w="b"), text("AI: a weak signal", (7.6, -.2, 3.9), .56, "#c9500f", par=o, w="b"), text("Cheater: nothing", (7.6, -.2, 2.8), .56, RED, par=o, w="b")]
    def draw(T, t, p):
        c = p["beats"][1]; s = ramp(t, c, .7); x0 = X["rank"] - 8.2; fair = ramp(t, at(p, 3, "with a fairer") - .3, .5); r1.pose(T, t, loc=(x0, 3.2 * s * 0, 0), k=1 - ramp(t, c - .1, .4), talk=True, look=.45, point=.5); r2.pose(T, t, k=ramp(t, c + .2, .5), talk=False, look=.2)
        so = at(p, 0, "puts the best"); m = ramp(t, so, 1.2); un = ramp(t, c + .6, .8); m2 = ramp(t, at(p, 1, "only remembers"), 1.4)
        for i, z in enumerate(pg): h = home(z); tx = -5.2 + od.index(i) * 1.3; k = max(m * (1 - un), m2); put(z, (h[0] + (tx - h[0]) * k, -.5 * math.sin(math.pi * k) * (1 if od.index(i) < i else -1), h[2]), s=1)
        put(best, s=ramp(t, so + 1, .4)); put(job, s=pop(t, at(p, 0, "a job ad"))); put(no, s=pop(t, at(p, 1, "never reads"))); b.show(t, (at(p, 0, "our best") - .4, at(p, 0, "our best") + .2, p["beats"][2] + .3), hide=fair); put(cap, s=ramp(t, at(p, 0, "our best") - .4) * (1 - fair)); put(f[0], s=pop(t, at(p, 3, "with a fairer") + .2)); put(f[2], s=pop(t, at(p, 3, "the cheater drops") + .3)); put(f[1], s=pop(t, at(p, 3, "the ai does")))
        return blendshot(shot("rank", (-3.4, -17, 4.4), (-3.4, 0, 2.9)), shot("rank", (.8, -24.5, 5), (.8, 0, 3.1)), ramp(t, at(p, 0, "our best") - .8, 1.8))
    return draw
@station("gate", 12)
def _(o):
    gx = -.4; go = empty((0, 1.2, 0), o); box((9.5, 2.2, .3), (-4.6, 0, .5), "#8d96a3", go, .08); box((6, 2.2, .3), (4.0, 0, .5), "#8d96a3", go, .08); [box((.35, .5, 3.6), (gx, y, 2.3), INK, go, .06) for y in (-1.3, 1.3)]; box((.5, 3.2, .45), (gx, 0, 4.2), VIOLET, go, .1); arm = box((.16, 2.2, .2), (gx, 0, 1.7), RED, go, .05); lamp = ball(.3, (gx - .02, -1.35, 4.95), GREEN, go, GLOW); bots = [empty((-7 - i * 2, 0, .65), go) for i in range(3)]
    for e in bots: box((1.1, 1.1, 1.0), (0, 0, .5), WHITE, e, .25); box((.8, .1, .5), (0, -.54, .55), INK, e, .1); [ball(.09, (x, -.6, .58), "#8fe3ff", e, GLOW) for x in (-.18, .18)]
    same = text("identical versions", (-4.4, -4.5, 3.7), .44, MUTED, par=o); pc = text(f"{N['gate'][0]}% stopped for nothing", (3.6, -3.2, 1.0), .58, RED, par=o, w="b"); tb = empty((0, -3.2, 0), o); box((9.4, .12, 3.3), (0, 0, 3.6), WHITE, tb, .12); text("Before", (-4.3, -.1, 4.35), .48, INK, "LEFT", par=tb); text("Now", (-4.3, -.1, 2.95), .48, INK, "LEFT", par=tb); d1 = [ball(.42, (-1.4 + i * 1.2, -.1, 4.35), GREEN, tb) for i in range(5)]; d2 = [ball(.42, (-1.4 + i * 1.2, -.1, 2.95), RED, tb) for i in range(5)]; C2 = 24.; disc(8, .4, (C2, 0, -.2), TINT["gate"], o); b = Bars(C2 - 1.9, [("One careful\nround", N["gate"][1], GREY), ("Up to five\nrounds", N["gate"][2], MAGENTA)], 100, 4.4, 1.7, 3.8, 0, par=o); cap = text("Small drop caught", (C2, -.2, 6.2), .46, MUTED, par=o)
    def draw(T, t, p):
        put(go, rot=(0, 0, .55)); t0 = .6; shut = at(p, 0, "the gate stays", .2); d = p["beats"][1] + .8; G1 = ramp(t, shut, .4); k1 = ramp(t, t0, 2.2); re = t >= d - .4; pos = []
        if not re: pos = [(-7 + 4.1 * k1, 1), (-9 + 4.1 * k1, 1), (-11 + 4.1 * k1, 0)]; red = G1 > .5; gate = G1
        else:
            u = t - d; pas = [ramp(u, .3 + i * 1.1, 1.6) for i in range(2)]; w = ramp(u, 2.6, 1.0); pos = [(-4.6 + 7.2 * pas[0] + 2.0 * pas[0], 1), (-6.6 + 7.0 * pas[1] + 2.0 * pas[1], 1), (-8.6 + 5.6 * w, 1)]; red = u > 3.3; gate = ramp(u, 3.0, .35)
        for e, (x, s) in zip(bots, pos): put(e, (x, 0, .65), s=max(s, 0))
        put(arm, (gx, 0, 1.7 + 2.0 * (1 - gate))); put(lamp, color=RED if red else GREEN); put(same, s=pop(t, p["beats"][1]) * (1 - ramp(t, p["beats"][2] - .2, .3))); put(pc, s=pop(t, at(p, 1, f"{N['gate'][0]}")) * (1 - ramp(t, p["beats"][2] - .2, .3))); z = ramp(t, at(p, 2, "you ask again", .2), .6); put(tb, (0, -3.2, 0), s=z)
        a, c = at(p, 2, "right five"), at(p, 2, "wrong five"); [put(q, s=pop(t, a + i * .16, .3)) for i, q in enumerate(d1)]; [put(q, s=pop(t, (at(p, 2, "one wrong") + .2) if i == 0 else c + i * .16, .3)) for i, q in enumerate(d2)]; put(cap, s=ramp(t, p["beats"][3])); b.show(t, (at(p, 3, "one careful") + .6, at(p, 3, "up to five") + .6))
        return blendshot(blendshot(shot("gate", (-.8, -18.5, 6.0), (-.6, 0, 2.5)), shot("gate", (0, -15.5, 4.2), (0, 0, 3.2)), z), shot("gate", (C2, -21.5, 4.8), (C2, 0, 2.95)), ramp(t, p["beats"][3] - .4, 2.0))
    return draw
@station("rust", 12.5)
def _(o):
    sp = N["speed"]; L = 13.; x0 = -5.2; tr = [box((L, 1.0, .16), (x0 + L / 2, 0, z), "#c9d0d9", o, .04) for z in (5.0, 3.6)]; run = [box((.8, .8, .8), (x0, 0, z), c, o, .14) for z, c in ((5.5, GREY), (4.1, ORANGE))]; fill = [box((1, 1.06, .18), (x0, 0, z), c, o, .04) for z, c in ((5.0, GREY), (3.6, ORANGE))]; nm = [text(s, (x0 - .7, -.3, z), .56, INK, "RIGHT", "b", o) for s, z in (("Python", 5.4), ("Rust", 4.0))]; val = [text("", (x0, -.5, z), .5, INK, "LEFT", "b", o) for z in (5.75, 4.35)]
    mb = [[box((.44, .44, .44), (x0 + .2 + i % 22 * .5, 0, z - i // 22 * .5), c, o, .06) for i in range(n)] for n, z, c in ((round(sp["pym"] / 10), 2.35, GREY), (round(sp["rsm"] / 10), 1.0, ORANGE))]; ml = [text(s, (x0 - .7, -.3, z), .44, MUTED, "RIGHT", "d", o) for s, z in (("memory", 2.1), ("memory", 1.0))]; mv = [text(f"{v:.0f} MB", (x0 + x, -.3, z), .5, INK, "LEFT", "b", o) for v, x, z in ((sp["pym"], 11.6, 2.1), (sp["rsm"], 5.2, 1.0))]
    def draw(T, t, p):
        s = at(p, 0, "python takes") - .4; dur = 4.2; rate = sp["py"] / dur
        for i, v in enumerate((sp["py"], sp["rs"])):
            e = min(max(0, (t - s) * rate), v); x = e / sp["py"] * (L - .8); z = (5.5, 4.1)[i]; put(run[i], (x0 + .4 + x, 0, z), s=1); put(fill[i], (x0 + x / 2, 0, (5.0, 3.6)[i]), s=(max(x, .01), 1, 1)); put(val[i], (x0 + x + 1.0, -.5, z), s=1 if t > s else 0, body=f"{e:.1f} s")
        for j, (bl, w) in enumerate(zip(mb, ("python needed", "rust needed"))): a = at(p, 1, w); [put(q, s=pop(t, a + i * .03, .25)) for i, q in enumerate(bl)]; put(ml[j], s=ramp(t, p["beats"][1], .4)); put(mv[j], s=pop(t, a + .9))
        return shot("rust", (1.2, -20.5, 4.8), (1.2, 0, 3.2))
    return draw
@station("quiz", 11)
def _(o):
    r = Robot((X["quiz"] - 5.2, 0, 0), YELLOW); Q = [("Where should", "the unit go?"), ("Searches almost empty?", "What do you check?"), ("A great score.", "What do you try first?")]; A = [("On every row",), ("Is permission", "checked too late?"), ("A cheater",)]; bd = box((9.6, .25, 5.0), (3.2, .3, 3.4), WHITE, o, .2); q = [[text(l, (3.2, .16, 4.9 - i * .8), .62, INK, par=o, w="b") for i, l in enumerate(x)] for x in Q]; a = [[text(l, (3.2, .16, 2.5 - i * .75), .66, GREEN, par=o, w="b") for i, l in enumerate(x)] for x in A]; cnt = [ball(.24, (2.0 + i * .8, 0, 2.5), YELLOW, o) for i in range(4)]; nb = text("1", (-.9, .16, 5.35), .7, YELLOW, par=o, w="b")
    def draw(T, t, p):
        b, e = p["beats"], p["ends"]; s = [at(p, 0, "one."), b[2], b[4], p["dur"]]; i = max(0, sum(t >= x for x in s[:3]) - 1); r.pose(T, t, look=.35, point=.7 * ramp(t, s[0]))
        for j in range(3): on = s[j] <= t < s[j + 1]; [put(l, s=pop(t, s[j] + .3) if on else 0) for l in q[j]]; [put(l, s=pop(t, b[2 * j + 1]) if on else 0) for l in a[j]]
        w0, w1 = e[2 * i], b[2 * i + 1]; [put(c, s=pop(t, w0 + .1, .3) if w0 < t < w1 - (k + 1) * (w1 - w0 - .3) / 4 + .1 else 0) for k, c in enumerate(reversed(cnt))]; put(nb, s=1 if t > s[0] else 0, body=str(i + 1)); return shot("quiz", (.9, -19.5, 4.4), (.9, 0, 3.0))
    return draw
@station("bye")
def _(o):
    r = Robot((X["bye"], -1.4, 0)); P = [(-7, BLUE, "Cut"), (-4.2, AQUA, "Map"), (4.2, VIOLET, "Doors"), (7, ORANGE, "Rank"), (0, MAGENTA, "Test")]; e = [empty((x, 1.6 if x else 3.6, 0 if x else 4.4), o) for x, *_ in P]; [(box((2.2, 1.2, 2.2), (0, 0, 1.2), c, z, .22), text(n, (0, -.63, 1.2), .6, WHITE, par=z, w="b")) for z, (_, c, n) in zip(e, P)]; put(e[4], s=0)
    put(e[4], (0, 3.6, 4.4), s=0)
    def draw(T, t, p):
        for i, z in enumerate(e): put(z, s=pop(t, .5 + i * .25))
        r.pose(T, t, wave=ramp(t, p["beats"][1] - .2, .5)); return blendshot(shot("bye", (0, -24, 5), (0, 0, 3.3)), shot("bye", (0, -21.5, 4.8), (0, 0, 3.3)), ease(t / p["dur"]))
    return draw
# ---------------------------------------------------------------- frames
by = {}; [by.setdefault(o["st"], []).append(o) for o in OBJ]; active = [None]
def frame(f):
    T = f / FPS; i = max(k for k, p in enumerate(PLAN["scenes"]) if p["start"] <= T + 1e-6); p = PLAN["scenes"][i]; n = p["name"]
    if active[0] != n:
        for k, L in by.items():
            for o in L: o.hide_render = bool(k) and k != n
        active[0] = n
    loc, look, lens = DRAW[n](T, T - p["start"], p); d = Vector(look) - Vector(loc); q = d.to_track_quat("-Z", "Y"); cam.location, cam.rotation_mode, cam.rotation_quaternion, cam.data.lens = loc, "QUATERNION", q, lens; names = {o.name for o in by[n]}
    return (n, tuple(round(v, 3) for v in (*loc, *look)), hash(tuple(sorted((k, str(v)) for k, v in ST.items() if k in names))))
a = sys.argv[sys.argv.index("--") + 1:]; I = S.render.image_settings
if a[0] == "still": p = SC[a[1]]; frame(round((p["start"] + float(a[2])) * FPS)); S.render.filepath = a[3]; I.file_format = "PNG"; bpy.ops.render.render(write_still=True)
elif a[0] == "stills":  # "scene:seconds" ... with one file per request, to check layouts in one go
    for k, z in enumerate(a[2:]): n, s = z.split(":"); p = SC[n]; frame(round((p["start"] + (float(s) if float(s) >= 0 else p["dur"] + float(s))) * FPS)); S.render.resolution_percentage = 50; S.render.filepath = f"{a[1]}/{k:03d}.png"; bpy.ops.render.render(write_still=True)
else:
    out = B / "frames"; out.mkdir(exist_ok=True); I.file_format = "JPEG"; I.quality = 95; last = None; drawn = 0
    for f in range(int(a[1]), int(a[2])):
        fn = out / f"{f:05d}.jpg"; sig = frame(f)
        if last and last[0] == sig and last[1].exists(): fn.unlink(missing_ok=True); os.link(last[1], fn)
        elif not fn.exists(): S.render.filepath = str(out / f"tmp_{f:05d}.jpg"); bpy.ops.render.render(write_still=True); os.replace(S.render.filepath, fn); drawn += 1
        last = (sig, fn)
        if f % 240 == 0: print("AT", f, "drawn", drawn, flush=True)
    print("DONE", drawn)
