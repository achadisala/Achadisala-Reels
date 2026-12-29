"""Unique Instagram/YouTube cover for one Reel (Deepu, 16 Dec 2026: every Reel needs its own preview).
Usage: cover.py video.mp4 topic.json out.jpg [seconds]
Takes the frame where the hook is fully on screen (default 2.6 s), then adds a big topic title band in a colour
picked from the topic, and the shop logo. Pass the JPEG's public URL as cover_url to create_video_post."""
import json, os, subprocess, sys, tempfile, zlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter
vid, tj, out = sys.argv[1:4]; sec = float(sys.argv[4]) if len(sys.argv) > 4 else 2.6
t = json.load(open(tj, encoding='utf-8'))
W, H = 1080, 1920
FONT = '/usr/share/fonts/opentype/malayalam/Manjari-Bold.otf'
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'logo.png')
tmp = tempfile.mktemp(suffix='.png')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(sec), '-i', vid, '-frames:v', '1', '-vf', f'scale={W}:{H}', tmp], check=True)
im = Image.open(tmp).convert('RGBA'); os.remove(tmp)
PAL = [((200, 30, 45), (255, 214, 70)), ((20, 90, 200), (255, 255, 255)), ((0, 140, 110), (255, 240, 120)),
       ((120, 40, 180), (255, 220, 90)), ((230, 110, 0), (255, 255, 255)), ((25, 25, 30), (255, 200, 50)),
       ((190, 20, 120), (255, 255, 255)), ((0, 120, 160), (255, 230, 90))]
bgc, fg = PAL[zlib.crc32(os.path.basename(tj).encode()) % len(PAL)]
def fnt(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def fit(text, maxw, start):
    s = start
    while s > 40:
        f = fnt(s); b = f.getbbox(text)
        if b[2] - b[0] <= maxw: return f, b
        s -= 4
    return fnt(40), fnt(40).getbbox(text)
title = t.get('cover') or t.get('title') or ' '.join(t['hook'])
sub = t.get('cover_sub') or ' '.join(t['hook'])
d = ImageDraw.Draw(im)
# band over the lower part of the frame (covers the 2D counter text; the hook bubble/face stay visible above)
by, bh = 1440, 400
band = Image.new('RGBA', (W, bh), bgc + (238,)); im.alpha_composite(band, (0, by))
f, b = fit(title, W - 100, 120)
d.text(((W - (b[2] - b[0])) // 2 - b[0], by + 40 - b[1]), title, font=f, fill=fg, stroke_width=3, stroke_fill=(0, 0, 0))
words = sub.split(); lines = [sub]
f2, b2 = fit(sub, W - 120, 72)
if f2.size < 56 and len(words) > 3:   # too long for one line: two lines
    k = len(words) // 2; lines = [' '.join(words[:k]), ' '.join(words[k:])]
    f2 = min((fit(l, W - 120, 66)[0] for l in lines), key=lambda f: f.size)
for j, l in enumerate(lines):
    b2 = f2.getbbox(l)
    d.text(((W - (b2[2] - b2[0])) // 2 - b2[0], by + 200 + j * (f2.size + 16) - b2[1]), l, font=f2, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
if os.path.exists(LOGO):
    lg = Image.open(LOGO).convert('RGBA'); lg.thumbnail((300, 160)); pad = Image.new('RGBA', (lg.width + 30, lg.height + 20), (255, 255, 255, 225))
    pad.alpha_composite(lg, (15, 10)); im.alpha_composite(pad, (W - pad.width - 30, by - pad.height - 20))
im.convert('RGB').save(out, quality=88)
print('COVER=' + out)
