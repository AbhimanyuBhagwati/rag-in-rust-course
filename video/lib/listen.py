"""Transcribe the narration and list lines whose transcript differs from the script, to catch mispronounced words.
Ends with a count of all mismatched words: a wrong pronunciation rule shows up there as a repeated pair."""
import sys, re, difflib, collections; from film import *; from faster_whisper import WhisperModel; import soundfile as sf, scipy.signal as sg
W = WhisperModel("base.en", device="cpu", compute_type="int8")
C = collections.Counter()
n = lambda s: re.findall(r"[a-z]+", s.lower())
for f in load(sys.argv[1]):
    for s in f.scenes:
        for l in s["lines"]:
            if not isinstance(l, str): continue
            p, _ = speak(l, f.voice, f.speed); t = " ".join(x.text for x in W.transcribe(sg.resample_poly(sf.read(p, dtype='float32')[0], 2, 3).astype('float32'), beam_size=3)[0]); a, b = n(spoken(l)), n(t); m = difflib.SequenceMatcher(None, a, b, autojunk=False)
            d = [(" ".join(a[i:j]), " ".join(b[k:q])) for o, i, j, k, q in m.get_opcodes() if o != "equal"]
            C.update(x for x in d if x[0] and x[1])
            if m.ratio() < .9: print(f"{m.ratio():.2f} {d}\n     {l[:110]}")
print("WORDS", C.most_common())
