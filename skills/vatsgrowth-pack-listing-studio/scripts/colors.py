"""Vatsgrowth Pack & Listing Studio — sample real colours from an image.
Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

python colors.py image.png                 -> 6 main colours (hex, share)
python colors.py image.png 120,340 900,60  -> hex at those x,y points
"""
import sys
from PIL import Image

def palette(path, n=6):
    im = Image.open(path).convert("RGB")
    im.thumbnail((300, 300))
    q = im.quantize(colors=n, method=Image.MEDIANCUT)
    pal = q.getpalette()
    counts = sorted(q.getcolors(), reverse=True)
    total = sum(c for c, _ in counts)
    out = []
    for c, idx in counts:
        r, g, b = pal[idx*3:idx*3+3]
        out.append(("#%02X%02X%02X" % (r, g, b), round(100*c/total)))
    return out

if __name__ == "__main__":
    path = sys.argv[1]
    if len(sys.argv) > 2:
        im = Image.open(path).convert("RGB")
        for pt in sys.argv[2:]:
            x, y = map(int, pt.split(","))
            print(pt, "#%02X%02X%02X" % im.getpixel((x, y)))
    else:
        for hexc, share in palette(path):
            print(hexc, f"{share}%")
