"""Adds captions, station titles and voice to the rendered frames. Run with the tts environment: finish.py [preview FRAME out.png]"""
import sys, json, pathlib, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
from film import G, W, H, WHITE, INK, MUTED, ROOT, ramp, ts
import skia
from concurrent.futures import ProcessPoolExecutor
B = ROOT / "video/build/lesson"; P = json.loads((B / "plan.json").read_text()); FPS, SC = P["fps"], P["scenes"]; NAMES = ["cut", "map", "door", "rank", "gate"]; COL = dict(cut="#257de0", map="#00876d", door="#6a4ce2", rank="#c9500f", gate="#c73d72", why="#257de0", five="#16181d", rust="#c9500f", quiz="#9a6700")
def draw(f, sf):
    t = f / FPS; i = max(k for k, p in enumerate(SC) if p["start"] <= t + 1e-6); p = SC[i]; u = t - p["start"]; im = skia.Image.open(str(B / f"frames/{f:05d}.jpg"))
    with sf as c:
        c.drawImageRect(im, skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear)); g = G(c); a = ramp(u, .25, .5)
        if p["title"]: g.chip(70, 58, p["title"], COL[p["name"]], a, 40)
        if p["name"] in NAMES:
            for k, n in enumerate(NAMES): on = k <= NAMES.index(p["name"]); g.box(W - 70 - (5 - k) * 62, 82, 50, 12, COL[n] if on else "#c9ced6", a, 6)
        for s, e, l in p["caps"]:
            if s - .05 <= u < e + (.3 if e == p["caps"][-1][1] else 0): w = g.width(l, 35, "medium"); g.box(W / 2 - w / 2 - 28, 964, w + 56, 66, "#16181d", .88, 13); g.text(W / 2, 1009, l, 35, "medium", WHITE, 1, "c"); break
        q = min(ramp(u, 0, .3), ramp(p["dur"] - u, 0, .3))
        if q < 1: c.drawRect(skia.Rect.MakeWH(W, H), g.paint("#f7f9fc", 1 - q))
    return sf
def part(a):
    lo, hi, out = a; sf = skia.Surface(W, H); pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "1", out], stdin=subprocess.PIPE)
    for f in range(lo, hi): pr.stdin.write(draw(f, sf).makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    pr.stdin.close(); assert pr.wait() == 0; return out
def main():
    n = round(P["total"] * FPS); miss = [f for f in range(n) if not (B / f"frames/{f:05d}.jpg").exists()]; assert not miss, f"{len(miss)} frames missing, first {miss[0]}"; d = B / "parts"; d.mkdir(exist_ok=True); out = ROOT / "video/out/0-lesson-five-ideas.mp4"
    with ProcessPoolExecutor(10) as e: segs = list(e.map(part, [(a, min(n, a + 240), str(d / f"{a:05d}.mp4")) for a in range(0, n, 240)]))
    (B / "list.txt").write_text("".join(f"file '{x}'\n" for x in segs)); L = [(p["start"] + a, p["start"] + e, c) for p in SC for a, e, c in p["caps"]]; out.with_suffix(".srt").write_text("".join(f"{i + 1}\n{ts(a)} --> {ts(e)}\n{c}\n\n" for i, (a, e, c) in enumerate(L)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(B / "list.txt"), "-i", str(B / "voice.wav"), "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", "-metadata", "title=Five ideas behind a good AI answer", "-movflags", "+faststart", "-shortest", str(out)], check=True); print(out, f"{P['total']:.0f}s")
if __name__ == "__main__":
    if len(sys.argv) > 2: draw(int(sys.argv[2]), skia.Surface(W, H)).makeImageSnapshot().save(sys.argv[3], skia.kPNG)
    else: main()
