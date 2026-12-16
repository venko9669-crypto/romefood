"""Write icon-180/192/512.png (white map pin on the theme colour) into the current folder."""
import sys
from PIL import Image, ImageDraw
bg = sys.argv[1] if len(sys.argv) > 1 else "#a8322a"
for s in (180, 192, 512):
    im = Image.new("RGB", (s, s), bg); d = ImageDraw.Draw(im)
    r = s * 0.30; cx, cy = s / 2, s * 0.44
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#ffffff")
    d.polygon([(cx - r * .75, cy + r * .6), (cx + r * .75, cy + r * .6), (cx, cy + r * 1.75)], fill="#ffffff")
    d.ellipse([cx - r * .42, cy - r * .42, cx + r * .42, cy + r * .42], fill="#e3a72f")
    im.save(f"icon-{s}.png")
