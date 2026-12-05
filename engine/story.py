"""Story helpers. story.py frame IN.jpg OUT.jpg  -> 1080x1920 story with the 4:5 post centred on red, logo above, phone below.
story.py covers OUTDIR -> Instagram highlight covers (1080x1920, content inside the centre circle)."""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel
W, H = 1080, 1920
def frame(src, out):
    bg = reel.bg('red').convert('RGBA')
    im = Image.open(src).convert('RGB'); im = im.resize((960, int(im.height * 960 / im.width)), Image.LANCZOS)
    y = (H - im.height) // 2 + 20
    d = ImageDraw.Draw(bg); d.rounded_rectangle([54, y - 6, 54 + 972, y + im.height + 6], radius=34, fill=reel.GOLD)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=30, fill=255)
    bg.paste(im, (60, y), m)
    lg = reel.element({'type': 'logo', 'w': 420}); bg.alpha_composite(lg, ((W - lg.width) // 2, max(10, (y - lg.height) // 2)))
    t = reel.element({'text': 'WhatsApp 94464 45151', 'size': 64, 'pill': 'gold', 'shadow': False, 'color': 'dark'})
    yb = y + im.height + 6; bg.alpha_composite(t, ((W - t.width) // 2, yb + (H - yb - t.height) // 2))
    bg.convert('RGB').save(out, quality=92)
COVERS = [('offer', '5%', 'OFF'), ('services', 'സേവനങ്ങൾ', None), ('calendar', 'കലണ്ടർ', '2027'), ('seal', 'സീൽ', None),
          ('flex', 'ഫ്ലെക്സ്', None), ('gifts', 'ഗിഫ്റ്റ്', None), ('tshirt', 'ടി-ഷർട്ട്', None), ('contact', 'വിളിക്കൂ', None)]
def covers(outdir):
    os.makedirs(outdir, exist_ok=True)
    for name, a, b in COVERS:
        bg = Image.new('RGBA', (W, H), reel.RED + (255,)); d = ImageDraw.Draw(bg)
        cx, cy, r = W // 2, H // 2, 400
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=reel.CREAM, outline=reel.GOLD, width=26)
        if name == 'services':
            lg = reel.element({'type': 'logo', 'w': 600}); bg.alpha_composite(lg, (cx - lg.width // 2, cy - lg.height // 2 - 70))
            t = reel.element({'text': a, 'size': 96, 'color': 'red', 'shadow': False}); bg.alpha_composite(t, (cx - t.width // 2, cy + 110))
        else:
            t = reel.element({'text': a, 'size': 220 if len(a) <= 3 else 150, 'color': 'red', 'shadow': False})
            if b:
                t2 = reel.element({'text': b, 'size': 120, 'color': 'dark', 'shadow': False})
                bg.alpha_composite(t, (cx - t.width // 2, cy - t.height + 30)); bg.alpha_composite(t2, (cx - t2.width // 2, cy + 10))
            else: bg.alpha_composite(t, (cx - t.width // 2, cy - t.height // 2))
        bg.convert('RGB').save(os.path.join(outdir, f'highlight_{name}.jpg'), quality=95)
if __name__ == '__main__':
    frame(sys.argv[2], sys.argv[3]) if sys.argv[1] == 'frame' else covers(sys.argv[2])
