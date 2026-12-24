"""Achadisala funny 3-dialect Reel (about 10-11 s, 9:16).

Usage: python3 funny_reel.py <workdir> <out.mp4>
<workdir> holds: a.png (problem still), b.png (solution still), c0.mp3 c1.mp3 c2.mp3 (voice lines) and spec.json:
{
  "scenes": [
    {"dialect": "തിരുവനന്തപുരം സ്റ്റൈൽ", "hook": ["line 1", "line 2"], "say": "spoken line 1"},
    {"dialect": "തൃശ്ശൂർ സ്റ്റൈൽ",       "hook": ["line 1", "line 2"], "say": "spoken line 2"},
    {"dialect": "കോഴിക്കോട് സ്റ്റൈൽ",     "hook": ["end-card headline"],  "say": "spoken line 3"}
  ],
  "service_line": "ഫ്ലെക്സ് ബോർഡ് • LED ബോർഡ് • ബാനർ"
}
No voice: leave out c0-c2.mp3; the lines then show as subtitles at reading speed, with music only.
2D cartoon (no a.png/b.png needed): add to spec.json "style": "2d", "a": SCENE, "b": SCENE, where SCENE =
  {"bg": <engine/reel.py bg() name>, "chars": [{"who": "man|woman", "expr": "happy|sad|worried|shock|angry|idea",
   "pose": "down|head|wave|up|point|idea|hips", "props": ["sweat"|"bulb"|"cloud"|"sparkle"], "talk": true}]}  (1 or 2 chars, left to right)
Background pairs problem -> solution: night_shop/glow_shop, street_dark/street_glow, inside_dim/inside_lit, studio_dull/studio_lit,
build_dull/build_done, play_dull/play_lit, room/home, campus/shop.
Scene 1 = problem (still A), scene 2 = twist/solution (still B), scene 3 = Achadisala end card (logo, service, place, WhatsApp, 5% offer).
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
D, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
FB = '/usr/share/fonts/opentype/malayalam/Manjari-Bold.otf'
if not os.path.exists(FB):
    FB = '/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf'
LOGO = '/mnt/project-files/Input/achadi logo.png'
RED = (178, 34, 34); GOLD = (255, 205, 60); WHITE = (255, 255, 255); DARK = (25, 20, 18)
spec = json.load(open(f'{D}/spec.json'))
SC = spec['scenes']
assert len(SC) == 3, 'need exactly 3 scenes'

def sh(*a):
    subprocess.run(a, check=True)

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).strip())

# ---- audio: trim leading/trailing silence, speed up so the whole thing lands near 10-11 s
VOICE = all(os.path.exists(f'{D}/c{i}.mp3') for i in range(3))
if not VOICE:                                                       # silent lines, long enough to read (16 letters a second)
    for i in range(3):
        n = max((3.2, 3.2, 3.9)[i], len(SC[i]['say']) / 16)
        sh('ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-t', f'{n:.2f}', f'{D}/t{i}.wav')
for i in range(3 if VOICE else 0):
    sh('ffmpeg', '-y', '-loglevel', 'error', '-i', f'{D}/c{i}.mp3', '-af',
       'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse',
       '-ar', '44100', '-ac', '2', f'{D}/t{i}.wav')
raw = [dur(f'{D}/t{i}.wav') for i in range(3)]
GAP = 0.1
tempo = max(1.0, min(1.3, sum(raw) / (10.3 - 0.15 - 2 * GAP))) if VOICE else 1.0
lens = []
for i in range(3):
    sh('ffmpeg', '-y', '-loglevel', 'error', '-i', f'{D}/t{i}.wav', '-af', f'atempo={tempo:.3f},afade=t=in:d=0.03',
       '-ar', '44100', '-ac', '2', f'{D}/l{i}.wav')
    lens.append(dur(f'{D}/l{i}.wav'))
starts = [0.15]
starts.append(starts[0] + lens[0] + GAP)
starts.append(starts[1] + lens[1] + GAP)
T1, T2 = starts[1] - 0.06, starts[2] - 0.05
END = round(starts[2] + lens[2] + 0.45, 2)
print(f'TEMPO={tempo:.2f} DURATION={END} VOICE={int(VOICE)}')

# ---- graphics helpers
_f = {}
def font(s):
    if s not in _f: _f[s] = ImageFont.truetype(FB, s, layout_engine=ImageFont.Layout.RAQM)
    return _f[s]

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3

def label(txt, size, fg, bg=None, outline=None, pad=(40, 22), stroke=0, maxw=1000):
    while font(size).getlength(txt) > maxw - 2 * pad[0] and size > 30: size -= 3
    f = font(size); bb = f.getbbox(txt); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = int(tw + 2 * pad[0]), int(th + 2 * pad[1] + 12)
    L = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if bg:
        shd = Image.new('RGBA', L.size, (0, 0, 0, 0))
        ImageDraw.Draw(shd).rounded_rectangle([14, 16, w + 6, h + 8], radius=min(h // 2, 40), fill=(0, 0, 0, 120))
        L = Image.alpha_composite(L, shd.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(L)
        d.rounded_rectangle([10, 10, w, h], radius=min(h // 2, 40), fill=bg, outline=outline, width=5 if outline else 0)
    d.text((10 + (w - 10 - tw) // 2 - bb[0] + 5, 10 + (h - th) // 2 - bb[1] - 4), txt, font=f, fill=fg,
           stroke_width=stroke, stroke_fill=(0, 0, 0))
    return L

def put(fr, im, cx, cy, p=1.0, anim='pop'):
    if p <= 0: return
    e = ease(p)
    if anim == 'pop':
        s = 0.5 + 0.5 * e + 0.12 * math.sin(e * math.pi)
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    elif anim == 'up':
        cy += int((1 - e) * 80)
    if e < 1:
        im = im.copy(); a = im.split()[3].point(lambda v: int(v * e)); im.putalpha(a)
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def fit(img):
    img = img.convert('RGBA'); r = max(W / img.width, H / img.height)
    img = img.resize((math.ceil(img.width * r), math.ceil(img.height * r)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))

def chunks(text, start, end, maxc=30):
    """Split a spoken line into subtitle chunks, timed by character share."""
    words = text.split(); parts = []; cur = ''
    for w in words:
        if cur and len(cur) + 1 + len(w) > maxc: parts.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    if cur: parts.append(cur)
    tot = sum(len(p) for p in parts); t = start; out = []
    for p in parts:
        d_ = (end - start) * len(p) / tot
        out.append((t, t + d_, label(p, 62, GOLD, (0, 0, 0, 175), pad=(34, 16), stroke=2))); t += d_
    return out

def stack(text, start, end):
    """No voice: the whole line stays on screen as 2-3 stacked rows, so it can be read."""
    rows = [im for _, _, im in chunks(text, 0, 1)]
    L = Image.new('RGBA', (W, 98 * (len(rows) - 1) + max(r_.height for r_ in rows)), (0, 0, 0, 0))
    for k, r_ in enumerate(rows): L.alpha_composite(r_, ((W - r_.width) // 2, 98 * k))
    return [(start, end, L)]

TWO_D = spec.get('style') == '2d'
if TWO_D:
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'engine'))
    import cartoon, reel
    cartoon.CW = 580                                                # room for a raised right hand (body stays centred on x=250)
    BG = {k: reel.bg(spec[k]['bg']).convert('RGBA').resize((W, H)) for k in 'ab'}
    COUNTER = cartoon.counter(W)
    def toon(k, lt):
        """2D scene k at lt seconds: background, the animated characters, shop counter in front."""
        im = BG[k].copy(); cs = spec[k]['chars']
        for j, c in enumerate(cs):
            ch = cartoon.draw(c['who'], c.get('expr', 'happy'), c.get('pose', 'down'), lt + j * 0.7, bool(c.get('talk')), tuple(c.get('props', ())))
            im.alpha_composite(ch, (int(W * (j + 1) / (len(cs) + 1) + (0 if len(cs) == 1 else (-70, 70)[j]) - 250), 1450 - ch.height))
        im.alpha_composite(COUNTER, (0, 1400)); return im
    A, B = toon('a', 0.5), toon('b', 0.5)
else:
    A, B = fit(Image.open(f'{D}/a.png')), fit(Image.open(f'{D}/b.png'))
logo = Image.open(LOGO).convert('RGBA')
def logo_plate(w, padx, pady, rad, alpha):
    lg = logo.resize((w, int(logo.height * w / logo.width)), Image.LANCZOS)
    pl = Image.new('RGBA', (lg.width + 2 * padx, lg.height + 2 * pady), (0, 0, 0, 0))
    ImageDraw.Draw(pl).rounded_rectangle([0, 0, pl.width - 1, pl.height - 1], radius=rad, fill=(255, 255, 255, alpha))
    pl.alpha_composite(lg, (padx, pady)); return pl
plate, bigplate = logo_plate(330, 20, 15, 22, 230), logo_plate(900, 40, 30, 36, 245)
endbg = ImageEnhance.Brightness(B.filter(ImageFilter.GaussianBlur(18))).enhance(0.42)

def scene_set(i, t0, t1):
    s = SC[i]; hk = s['hook'] + [''] * (2 - len(s['hook']))
    return dict(chip=label(s['dialect'], 44, DARK, GOLD, pad=(30, 14)),
                hook=label(hk[0], 78, WHITE, RED + (255,), outline=WHITE),
                hook2=label(hk[1], 78, DARK, (GOLD if i else WHITE) + (255,), outline=RED) if hk[1] else None,
                subs=chunks(s['say'], starts[i], t1) if VOICE else stack(s['say'], starts[i], t1))
S1, S2 = scene_set(0, 0, T1), scene_set(1, T1, T2)
S3 = dict(chip=label(SC[2]['dialect'], 44, DARK, GOLD, pad=(30, 14)),
          l1=label(SC[2]['hook'][0], 86, GOLD, stroke=3, pad=(10, 10)),
          l2=label(spec['service_line'], 54, WHITE, RED + (255,), outline=GOLD, pad=(34, 18)),
          l3=label('അച്ചടിശാല, പാരിപ്പള്ളി', 70, WHITE, stroke=3, pad=(10, 10)),
          l4=label('WhatsApp: 94464 45151', 60, DARK, WHITE + (255,), pad=(36, 18)),
          l5=label('Follow ചെയ്താൽ 5% OFF', 50, DARK, GOLD + (255,), pad=(30, 14)))
QQ = label('?!', 120, GOLD, stroke=5, pad=(6, 6))

def kb(img, t, t0, t1, z0, z1, cx=0.5, cy=0.45):
    p = (t - t0) / max(0.1, t1 - t0); z = z0 + (z1 - z0) * p
    w, h = int(W / z), int(H / z); x = int((W - w) * cx); y = int((H - h) * cy)
    return img.crop((x, y, x + w, y + h)).resize((W, H), Image.BILINEAR)

def frame(t):
    if t < T1: fr = kb(toon('a', t) if TWO_D else A, t, 0, T1, 1.0, 1.10); S = S1; ts = 0
    elif t < T2: fr = kb(toon('b', t - T1) if TWO_D else B, t, T1, T2, 1.04, 1.14, 0.55); S = S2; ts = T1
    else: fr = endbg.copy(); S = S3; ts = T2
    lt = t - ts
    if S is not S3:
        put(fr, plate, W - plate.width / 2 - 30, 70 + plate.height / 2, 1)
        put(fr, S['chip'], 40 + S['chip'].width / 2, 70 + plate.height / 2, lt / 0.3, 'up')
        put(fr, S['hook'], W / 2, 265 if TWO_D else 330, lt / 0.35, 'pop')
        if S['hook2'] is not None: put(fr, S['hook2'], W / 2, 405 if TWO_D else 470, (lt - 0.35) / 0.35, 'pop')
        for a, b, im in S['subs']:
            if a <= t < b: put(fr, im, W / 2, 1580 if TWO_D else 1450, (t - a) / 0.2, 'up')
        if S is S1 and t > T1 * 0.72:
            put(fr, QQ, W / 2, 900 + 12 * math.sin(t * 9), (t - T1 * 0.72) / 0.25, 'pop')
    else:
        put(fr, S['chip'], W / 2, 170, lt / 0.3, 'up')
        put(fr, S['l1'], W / 2, 330, lt / 0.3, 'pop')
        s = 1 + 0.025 * math.sin(lt * 5)
        put(fr, bigplate.resize((int(bigplate.width * s), int(bigplate.height * s)), Image.LANCZOS), W / 2, 720, (lt - 0.15) / 0.4, 'pop')
        put(fr, S['l2'], W / 2, 1060, (lt - 0.5) / 0.35, 'up')
        put(fr, S['l3'], W / 2, 1230, (lt - 0.75) / 0.35, 'up')
        put(fr, S['l4'], W / 2, 1390, (lt - 1.0) / 0.35, 'pop')
        put(fr, S['l5'], W / 2, 1540, (lt - 1.3) / 0.35, 'pop')
    for c in (T1, T2):
        if c <= t < c + 0.12:
            fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - (t - c) / 0.12)))))
    return fr.convert('RGB')

if os.environ.get('STILLS'):
    for s in os.environ['STILLS'].split(','):
        frame(float(s)).save(f'{D}/still_{s}.jpg', quality=85)
    sys.exit()

p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                      '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-crf', '19', f'{D}/video.mp4'],
                     stdin=subprocess.PIPE)
for i in range(int(END * FPS)):
    p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait()

sh('python3', f'{HERE}/bed.py', f'{D}/bed.wav', str(END), f'{T1:.2f}', f'{T2:.2f}')
d = [int(x * 1000) for x in starts]
sh('ffmpeg', '-y', '-loglevel', 'error', '-i', f'{D}/video.mp4', '-i', f'{D}/l0.wav', '-i', f'{D}/l1.wav', '-i', f'{D}/l2.wav',
   '-i', f'{D}/bed.wav', '-filter_complex',
   f'[1]adelay={d[0]}|{d[0]}[a0];[2]adelay={d[1]}|{d[1]}[a1];[3]adelay={d[2]}|{d[2]}[a2];'
   f'[a0][a1][a2]amix=inputs=3:normalize=0,volume=1.6[v];[4]volume={0.45 if VOICE else 1.0}[b];'
   '[v][b]amix=inputs=2:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5[a]',
   '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-t', str(END),
   '-movflags', '+faststart', OUT)
print(f'OUT={OUT}')
