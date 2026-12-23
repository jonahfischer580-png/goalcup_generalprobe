"""Contact sheet: sheet.py out.png cols width files..."""
import sys
from PIL import Image
out, cols, w, files = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
im = [Image.open(f).convert("RGB") for f in files]
im = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in im]
h = max(i.height for i in im); rows = -(-len(im) // cols)
s = Image.new("RGB", (cols * w + (cols - 1) * 8, rows * h + (rows - 1) * 8), "black")
for k, i in enumerate(im):
    s.paste(i, ((k % cols) * (w + 8), (k // cols) * (h + 8)))
s.save(out)
