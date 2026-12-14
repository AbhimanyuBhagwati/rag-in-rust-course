import sys; from PIL import Image
o, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [Image.open(f).convert("RGBA") for f in sys.argv[4:]]; h = max(round(w * i.height / i.width) for i in I); S = Image.new("RGB", (cols * w, -(-len(I) // cols) * h), "white")
for n, i in enumerate(I): i = i.resize((w, round(w * i.height / i.width))); S.paste(i, (n % cols * w, n // cols * h), i)
S.save(o)
