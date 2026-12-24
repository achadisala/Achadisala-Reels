"""Flat 2D cartoon characters (shop-owner Chettan and Chechi) and a shop background, drawn with PIL.
draw(who, expr, pose, t, talk, props) -> RGBA image (500x800) for time t seconds."""
import math
from PIL import Image, ImageDraw, ImageFilter
S = 2                       # supersample factor
CW, CH = 500, 800           # output size of one character
OL = (52, 32, 26)           # outline colour
SKIN = (201, 138, 96); SKIN_D = (170, 108, 72); CHEEK = (236, 140, 130)
def _l(d, pts, w, c=OL): d.line([(x*S, y*S) for x, y in pts], fill=c, width=int(w*S), joint='curve')
def _e(d, cx, cy, rx, ry, fill, ow=6, out=OL): d.ellipse([(cx-rx)*S, (cy-ry)*S, (cx+rx)*S, (cy+ry)*S], fill=fill, outline=out, width=int(ow*S) if out else 0)
def _arm(d, sx, sy, ang, elbow, col, L1=120, L2=110):
    a = math.radians(ang); ex, ey = sx + L1*math.sin(a), sy + L1*math.cos(a)
    b = math.radians(ang + elbow); hx, hy = ex + L2*math.sin(b), ey + L2*math.cos(b)
    _l(d, [(sx, sy), (ex, ey), (hx, hy)], 44); _l(d, [(sx, sy), (ex, ey), (hx, hy)], 32, col)
    _e(d, hx, hy, 26, 26, SKIN)
    return hx, hy
POSES = {  # (left shoulder angle, elbow), (right ...) ; angle 0 = straight down, positive = toward screen-right
    'down': ((-12, 6), (12, -6)), 'head': ((-12, 6), (160, 40)), 'wave': ((-12, 6), (150, -30)),
    'up': ((-150, 10), (150, -10)), 'point': ((-12, 6), (95, 10)), 'idea': ((-12, 6), (150, -20)), 'hips': ((-40, 80), (40, -80)),
}
LOOKS = {  # optional outfits so two Reels in a row never show the same person: skin, skin shade, shirt, hair, towel/dupatta
    'man': [((201,138,96),(170,108,72),(250,248,240),(28,24,24),(232,120,130)), ((176,112,74),(146,88,56),(70,130,220),(28,24,24),None), ((214,156,114),(184,124,86),(245,170,50),(225,225,225),None),
            ((160,100,66),(130,78,50),(46,160,110),(28,24,24),None), ((205,144,104),(174,114,78),(205,60,70),(74,46,30),None), ((190,128,88),(160,100,66),(150,100,210),(150,150,150),(250,205,70))],
    'woman': [((201,138,96),(170,108,72),(124,204,196),(30,24,24),(240,150,60)), ((186,122,82),(156,94,62),(225,70,120),(30,24,24),(255,215,90)), ((214,156,114),(184,124,86),(250,190,60),(205,205,205),(200,60,60)),
              ((168,106,70),(138,82,54),(110,90,210),(30,24,24),(255,150,190))]}
def draw(who, expr='happy', pose='down', t=0.0, talk=False, props=(), look=0):
    global SKIN, SKIN_D
    SKIN, SKIN_D, l_shirt, l_hair, l_cloth = LOOKS[who][look % len(LOOKS[who])]
    im = Image.new('RGBA', (CW*S, CH*S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bob = 6*math.sin(t*2*math.pi*0.9); hx, hy = 250, 250 + bob          # head centre
    man = who == 'man'
    shirt = l_shirt
    wobble = 8*math.sin(t*9) if pose == 'wave' else 0
    (la, le), (ra, re) = POSES.get(pose, POSES['down'])
    # body
    top = hy + 150
    if man: d.polygon([(x*S, y*S) for x, y in [(150, top+40), (350, top+40), (365, 800), (135, 800)]], fill=(255, 255, 255), outline=OL, width=6*S)
    else: d.polygon([(x*S, y*S) for x, y in [(150, top+40), (350, top+40), (390, 800), (110, 800)]], fill=shirt, outline=OL, width=6*S)
    d.rounded_rectangle([130*S, top*S, 370*S, (top+260)*S], radius=70*S, fill=shirt, outline=OL, width=6*S)
    if man and l_cloth: _l(d, [(175, top+10), (215, top+120), (205, top+230)], 26, l_cloth)      # towel on shoulder
    if not man:
        _l(d, [(140, top+30), (250, top+110), (360, top+30)], 22, l_cloth)               # dupatta
        for k in range(5): _e(d, 250, top+150+k*22, 4, 4, (255, 255, 255), 0, None)
    _arm(d, 145, top+40, la, le, shirt)
    _arm(d, 355, top+40, ra + wobble, re, shirt)
    # neck + head
    d.rectangle([225*S, (hy+120)*S, 275*S, (top+20)*S], fill=SKIN)
    if not man: _e(d, 250, hy-40, 175, 175, l_hair, 0, None)                          # hair behind
    _e(d, 88, hy+10, 24, 34, SKIN); _e(d, 412, hy+10, 24, 34, SKIN)                           # ears
    _e(d, hx, hy, 165, 158, SKIN)
    if man:
        d.chord([(hx-168)*S, (hy-175)*S, (hx+168)*S, (hy+90)*S], 180, 360, fill=l_hair, outline=OL, width=6*S)
        _e(d, hx-40, hy-118, 50, 16, tuple(min(255, c + 60) for c in l_hair), 0, None)                                   # hair shine
    else:
        _e(d, hx, hy-185, 62, 55, l_hair)                                               # bun
        d.chord([(hx-170)*S, (hy-170)*S, (hx+170)*S, (hy+60)*S], 180, 360, fill=l_hair, outline=OL, width=6*S)
        _e(d, 86, hy+60, 10, 10, (244, 196, 64), 3); _e(d, 414, hy+60, 10, 10, (244, 196, 64), 3)   # earrings
        _e(d, hx, hy-62, 9, 9, (200, 30, 40), 0, None)                                       # bindi
    # eyes
    blink = (t % 3.1) < 0.12
    ey = hy - 5; big = 46 if expr == 'shock' else 40
    for ex in (hx-62, hx+62):
        if blink: _l(d, [(ex-34, ey), (ex+34, ey)], 7)
        else:
            _e(d, ex, ey, big-6, big, (255, 255, 255))
            px = 6 if expr == 'idea' else 0; py = 8 if expr == 'sad' else (-8 if expr == 'idea' else 0)
            _e(d, ex+px, ey+py, 17, 19, (40, 28, 24), 0, None); _e(d, ex+px+6, ey+py-7, 5, 5, (255, 255, 255), 0, None)
    # eyebrows
    for sgn, ex in ((-1, hx-62), (1, hx+62)):
        if expr in ('sad', 'worried'): pts = [(ex-34*sgn, ey-62), (ex+30*sgn, ey-46)]  # inner end raised
        elif expr == 'shock': pts = [(ex-32, ey-82), (ex+32, ey-82)]
        elif expr == 'angry': pts = [(ex-34*sgn, ey-46), (ex+30*sgn, ey-64)]
        else: pts = [(ex-32, ey-60), (ex, ey-68), (ex+32, ey-60)]
        _l(d, pts, 12, (30, 22, 20))
    _e(d, hx-105, hy+55, 26, 15, CHEEK, 0, None); _e(d, hx+105, hy+55, 26, 15, CHEEK, 0, None)
    _e(d, hx, hy+40, 18, 14, SKIN_D, 0, None)                                                 # nose
    # mouth
    my = hy + 95; op = abs(math.sin(t*13)) if talk else 0
    if expr == 'shock': _e(d, hx, my+4, 24, 30, (120, 30, 30))
    elif op > 0.15: _e(d, hx, my, 34, 8+22*op, (120, 30, 30))
    elif expr in ('sad', 'worried'): d.arc([(hx-40)*S, my*S, (hx+40)*S, (my+50)*S], 200, 340, fill=OL, width=8*S)
    else: d.chord([(hx-50)*S, (my-40)*S, (hx+50)*S, (my+30)*S], 0, 180, fill=(140, 40, 40), outline=OL, width=6*S)
    if man:                                                                                    # mustache
        for sgn in (-1, 1): d.chord([(hx + (0 if sgn > 0 else -80))*S, (my-48)*S, (hx + (80 if sgn > 0 else 0))*S, (my-4)*S], 180, 360, fill=(28, 24, 24))
    # props
    if 'sweat' in props: _e(d, hx+150, hy-60+8*math.sin(t*4), 12, 20, (120, 190, 240), 3)
    if 'bulb' in props:
        by = hy - 230 + 6*math.sin(t*5); gl = 120 + int(80*abs(math.sin(t*6)))
        _e(d, hx+165, by, 58, 58, (255, 236, 120, gl), 0, None); _e(d, hx+165, by, 38, 40, (255, 222, 60))
        d.rectangle([(hx+150)*S, (by+38)*S, (hx+180)*S, (by+58)*S], fill=(150, 150, 150), outline=OL, width=3*S)
    if 'sparkle' in props:
        for k, (sx, sy) in enumerate([(60, 70), (440, 90), (40, 330), (460, 300)]):
            r = 16 + 10*abs(math.sin(t*5 + k)); _l(d, [(sx-r, sy), (sx+r, sy)], 6, (244, 196, 64)); _l(d, [(sx, sy-r), (sx, sy+r)], 6, (244, 196, 64))
    out = im.resize((CW, CH), Image.LANCZOS)
    if 'cloud' in props:
        c = Image.new('RGBA', (CW*S, 300*S), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
        for cx, cy, r in ((170, 120, 70), (250, 90, 90), (335, 125, 65)): _e(cd, cx, cy, r, r*0.8, (120, 128, 140), 0, None)
        for k in range(6):
            yy = (160 + ((t*300 + k*45) % 120)); _l(cd, [(150 + k*40, yy), (144 + k*40, yy+24)], 5, (120, 180, 240))
        out2 = Image.new('RGBA', (CW, CH + 300), (0, 0, 0, 0)); out2.alpha_composite(c.resize((CW, 300), Image.LANCZOS), (0, 0)); out2.alpha_composite(out, (0, 300 - 230)); return out2.crop((0, 0, CW, CH + 70))
    return out
def shop_bg(W=1080, H=1920):
    im = Image.new('RGB', (W*S//2, H*S//2), (250, 232, 205)); d = ImageDraw.Draw(im); s = S/2
    def R(box, **k): d.rectangle([v*s for v in box], **k)
    for y in range(0, H, 8): R([0, y, W, y+8], fill=(250 - y//60, 228 - y//50, 200 - y//45))
    cols = [(220, 70, 60), (60, 140, 200), (244, 196, 64), (90, 170, 110), (200, 90, 160), (240, 140, 60)]
    for row, y in enumerate((520, 760, 1000)):
        x = 60
        while x < W - 120:
            w = 60 + (x*7 + row*13) % 70; h = 90 + (x*3 + row*29) % 80
            R([x, y-h, x+w, y], fill=cols[(x//37 + row) % 6], outline=OL, width=int(4*s)); x += w + 18
        R([30, y, W-30, y+26], fill=(150, 96, 60), outline=OL, width=int(5*s))
    return im.resize((W, H), Image.LANCZOS)
def counter(W=1080):
    im = Image.new('RGBA', (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 40, W, 520], fill=(178, 40, 32), outline=OL, width=6)
    d.rectangle([0, 0, W, 50], fill=(150, 96, 60), outline=OL, width=6)
    for x in range(40, W, 140): d.line([x, 70, x, 500], fill=(150, 30, 24), width=4)
    return im
def _grad(W, H, top, bot):
    import numpy as np
    t = np.linspace(0, 1, H)[:, None, None]
    a = np.array(top)[None, None, :]; b = np.array(bot)[None, None, :]
    return Image.fromarray(np.repeat((a*(1-t) + b*t), W, axis=1).astype('uint8'))
def room_bg(W=1080, H=1920):
    """Night study room: purple sky in the window, moon, string lights, posters, desk with laptop and paper pile."""
    im = _grad(W, H, (58, 34, 120), (160, 60, 150)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([600, 170, 1000, 620], radius=26, fill=(24, 22, 80), outline=(255, 214, 90), width=14)   # window
    d.line([800, 170, 800, 620], fill=(255, 214, 90), width=10); d.line([600, 395, 1000, 395], fill=(255, 214, 90), width=10)
    d.ellipse([850, 220, 960, 330], fill=(255, 244, 190))
    for sx, sy in ((650, 250), (720, 470), (900, 520), (660, 560), (760, 230)): d.ellipse([sx-6, sy-6, sx+6, sy+6], fill=(255, 255, 255))
    d.rounded_rectangle([70, 230, 330, 560], radius=14, fill=(255, 120, 80), outline=OL, width=6)                 # posters
    d.ellipse([140, 300, 260, 420], fill=(255, 220, 70)); d.rectangle([110, 460, 290, 500], fill=(70, 200, 190))
    d.rounded_rectangle([380, 300, 540, 520], radius=14, fill=(60, 200, 160), outline=OL, width=6)
    d.polygon([(460, 330), (510, 470), (410, 470)], fill=(255, 90, 140))
    cols = [(255, 80, 120), (255, 210, 60), (80, 220, 140), (80, 170, 255), (255, 140, 40)]
    for k, x in enumerate(range(20, W, 70)):                                                                      # string lights
        y = 120 + int(30*math.sin(x/120)); d.ellipse([x-13, y-6, x+13, y+26], fill=cols[k % 5]); d.ellipse([x-26, y-18, x+26, y+38], outline=cols[k % 5])
    d.line([(x, 120 + int(30*math.sin(x/120))) for x in range(0, W, 10)], fill=(40, 30, 60), width=4)
    d.rectangle([0, 1420, W, H], fill=(110, 60, 40)); d.rectangle([0, 1420, W, 1460], fill=(150, 90, 55))           # desk
    d.rounded_rectangle([640, 1260, 1000, 1440], radius=10, fill=(70, 80, 110), outline=OL, width=6)               # laptop
    d.rectangle([665, 1280, 975, 1420], fill=(120, 230, 255))
    for k in range(7): d.rectangle([60+k*6, 1400-k*24, 360+k*6, 1420-k*24], fill=(255, 255, 255) if k % 2 else (250, 240, 210), outline=OL, width=3)  # paper pile
    d.ellipse([470, 1300, 590, 1330], fill=(255, 230, 120, 80)); d.polygon([(500, 1200), (560, 1200), (590, 1300), (470, 1300)], fill=(255, 200, 60), outline=OL)  # lamp
    return im
def campus_bg(W=1080, H=1920):
    """Bright sunny day: blue sky, sun, clouds, trees, colourful shop front with the Achadisala board."""
    im = _grad(W, H, (90, 190, 255), (200, 240, 255)); d = ImageDraw.Draw(im)
    d.ellipse([820, 110, 1000, 290], fill=(255, 220, 60)); d.ellipse([790, 80, 1030, 320], outline=(255, 236, 140), width=10)
    for cx, cy in ((180, 220), (560, 160)):
        for dx, r in ((-60, 50), (0, 70), (60, 50)): d.ellipse([cx+dx-r, cy-r, cx+dx+r, cy+r], fill=(255, 255, 255))
    for tx in (60, 1000):                                                                                         # trees
        d.rectangle([tx-20, 700, tx+20, 1100], fill=(130, 80, 40)); d.ellipse([tx-140, 470, tx+140, 800], fill=(60, 190, 90), outline=OL, width=5)
    d.rectangle([150, 560, 930, 1440], fill=(255, 245, 225), outline=OL, width=6)                                  # shop front
    d.rectangle([130, 500, 950, 640], fill=(200, 40, 40), outline=OL, width=6)
    for k, x in enumerate(range(150, 930, 78)): d.rectangle([x, 640, x+78, 720], fill=(255, 200, 40) if k % 2 else (255, 255, 255), outline=OL, width=3)  # awning
    for k, x in enumerate((210, 420, 640)):
        d.rectangle([x, 800, x+170, 1060], fill=[(255, 120, 150), (90, 200, 255), (120, 220, 120)][k], outline=OL, width=5)
    d.rectangle([0, 1440, W, H], fill=(250, 200, 120)); d.rectangle([0, 1440, W, 1480], fill=(230, 170, 90))
    for k, x in enumerate(range(30, W, 120)): d.polygon([(x, 30), (x+60, 30), (x+30, 100)], fill=[(255, 80, 120), (255, 210, 60), (80, 200, 140), (80, 160, 255)][k % 4])  # bunting
    d.line([0, 30, W, 30], fill=OL, width=4)
    return im
def pop_bg(W=1080, H=1920, c1=(230, 40, 120), c2=(255, 150, 40)):
    """Bright CTA background: gradient with confetti."""
    im = _grad(W, H, c1, c2); d = ImageDraw.Draw(im)
    cols = [(255, 230, 80), (80, 220, 255), (255, 255, 255), (120, 255, 160)]
    for k in range(70):
        x = (k*137) % W; y = (k*263) % H; d.rectangle([x, y, x+16, y+28], fill=cols[k % 4])
    return im
def dubai_bg(W=1080, H=1920):
    """Gulf city at dusk: orange-pink sky, skyline with lit windows, tall tower, palm trees, balcony rail."""
    im = _grad(W, H, (255, 120, 80), (120, 50, 150)); d = ImageDraw.Draw(im)
    d.ellipse([120, 360, 300, 540], fill=(255, 230, 120))
    blds = [(0, 900, 150), (150, 760, 140), (290, 980, 120), (410, 600, 110), (520, 820, 150), (670, 700, 130), (800, 920, 140), (940, 780, 140)]
    for x, top, w in blds:
        d.rectangle([x, top, x+w, 1500], fill=(60, 40, 110), outline=(40, 25, 80), width=4)
        for wy in range(top+30, 1480, 60):
            for wx in range(x+18, x+w-20, 36): d.rectangle([wx, wy, wx+16, wy+26], fill=(255, 220, 110) if (wx*7+wy) % 3 else (90, 70, 150))
    d.polygon([(860, 1500), (880, 260), (900, 140), (920, 260), (940, 1500)], fill=(80, 60, 140), outline=(255, 200, 120), width=4)   # tall tower
    for px in (70, 1010):
        d.line([px, 1500, px+10, 1100], fill=(110, 70, 40), width=22)
        for a in range(-80, 100, 32): d.line([px+10, 1100, px+10+int(130*math.sin(math.radians(a))), 1100+int(60*math.cos(math.radians(a)))-40], fill=(40, 170, 90), width=18)
    d.rectangle([0, 1440, W, H], fill=(70, 50, 90)); d.rectangle([0, 1440, W, 1470], fill=(200, 200, 220))
    for x in range(0, W, 60): d.line([x, 1470, x, 1700], fill=(200, 200, 220), width=8)
    return im
def home_bg(W=1080, H=1920):
    """Kerala home sit-out: tiled roof, green walls, pillars, plants, rangoli floor, flowers."""
    im = _grad(W, H, (120, 210, 255), (200, 245, 255)); d = ImageDraw.Draw(im)
    d.polygon([(0, 420), (W//2, 160), (W, 420)], fill=(200, 80, 50), outline=OL)
    for y in range(220, 420, 36): d.line([(W//2 - (y-160)*2, y), (W//2 + (y-160)*2, y)], fill=(170, 60, 40), width=5)
    d.rectangle([0, 420, W, 1450], fill=(120, 210, 160), outline=OL, width=6)
    d.rectangle([380, 600, 700, 1450], fill=(150, 90, 50), outline=OL, width=6); d.rectangle([400, 620, 680, 1430], fill=(180, 110, 60))  # door
    for x in (60, 960): d.rectangle([x, 420, x+60, 1450], fill=(255, 245, 225), outline=OL, width=5)
    d.rectangle([150, 600, 330, 820], fill=(255, 220, 120), outline=OL, width=6); d.rectangle([750, 600, 930, 820], fill=(255, 220, 120), outline=OL, width=6)
    d.rectangle([0, 1450, W, H], fill=(240, 120, 80))
    cols = [(255, 230, 80), (255, 255, 255), (80, 200, 255), (255, 80, 160)]
    for k, r in enumerate((260, 200, 140, 80)): d.ellipse([W//2-r, 1700-r//2, W//2+r, 1700+r//2], fill=cols[k], outline=OL, width=3)  # rangoli
    for px in (140, 940):
        d.rectangle([px-40, 1330, px+40, 1450], fill=(200, 100, 60), outline=OL, width=4)
        for k in range(6): d.ellipse([px-70+k*24, 1240-(k % 2)*30, px-30+k*24, 1290-(k % 2)*30], fill=(60, 180, 90))
        d.ellipse([px-14, 1230, px+14, 1258], fill=(255, 80, 120))
    return im
def night_shop_bg(W=1080, H=1920, lit=False):
    """Shop front at night. lit=False: dull and dark, blank board (the 'before'). lit=True: glowing board, string lights, warm light spill (the 'after')."""
    im = campus_bg(W, H).convert('RGB')
    import numpy as np
    a = np.asarray(im).astype('float32')
    night = np.array([30, 34, 80], 'float32')
    a = a*0.28 + night*0.5
    im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    d.ellipse([840, 130, 960, 250], fill=(250, 245, 210))
    for sx, sy in ((120, 160), (300, 90), (520, 230), (700, 120), (420, 380), (980, 380)): d.ellipse([sx-5, sy-5, sx+5, sy+5], fill=(255, 255, 255))
    if not lit:
        d.rectangle([130, 500, 950, 640], fill=(70, 60, 60), outline=(20, 20, 30), width=6)       # blank, unlit board
        return im
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.rounded_rectangle([90, 460, 990, 690], radius=40, fill=(255, 210, 80, 150))
    g = g.filter(ImageFilter.GaussianBlur(40)); im = Image.alpha_composite(im.convert('RGBA'), g).convert('RGB'); d = ImageDraw.Draw(im)
    d.rectangle([130, 500, 950, 640], fill=(255, 236, 150), outline=(255, 255, 255), width=6)    # lit board
    d.polygon([(150, 1440), (930, 1440), (1080, 1920), (0, 1920)], fill=(120, 100, 70))         # light spill on ground
    cols = [(255, 80, 120), (255, 210, 60), (80, 220, 140), (80, 170, 255), (255, 140, 40)]
    for k, x in enumerate(range(160, 930, 60)): d.ellipse([x-11, 712, x+11, 738], fill=cols[k % 5])
    return im
def marquee(text, t, w=900, h=190, speed=260):
    """LED scrolling board: black panel, glowing amber dot-matrix text moving right to left."""
    from PIL import ImageFont
    f = ImageFont.truetype('/usr/share/fonts/opentype/malayalam/Manjari-Bold.otf', 120, layout_engine=ImageFont.Layout.RAQM)
    bb = f.getbbox(text); tw = bb[2]-bb[0]
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle([0, 0, w-1, h-1], radius=18, fill=(12, 12, 16, 255), outline=(150, 150, 160, 255), width=8)
    T = Image.new('RGBA', (w, h), (0, 0, 0, 0)); td = ImageDraw.Draw(T)
    x = w - int((t*speed) % (tw + w))
    td.text((x - bb[0], (h - (bb[3]-bb[1]))//2 - bb[1]), text, font=f, fill=(255, 170, 30, 255))
    glow = T.filter(ImageFilter.GaussianBlur(7))
    mask = Image.new('L', (w, h), 0); md = ImageDraw.Draw(mask)
    for yy in range(14, h-10, 9):
        for xx in range(14, w-10, 9): md.rectangle([xx, yy, xx+6, yy+6], fill=255)
    dots = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dots.paste(T, (0, 0), mask)
    clip = Image.new('L', (w, h), 0); ImageDraw.Draw(clip).rounded_rectangle([10, 10, w-11, h-11], radius=12, fill=255)
    for layer in (glow, dots):
        a = layer.split()[3]; a = Image.composite(a, Image.new('L', (w, h), 0), clip); layer.putalpha(a)
        L.alpha_composite(layer)
    return L
def _dim(im, k, tint):
    import numpy as np
    a = np.asarray(im.convert('RGB')).astype('float32')
    return Image.fromarray(np.clip(a*k + np.array(tint, 'float32'), 0, 255).astype('uint8'))
def building_bg(W=1080, H=1920, done=False):
    """Roadside new building (flex printing): before = dull grey concrete under a grey sky with a bare board frame and brick pile; after = painted, bunting, red banner panel."""
    im = _grad(W, H, (150, 160, 170), (215, 218, 222)) if not done else _grad(W, H, (70, 175, 255), (205, 240, 255)); d = ImageDraw.Draw(im)
    wall, trim = ((176, 176, 170), (120, 120, 118)) if not done else ((255, 214, 90), (230, 80, 60))
    d.rectangle([110, 420, 970, 1450], fill=wall, outline=OL, width=6)
    d.rectangle([90, 400, 990, 470], fill=trim, outline=OL, width=6)                                  # roof edge
    for x, w_ in ((170, 220), (430, 220), (690, 220)):                                                  # windows / shutters
        d.rectangle([x, 800, x+w_, 1100], fill=(110, 110, 110) if not done else (120, 210, 255), outline=OL, width=5)
        d.line([x+w_//2, 800, x+w_//2, 1100], fill=OL, width=4)
    d.rectangle([430, 1130, 650, 1450], fill=(90, 90, 90) if not done else (200, 60, 90), outline=OL, width=6)  # door
    if not done:
        d.rectangle([130, 500, 950, 640], fill=(120, 118, 114), outline=OL, width=6)                  # empty frame
        for k, (bx, by) in enumerate(((20, 1380), (110, 1350), (200, 1390), (60, 1310))): d.rectangle([bx, by, bx+90, by+44], fill=(150, 80, 60), outline=OL, width=3)   # bricks
    else:
        d.ellipse([820, 90, 1000, 270], fill=(255, 222, 70))
        d.rectangle([130, 500, 950, 640], fill=(210, 36, 40), outline=(255, 255, 255), width=8)
        cols = [(255, 80, 120), (255, 255, 255), (80, 200, 140), (80, 160, 255)]
        for k, x in enumerate(range(30, W, 100)): d.polygon([(x, 650), (x+60, 650), (x+30, 730)], fill=cols[k % 4], outline=OL)
        for bx, c in ((60, (255, 80, 120)), (990, (80, 170, 255))):
            d.ellipse([bx-50, 960, bx+50, 1090], fill=c, outline=OL, width=4); d.line([bx, 1090, bx, 1450], fill=OL, width=4)
    d.rectangle([0, 1450, W, H], fill=(120, 120, 124) if not done else (250, 200, 120))
    for x in range(0, W, 160): d.rectangle([x+40, 1690, x+120, 1710], fill=(240, 240, 240))
    return im if done else _dim(im, 0.5, (8, 10, 44))   # before = dull dusk
def street_bg(W=1080, H=1920, lit=False):
    """Night street (3D LED): navy sky, skyline, warm lit neighbour shops at the sides, our shop with a dark shutter. lit = glowing sign + light spill."""
    im = _grad(W, H, (14, 18, 52), (60, 40, 100)); d = ImageDraw.Draw(im)
    d.ellipse([60, 110, 190, 240], fill=(250, 245, 210))
    import random; r = random.Random(7)
    for x, top, w_ in ((0, 700, 120), (120, 620, 100), (880, 660, 110), (990, 740, 100), (560, 380, 100), (700, 450, 90)):
        d.rectangle([x, top, x+w_, 1450], fill=(34, 30, 70))
        for wy in range(top+30, 1400, 60):
            for wx in range(x+14, x+w_-16, 34):
                if r.random() < 0.55: d.rectangle([wx, wy, wx+14, wy+22], fill=(255, 214, 120))
    d.rectangle([150, 560, 930, 1450], fill=(46, 44, 82), outline=(10, 10, 30), width=6)               # our shop
    d.rectangle([220, 860, 860, 1440], fill=(70, 70, 92), outline=(10, 10, 30), width=5)                # rolling shutter
    for y in range(870, 1440, 30): d.line([220, y, 860, y], fill=(52, 52, 74), width=4)
    d.rectangle([0, 1450, W, H], fill=(40, 36, 62)); d.rectangle([0, 1450, W, 1480], fill=(90, 84, 120))
    for x in range(0, W, 200): d.rectangle([x+60, 1700, x+160, 1716], fill=(150, 146, 170))
    if not lit:
        d.rectangle([130, 500, 950, 640], fill=(58, 54, 70), outline=(10, 10, 30), width=6)
        return im
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.rounded_rectangle([80, 450, 1000, 700], radius=50, fill=(255, 210, 80, 170)); gd.polygon([(220, 870), (860, 870), (1080, 1920), (0, 1920)], fill=(255, 220, 130, 70))
    g = g.filter(ImageFilter.GaussianBlur(46)); im = Image.alpha_composite(im.convert('RGBA'), g).convert('RGB'); d = ImageDraw.Draw(im)
    d.rectangle([130, 500, 950, 640], fill=(255, 238, 150), outline=(255, 255, 255), width=6)
    cols = [(255, 80, 120), (255, 210, 60), (80, 220, 140), (80, 170, 255), (255, 140, 40)]
    for k, x in enumerate(range(160, 930, 60)): d.ellipse([x-11, 660, x+11, 686], fill=cols[k % 5])
    return im
def inside_bg(W=1080, H=1920, lit=False):
    """Shop interior (LED scrolling board): teal wall, shelves of boxes, wooden counter, tiled floor, wall panel slot at the top. lit = bright and warm; unlit = dim and dull."""
    im = _grad(W, H, (70, 170, 170), (150, 215, 200)); d = ImageDraw.Draw(im)
    d.rectangle([130, 500, 950, 640], fill=(60, 60, 64), outline=OL, width=6)                           # wall panel
    cols = [(255, 120, 150), (255, 210, 70), (90, 200, 255), (160, 120, 255), (120, 220, 120)]
    for sy in (760, 960, 1160):                                                                          # shelves
        d.rectangle([40, sy+110, 300, sy+128], fill=(130, 80, 45), outline=OL, width=3); d.rectangle([780, sy+110, 1040, sy+128], fill=(130, 80, 45), outline=OL, width=3)
        for k in range(5):
            d.rectangle([52+k*50, sy+30, 92+k*50, sy+110], fill=cols[(k+sy//200) % 5], outline=OL, width=3)
            d.rectangle([792+k*50, sy+30, 832+k*50, sy+110], fill=cols[(k+2+sy//200) % 5], outline=OL, width=3)
    for lx in (270, 540, 810):                                                                           # ceiling lamps
        d.line([lx, 0, lx, 130], fill=OL, width=4); d.polygon([(lx-60, 190), (lx+60, 190), (lx+30, 130), (lx-30, 130)], fill=(255, 240, 180), outline=OL)
    d.rectangle([0, 1440, W, H], fill=(235, 225, 205))
    for k, x in enumerate(range(0, W, 120)):
        for j, y in enumerate(range(1440, H, 120)):
            if (k+j) % 2: d.rectangle([x, y, x+120, y+120], fill=(205, 190, 165))
    d.rounded_rectangle([0, 1380, W, 1470], radius=10, fill=(150, 95, 55), outline=OL, width=6)         # counter top
    if not lit: return _dim(im, 0.5, (8, 10, 40))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for lx in (270, 540, 810): gd.ellipse([lx-180, 120, lx+180, 560], fill=(255, 230, 150, 90))
    g = g.filter(ImageFilter.GaussianBlur(50)); return Image.alpha_composite(im.convert('RGBA'), g).convert('RGB')
def playground_bg(W=1080, H=1920, lit=False):
    """Village playground (jersey): sky, stands with colourful crowd, goalposts, green field, banner panel. lit = sunny and bright; unlit = overcast and dull."""
    im = _grad(W, H, (90, 190, 255), (210, 240, 255)) if lit else _grad(W, H, (150, 160, 175), (205, 210, 215)); d = ImageDraw.Draw(im)
    if lit: d.ellipse([60, 90, 240, 270], fill=(255, 222, 70))
    d.rectangle([0, 700, W, 1000], fill=(150, 150, 160), outline=OL, width=5)                          # stands
    cols = [(255, 80, 120), (255, 210, 60), (80, 200, 255), (120, 220, 120), (255, 140, 40)]
    for k, x in enumerate(range(10, W, 70)):
        for j, y in enumerate((730, 810, 890)): d.ellipse([x, y, x+56, y+56], fill=cols[(k+j) % 5], outline=OL, width=3)
    d.rectangle([130, 500, 950, 640], fill=(210, 36, 40) if lit else (110, 110, 112), outline=(255, 255, 255) if lit else OL, width=8)   # banner panel
    d.rectangle([0, 1000, W, H], fill=(60, 180, 90) if lit else (90, 130, 100))
    for k in range(0, 8): d.rectangle([0, 1000+k*120, W, 1060+k*120], fill=(50, 165, 80) if lit else (80, 120, 92))
    d.rectangle([300, 1060, 780, 1064], fill=(255, 255, 255)); d.rectangle([300, 1060, 304, 1250], fill=(255, 255, 255)); d.rectangle([776, 1060, 780, 1250], fill=(255, 255, 255))   # goal
    return im
def studio_bg(W=1080, H=1920, lit=False):
    """Design studio (logo): pastel wall, easel with colour swatches, desk with monitor. lit = colourful and bright; unlit = grey and dim."""
    im = _grad(W, H, (255, 205, 225), (255, 240, 200)) if lit else _grad(W, H, (130, 135, 150), (170, 172, 180)); d = ImageDraw.Draw(im)
    d.rectangle([130, 500, 950, 640], fill=(60, 60, 64) if not lit else (255, 255, 255), outline=OL, width=6)  # wall frame
    d.polygon([(720, 1400), (790, 760), (860, 1400)], outline=OL, fill=None); d.rectangle([640, 760, 940, 1080], fill=(250, 250, 250), outline=OL, width=6)  # easel
    cols = [(255, 80, 120), (255, 210, 60), (80, 200, 255), (120, 220, 120), (160, 120, 255), (255, 140, 40)]
    for k, c in enumerate(cols): d.ellipse([60+k*60, 1010, 110+k*60, 1060], fill=c if lit else (120, 120, 125), outline=OL, width=3)   # swatches
    if lit: d.ellipse([720, 830, 860, 970], fill=(255, 90, 140), outline=OL, width=5)
    d.rectangle([0, 1440, W, H], fill=(190, 150, 110)); d.rounded_rectangle([40, 1300, 330, 1440], radius=10, fill=(70, 80, 110), outline=OL, width=6)
    d.rectangle([60, 1318, 310, 1420], fill=(120, 230, 255) if lit else (90, 100, 110))
    return im if lit else _dim(im, 0.8, (0, 0, 12))
