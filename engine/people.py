"""New cast and new places for the 2D Reels (27 Dec 2026, Deepu: "another background and another person").
Needs: pip install skia-python; apt-get install libegl1 libgl1.
person(who, expr, pose, t, talk, props) -> RGBA 580x800, head centre at (250, 250), same poses/expressions as cartoon.draw.
scene(name, bright) -> RGB 1080x1920 (bright=False: the dull 'problem' version). counter(name) -> foreground wall."""
import math, random
import numpy as np, skia
from PIL import Image
CW, CH = 580, 800
def C(c, a=255): return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(a))
def mix(c, k):                                                       # k>0 lighter, k<0 darker
    return tuple(max(0, min(255, v + (255 - v) * k if k > 0 else v * (1 + k))) for v in c)
class G:
    def __init__(s, w, h): s.w, s.h = w, h; s.sf = skia.Surface(w, h); s.c = s.sf.getCanvas()
    def img(s): return Image.fromarray(s.sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, ), 'RGBA')
    def paint(s, col, a=255, w=0, grad=None, blur=0):
        p = skia.Paint(AntiAlias=True, Color=C(col, a))
        if grad: p.setShader(skia.GradientShader.MakeLinear([skia.Point(*grad[0]), skia.Point(*grad[1])], [C(col, a), C(grad[2], a if len(grad) < 4 else grad[3])]))
        if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return p
    def el(s, x, y, rx, ry, col, **k): s.c.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), s.paint(col, **k))
    def rc(s, x0, y0, x1, y1, col, r=0, **k): s.c.drawRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r, s.paint(col, **k))
    def poly(s, pts, col, **k): s.c.drawPath(P(pts, False), s.paint(col, **k))
    def blob(s, pts, col, **k): s.c.drawPath(P(pts, True), s.paint(col, **k))
    def line(s, pts, w, col, smooth=False, **k): s.c.drawPath(P(pts, smooth, False), s.paint(col, w=w, **k))
def P(pts, smooth, close=True):
    p = skia.Path(); n = len(pts); p.moveTo(*pts[0])
    if not smooth:
        for q in pts[1:]: p.lineTo(*q)
    else:                                                            # Catmull-Rom through the points
        for i in range(n if close else n - 1):
            g = (lambda j: pts[j % n]) if close else (lambda j: pts[max(0, min(n - 1, j))])
            a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
            p.cubicTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, *c)
    if close: p.close()
    return p

POSES = {'down': ((-10, 4), (10, -4)), 'head': ((-10, 4), (150, 62)), 'wave': ((-10, 4), (140, 30)), 'up': ((-148, -14), (148, 14)),
         'point': ((-10, 4), (88, 14)), 'idea': ((-10, 4), (128, 44)), 'hips': ((-44, 92), (44, -92))}
BLK = (34, 26, 28); GREY = (196, 196, 200)
# skin, hair colour, hair style, top colour, trim, clothes, extras; fw/fh face half-size; bw body half-width
CAST = {
 'student':  dict(sk=(208,148,104), hc=(44,28,24), hair='curly', top=(38,166,154), trim=(255,241,118), wear='hoodie', x=('glasses',), fw=104, fh=122, bw=98),
 'grandpa':  dict(sk=(190,130,92), hc=(236,236,238), hair='bald', top=(250,250,246), trim=(214,170,60), wear='shirt', x=('beard','glasses_thin'), fw=108, fh=128, bw=100),
 'driver':   dict(sk=(150,98,66), hc=BLK, hair='side', top=(196,160,96), trim=(150,116,62), wear='shirt', x=('stubble',), fw=112, fh=120, bw=112),
 'chef':     dict(sk=(196,134,92), hc=BLK, hair='chef', top=(250,250,250), trim=(229,57,53), wear='chef', x=('goatee',), fw=122, fh=116, bw=130),
 'kid':      dict(sk=(202,140,98), hc=BLK, hair='spiky', top=(245,250,255), trim=(30,70,160), wear='uniform', x=('freckle',), fw=116, fh=112, bw=80),
 'hipster':  dict(sk=(214,156,114), hc=(70,40,26), hair='quiff', top=(255,112,67), trim=(255,255,255), wear='stripe', x=('beard',), fw=106, fh=126, bw=106),
 'coach':    dict(sk=(164,108,72), hc=BLK, hair='cap', top=(30,136,229), trim=(255,235,59), wear='jersey', x=('whistle','stubble'), fw=112, fh=120, bw=118),
 'uncle':    dict(sk=(180,120,82), hc=(120,116,118), hair='side', top=(126,87,194), trim=(255,255,255), wear='polo', x=('glasses_thin','mush'), fw=126, fh=118, bw=136),
 'curlygirl':dict(sk=(196,134,94), hc=(58,32,26), hair='bigcurl', top=(255,179,0), trim=(216,27,96), wear='kurta', x=('glasses','ear'), fw=102, fh=118, bw=84),
 'jasmine':  dict(sk=(212,152,110), hc=BLK, hair='braid', top=(198,40,88), trim=(255,213,79), wear='saree', x=('bindi','ear','lash'), fw=102, fh=120, bw=86),
 'grandma':  dict(sk=(188,128,92), hc=(228,226,232), hair='bun', top=(252,248,236), trim=(206,160,44), wear='saree', x=('glasses_thin','ear','wrinkle'), fw=110, fh=118, bw=98),
 'hijab':    dict(sk=(218,162,122), hc=(0,137,123), hair='hijab', top=(0,105,110), trim=(178,235,242), wear='kurta', x=('lash',), fw=100, fh=116, bw=88),
 'office':   dict(sk=(176,116,80), hc=(30,22,26), hair='long', top=(66,133,244), trim=(255,255,255), wear='blazer', x=('lash','ear'), fw=100, fh=120, bw=86),
 'schoolgirl':dict(sk=(200,140,100), hc=BLK, hair='pigtail', top=(245,250,255), trim=(190,30,60), wear='uniform', x=('lash',), fw=112, fh=112, bw=78),
}
FEM = {'curlygirl', 'jasmine', 'grandma', 'hijab', 'office', 'schoolgirl'}

def person(who, expr='happy', pose='down', t=0.0, talk=False, props=(), look=0):
    p = CAST[who]; g = G(CW * 2, CH * 2); g.c.scale(2, 2); sk, hc = p['sk'], p['hc']; dk = mix(sk, -.2); fw, fh, bw = p['fw'], p['fh'], p['bw']
    tilt = 2.2 * math.sin(t * 3.1); bob = 5 * math.sin(t * 5.6); x, y = 250, 262 + bob; st = p['hair']; tp = p['top']; tr = p['trim']; X = p['x']
    fem = who in FEM; sh = y + fh + 62                                     # shoulder line
    g.c.save(); g.c.rotate(tilt, x, sh)
    # ---- hair behind the head
    if st == 'long': g.blob([(x-fw-24,y-40),(x-60,y-fh-34),(x+60,y-fh-34),(x+fw+24,y-40),(x+fw+34,y+150),(x+fw+6,y+250),(x,y+240),(x-fw-6,y+250),(x-fw-34,y+150)], mix(hc,-.1))
    if st == 'bigcurl':
        for k in range(15):
            a = math.radians(-215 + k * 250 / 14); g.el(x + (fw+34)*math.cos(a), y - 14 + (fh+22)*math.sin(a), 52, 52, mix(hc, .05*(k % 3)))
        g.el(x, y-30, fw+30, fh+20, hc)
    if st == 'bun': g.el(x, y-fh-44, 50, 44, hc); g.el(x, y-fh-48, 34, 26, mix(hc,-.08), w=4)
    if st == 'braid':
        g.el(x, y-20, fw+20, fh+16, hc)
        for k in range(7): g.el(x+fw+14+5*math.sin(t*3+k*.5), y+70+k*42, 27-k*1.6, 27, mix(hc, .1 if k % 2 else .02))
        for k in range(9): g.el(x+fw-30+k*6, y-84+k*17, 13, 13, (255,255,250)); g.el(x+fw-30+k*6, y-84+k*17, 4, 4, (255,238,170))
    if st == 'pigtail':
        for s in (-1, 1):
            w_ = 8 * math.sin(t * 5 + s); g.blob([(x+s*(fw+4),y-40),(x+s*(fw+62),y-30),(x+s*(fw+84)+w_,y+60),(x+s*(fw+50)+w_,y+140),(x+s*(fw+18),y+60)], hc)
            g.el(x+s*(fw+14), y-32, 17, 17, tr)
    if st == 'hijab': g.blob([(x-fw-30,y),(x-fw+6,y-fh-14),(x,y-fh-42),(x+fw-6,y-fh-14),(x+fw+30,y),(x+fw+38,y+130),(x+bw+22,y+260),(x,y+300),(x-bw-22,y+260),(x-fw-38,y+130)], mix(hc,-.18))
    g.c.restore()
    # ---- body
    B = 806; body = [(x-46,sh-44),(x-bw+4,sh-14),(x-bw-20,sh+50),(x-bw-6,sh+190),(x-bw-(22 if fem else 8),B),(x+bw+(22 if fem else 8),B),(x+bw+6,sh+190),(x+bw+20,sh+50),(x+bw-4,sh-14),(x+46,sh-44)]
    cp = P(body, True); g.c.save(); g.c.clipPath(cp, skia.ClipOp.kIntersect, True)
    g.rc(0, 0, CW, CH, tp, grad=((x-bw,0),(x+bw+30,0),mix(tp,-.22)))
    w = p['wear']
    if w == 'stripe':
        for k in range(8): g.rc(0, sh+10+k*52, CW, sh+32+k*52, tr)
    if w == 'hoodie':
        g.rc(x-62, sh+150, x+62, sh+230, mix(tp,-.18), r=24); g.blob([(x-86,sh-40),(x,sh+44),(x+86,sh-40),(x,sh+4)], mix(tp,-.28))
        for s in (-1,1): g.line([(x+s*24,sh+12),(x+s*28,sh+92)], 7, tr)
    if w in ('shirt','polo','uniform'):
        for k in range(6): g.el(x, sh+44+k*48, 5, 5, mix(tp,-.35))
        g.line([(x-14,sh+10),(x-14,B)], 3, mix(tp,-.18))
        if w != 'uniform': g.rc(x+30, sh+80, x+82, sh+140, mix(tp,-.12), r=8)
    if who == 'grandpa': g.line([(x-bw+20,sh-30),(x-bw+34,sh+90),(x-bw+30,sh+260)], 40, (245,238,214)); g.line([(x-bw+40,sh-30),(x-bw+54,sh+90),(x-bw+50,sh+260)], 7, tr)
    if w == 'uniform': g.poly([(x-14,sh-4),(x+14,sh-4),(x+22,sh+150),(x,sh+176),(x-22,sh+150)], tr); g.rc(0, sh+240, CW, B, tr)
    if w == 'jersey':
        g.poly([(0,sh+90),(CW,sh+20),(CW,sh+70),(0,sh+140)], tr); g.rc(x-bw-40, sh-60, x-bw+18, B, mix(tp,-.3))
    if w == 'chef':
        for s in (-1,1):
            for k in range(4): g.el(x+s*32, sh+36+k*46, 8, 8, tr)
        g.rc(x-bw+14, sh+150, x+bw-14, B, tr, r=20); g.rc(x-46, sh+196, x+46, sh+262, mix(tr,-.2), r=12)
    if w == 'blazer':
        g.poly([(x-46,sh-50),(x+46,sh-50),(x,sh+150)], (255,255,255)); g.line([(x-52,sh-44),(x,sh+150),(x,B)], 8, mix(tp,-.4)); g.line([(x+52,sh-44),(x,sh+150)], 8, mix(tp,-.4)); g.el(x+48, sh+70, 11, 11, (255,213,79))
    if w == 'kurta':
        g.blob([(x-50,sh-46),(x,sh+110),(x+50,sh-46)], mix(tr,-.05)); 
        for k in range(5):
            for j in range(-3,4): g.el(x+j*46+(k%2)*23, sh+150+k*48, 7, 7, tr)
    if w == 'saree':
        g.poly([(x-bw-30,sh-50),(x-10,sh-50),(x+bw+40,sh+250),(x+bw+40,B),(x-bw-40,B)], mix(tp,-.1) if who!='grandma' else (255,252,240))
        g.line([(x-8,sh-50),(x+bw+40,sh+246)], 24, tr); g.line([(x-34,sh-40),(x+bw+20,sh+290)], 6, tr)
        for k in range(5): g.line([(x-bw+k*36,sh+60),(x-bw+30+k*36,B)], 4, mix(tp,-.22))
    g.c.restore(); g.c.drawPath(cp, g.paint(mix(tp,-.45), w=4))
    # neck
    g.rc(x-36, y+fh-34, x+36, sh+2, dk, r=26)
    if w in ('shirt','polo','uniform','chef'):
        for s in (-1,1): g.poly([(x+s*4,sh+14),(x+s*52,sh-46),(x+s*76,sh-14),(x+s*36,sh+36)], mix(tp,.35) if w!='chef' else tr)
    if 'whistle' in X: g.line([(x-40,sh-36),(x,sh+80),(x+40,sh-36)], 6, (229,57,53)); g.el(x, sh+94, 20, 16, (224,224,224)); g.el(x+4, sh+94, 7, 7, (90,90,90))
    if who in ('jasmine','grandma'): g.line([(x-36,sh-26),(x,sh+14),(x+36,sh-26)], 8, (255,202,40), smooth=True); g.el(x, sh+18, 11, 11, (229,57,53))
    # ---- arms
    (la, le), (ra, re) = POSES.get(pose, POSES['down']); wob = 14 * math.sin(t * 11) if pose == 'wave' else (5 * math.sin(t * 8) if pose in ('up','point','idea') else 0)
    def arm(sx, sy, a, e, s):
        a1 = math.radians(a); ex, ey = sx + 108*math.sin(a1), sy + 108*math.cos(a1); a2 = math.radians(a + e); hx, hy = ex + 100*math.sin(a2), ey + 100*math.cos(a2)
        lng = w in ('hoodie','blazer','chef','kurta'); 
        g.line([(sx,sy),(ex,ey),(hx,hy)], 48, mix(tp,-.45) if lng else mix(sk,-.4)); g.line([(ex,ey),(hx,hy)], 41, tp if lng else sk)
        g.line([(sx,sy),(ex,ey)] if lng else [(sx,sy),(sx+(ex-sx)*.72,sy+(ey-sy)*.72)], 56, mix(tp,-.45)); g.line([(sx,sy),(ex,ey)] if lng else [(sx,sy),(sx+(ex-sx)*.72,sy+(ey-sy)*.72)], 49, mix(tp,-.06))
        if fem and who != 'hijab': g.line([(hx-(hx-ex)*.16-14*math.cos(a2),hy-(hy-ey)*.16+14*math.sin(a2)),(hx-(hx-ex)*.16+14*math.cos(a2),hy-(hy-ey)*.16-14*math.sin(a2))], 9, (255,202,40))
        g.el(hx, hy, 29, 29, mix(sk,-.4)); g.el(hx, hy, 26, 26, sk)
        if pose in ('point','idea') and s > 0: b = a2 if pose == 'point' else math.pi; q = (hx + 50*math.sin(b), hy + 50*math.cos(b)); g.line([(hx,hy),q], 20, mix(sk,-.4)); g.line([(hx,hy),q], 15, sk)
        elif pose in ('up','wave') and (s > 0 or pose == 'up'):
            for k in (-1.05,-.45,.1,.6): q = (hx + 40*math.sin(a2+k), hy + 40*math.cos(a2+k)); g.line([(hx,hy),q], 16, mix(sk,-.4)); 
            for k in (-1.05,-.45,.1,.6): q = (hx + 40*math.sin(a2+k), hy + 40*math.cos(a2+k)); g.line([(hx,hy),q], 11, sk)
    arm(x-bw+2, sh+24, la - (wob if pose == 'up' else 0), le, -1)
    if pose != 'head': arm(x+bw-2, sh+24, ra + wob, re, 1)
    # ---- head
    g.c.save(); g.c.rotate(tilt, x, sh)
    if st != 'hijab':
        for s in (-1,1): g.el(x+s*(fw+4), y+14, 21, 29, mix(sk,-.12)); g.el(x+s*(fw+6), y+14, 10, 16, mix(sk,-.3))
    face = [(x-fw,y-20),(x-fw*.72,y-fh*.84),(x,y-fh),(x+fw*.72,y-fh*.84),(x+fw,y-20),(x+fw*.9,y+fh*.5),(x+fw*.42,y+fh*.94),(x,y+fh),(x-fw*.42,y+fh*.94),(x-fw*.9,y+fh*.5)]
    fp = P(face, True); g.c.drawPath(fp, g.paint(mix(sk,.12), grad=((x-fw,y-fh),(x+fw,y+fh),mix(sk,-.12))))
    g.c.save(); g.c.clipPath(fp, skia.ClipOp.kIntersect, True)
    if 'stubble' in X: g.blob([(x-fw-10,y+20),(x-60,y+50),(x,y+44),(x+60,y+50),(x+fw+10,y+20),(x+fw,y+fh+20),(x-fw,y+fh+20)], BLK, a=60, blur=5)
    if 'beard' in X:
        g.blob([(x-fw-14,y-8),(x-fw+20,y+36),(x-46,y+38),(x,y+30),(x+46,y+38),(x+fw-20,y+36),(x+fw+14,y-8),(x+fw+10,y+fh+30),(x-fw-10,y+fh+30)], hc)
    g.c.restore(); g.c.drawPath(fp, g.paint(mix(sk,-.42), w=4))
    if 'beard' in X: g.blob([(x-fw*.86,y+fh*.52),(x-fw*.46,y+fh*1.02),(x,y+fh*1.2),(x+fw*.46,y+fh*1.02),(x+fw*.86,y+fh*.52),(x,y+fh*.86)], hc)
    if 'goatee' in X: g.blob([(x-24,y+fh-14),(x,y+fh-22),(x+24,y+fh-14),(x+14,y+fh+22),(x-14,y+fh+22)], BLK)
    # ---- face
    for s in (-1,1): g.el(x+s*fw*.64, y+44, 24, 16, (244,110,100), a=95, blur=6)
    if 'freckle' in X:
        for s in (-1,1):
            for q in ((-8,0),(6,6),(0,-9)): g.el(x+s*62+q[0], y+36+q[1], 3, 3, mix(sk,-.35))
    if 'wrinkle' in X or who == 'grandpa':
        for s in (-1,1): g.line([(x+s*(fw-26),y-22),(x+s*(fw-12),y-28)], 3, dk); g.line([(x+s*(fw-26),y-12),(x+s*(fw-10),y-10)], 3, dk)
    blink = (t % 2.7) < .11; ey = y - 12; dx = fw*.42; rx, ry = {'shock': (32,40)}.get(expr, (27,33))
    gx = 5*math.sin(t*1.7) + (7 if expr == 'idea' else 0); gy = {'sad': 7, 'idea': -9}.get(expr, 0)
    for s in (-1,1):
        ex = x + s*dx
        if blink: g.line([(ex-24,ey),(ex,ey+9),(ex+24,ey)], 7, BLK, smooth=True)
        else:
            g.el(ex, ey, rx+3, ry+3, mix(sk,-.5)); g.el(ex, ey, rx, ry, (255,255,255)); k = .8 if expr == 'shock' else 1
            g.el(ex+gx, ey+gy+2, 18*k, 21*k, (104,62,34)); g.el(ex+gx, ey+gy+2, 11*k, 13*k, (22,14,14)); g.el(ex+gx+6, ey+gy-6, 6, 6, (255,255,255)); g.el(ex+gx-6, ey+gy+9, 3, 3, (255,255,255))
            if expr in ('angry','sad','worried'):
                g.c.save(); g.c.clipPath(P([(ex+rx*1.1*math.cos(i*.4), ey+ry*1.1*math.sin(i*.4)) for i in range(16)], True), skia.ClipOp.kIntersect, True)
                iy, oy = (ey-8, ey-28) if expr == 'angry' else (ey-34, ey-14); g.poly([(ex-s*40,iy),(ex+s*40,oy),(ex+s*40,ey-60),(ex-s*40,ey-60)], dk); g.c.restore()
            if 'lash' in X or fem:
                for q in (0, 9): g.line([(ex+s*(rx-4),ey-14-q),(ex+s*(rx+12),ey-24-q*1.3)], 5, BLK)
        by = ey - ry - 20; iy, oy = {'worried': (-12,10), 'sad': (-12,12), 'angry': (17,-8), 'shock': (-14,-10)}.get(expr, (0,3))
        bc = hc if st in ('bald','bun') else (BLK if st != 'quiff' else hc)
        if st in ('bald','bun'): bc = (178,176,182)
        g.line([(ex-s*28,by+iy),(ex,by-6+(iy+oy)/2),(ex+s*28,by+oy)], 8 if fem else 13, bc, smooth=True)
    g.line([(x-12,y+34),(x-2,y+42),(x+13,y+34)], 6, mix(sk,-.38), smooth=True)
    if 'mush' in X: g.blob([(x-52,y+58),(x-24,y+44),(x,y+50),(x+24,y+44),(x+52,y+58),(x,y+62)], hc)
    my = y + (68 if 'mush' not in X else 78); op = abs(math.sin(t*12.5)) if talk else 0; MR = (122,24,36); lip = (190,50,70) if fem else mix(sk,-.5)
    if expr == 'shock': r_ = 25 + 8*op; g.el(x, my+6, 23, r_+3, lip); g.el(x, my+6, 19, r_-1, MR); g.el(x, my+20, 11, 8, (240,120,120))
    elif op > .18:
        h = 10 + 22*op; m = P([(x-38,my-4),(x,my+2),(x+38,my-4),(x+22,my+h),(x-22,my+h)], True); g.c.save(); g.c.clipPath(m, skia.ClipOp.kIntersect, True)
        g.rc(x-50,my-20,x+50,my+60,MR); g.rc(x-30,my-14,x+30,my+7,(255,255,255),r=5); g.el(x,my+h+2,18,11,(240,120,120)); g.c.restore(); g.c.drawPath(m, g.paint(lip, w=5))
    elif expr in ('sad','worried'): g.line([(x-30,my+16),(x-8,my+4),(x+12,my+6),(x+30,my+17)], 8, lip, smooth=True)
    elif expr == 'angry': g.line([(x-28,my+10),(x,my+4),(x+28,my+10)], 8, lip, smooth=True)
    else:
        m = P([(x-44,my-8),(x,my+2),(x+44,my-8),(x+26,my+26),(x-26,my+26)], True); g.c.drawPath(m, g.paint(MR)); g.c.save(); g.c.clipPath(m, skia.ClipOp.kIntersect, True); g.rc(x-46,my-16,x+46,my+11,(255,255,255)); g.c.restore(); g.c.drawPath(m, g.paint(lip, w=5))
    # ---- hair in front
    hi = mix(hc, .22)
    if st == 'curly':
        for k in range(11): a = math.radians(-196 + k*21.4); g.el(x+(fw+2)*math.cos(a), y-34+(fh-14)*math.sin(a), 38, 36, mix(hc,.04*(k%3)))
        for k in range(6): g.el(x-66+k*26, y-fh+14+(k%2)*10, 30, 26, mix(hc,.05*(k%2)))
        for k in range(4): g.line([(x-60+k*36,y-fh-14),(x-48+k*36,y-fh-22),(x-38+k*36,y-fh-12)], 4, hi, smooth=True)
    if st == 'bald':
        for s in (-1,1): g.blob([(x+s*(fw-8),y-66),(x+s*(fw+18),y-46),(x+s*(fw+22),y+4),(x+s*(fw-2),y+4)], hc)
        g.el(x-34, y-fh+26, 26, 9, (255,255,255), a=110, blur=3)
    if st in ('side','quiff'):
        up = 46 if st == 'quiff' else 16
        g.blob([(x-fw-10,y-8),(x-fw-8,y-70),(x-fw*.6,y-fh-up*.6),(x+10,y-fh-up),(x+fw*.8,y-fh-up*.3),(x+fw+10,y-60),(x+fw+8,y-8),(x+fw-10,y-52),(x+fw*.5,y-fh+34),(x-fw*.3,y-fh+46),(x-fw+14,y-50)], hc)
        for k in range(3): g.line([(x-46+k*34,y-fh+18),(x-20+k*34,y-fh-6-(12 if up>20 else 0)),(x+20+k*28,y-fh-2)], 5, hi, smooth=True)
    if st == 'spiky': g.poly([(x-fw-6,y-20),(x-fw-14,y-86),(x-fw+12,y-80),(x-74,y-fh-36),(x-44,y-fh-4),(x-16,y-fh-54),(x+14,y-fh-8),(x+48,y-fh-46),(x+64,y-fh+8),(x+fw+6,y-fh+6),(x+fw+2,y-60),(x+fw+6,y-20),(x+fw-16,y-58),(x+34,y-fh+48),(x+8,y-fh+32),(x-30,y-fh+52),(x-54,y-fh+34),(x-fw+16,y-56)], hc)
    if st == 'cap':
        g.blob([(x-fw-10,y-54),(x-fw*.8,y-fh-14),(x,y-fh-40),(x+fw*.8,y-fh-14),(x+fw+10,y-54),(x,y-72)], (229,57,53)); g.blob([(x-fw-4,y-60),(x,y-86),(x+fw+4,y-60),(x+fw+52,y-42),(x,y-54)], (183,28,28)); g.el(x, y-fh-38, 10, 7, (183,28,28)); g.el(x, y-fh+8, 24, 20, (255,255,255))
    if st == 'chef':
        for q in ((-58,0,48),(58,0,48),(0,-26,60)): g.el(x+q[0], y-fh-36+q[1], q[2], q[2], (226,226,232)); g.el(x+q[0]-3, y-fh-39+q[1], q[2]-4, q[2]-4, (255,255,255))
        g.rc(x-fw+14, y-fh-26, x+fw-14, y-fh+34, (244,244,248), r=10); g.rc(x-fw+14, y-fh+20, x+fw-14, y-fh+34, tr, r=5)
        for s in (-1,1): g.blob([(x+s*(fw-12),y-74),(x+s*(fw+8),y-60),(x+s*(fw+6),y-4),(x+s*(fw-8),y-30)], BLK)
    if st in ('bigcurl',):
        for k in range(8): g.el(x-fw+10+k*(2*fw-20)/7, y-fh+24-26*math.sin(k/7*math.pi), 32, 30, mix(hc,.05*(k%3)))
    if st in ('long','braid','bun','pigtail'):
        g.blob([(x-fw-8,y+6),(x-fw-10,y-60),(x-fw*.6,y-fh-14),(x,y-fh-24),(x+fw*.6,y-fh-14),(x+fw+10,y-60),(x+fw+8,y+6),(x+fw-12,y-46),(x+40,y-fh+30),(x+(22 if st=='long' else 0),y-fh+10),(x-40,y-fh+32),(x-fw+12,y-46)], hc)
        g.line([(x-60,y-fh+8),(x-30,y-fh-6),(x-4,y-fh-10)], 5, hi, smooth=True); g.line([(x+60,y-fh+8),(x+34,y-fh-6),(x+12,y-fh-10)], 5, hi, smooth=True)
    if st == 'hijab':
        ring = [(x-fw+2,y-10),(x-fw*.72,y-fh*.8),(x,y-fh+6),(x+fw*.72,y-fh*.8),(x+fw-2,y-10),(x+fw*.8,y+fh*.6),(x,y+fh+2),(x-fw*.8,y+fh*.6)]; g.c.drawPath(P(ring, True), g.paint(hc, w=36))
        g.blob([(x-fw+16,y+fh*.66),(x,y+fh+4),(x+fw-16,y+fh*.66),(x+fw+16,y+fh+70),(x+20,y+fh+124),(x-fw-10,y+fh+80)], hc); g.line([(x-70,y+fh+20),(x+10,y+fh+66),(x+80,y+fh+50)], 5, mix(hc,-.25), smooth=True); g.line([(x-60,y-fh+2),(x,y-fh-14),(x+60,y-fh+2)], 5, hi, smooth=True)
    if 'bindi' in X: g.el(x, y-62, 7, 9, (213,0,50))
    if who == 'grandma': g.line([(x-20,y-66),(x+20,y-66)], 6, (240,214,150))
    if 'ear' in X:
        for s in (-1,1): g.el(x+s*(fw+6), y+50, 11, 13, (255,202,40)); g.el(x+s*(fw+6), y+66, 7, 9, tr)
    if 'glasses' in X or 'glasses_thin' in X:
        thin = 'glasses_thin' in X; gc = (150,110,50) if thin else (40,40,60)
        for s in (-1,1): g.el(x+s*dx, ey+2, 41, 41, (200,230,255), a=40); g.el(x+s*dx, ey+2, 41, 41, gc, w=5 if thin else 9); g.line([(x+s*(dx+41),ey),(x+s*(fw+2),ey-4)], 5, gc)
        g.line([(x-dx+41,ey-2),(x,ey-9),(x+dx-41,ey-2)], 6, gc, smooth=True)
    if 'sweat' in props:
        q = (t*70) % 60; g.blob([(x+fw+22,y-80+q),(x+fw+34,y-52+q),(x+fw+22,y-40+q),(x+fw+10,y-52+q)], (90,190,250))
    g.c.restore()
    if pose == 'head': arm(x+bw-2, sh+24, 152, 66, 1)
    if 'bulb' in props:
        bx, by = x+fw+88, y-fh-18+6*math.sin(t*5); g.el(bx,by,62,62,(255,236,110),a=130,blur=16); g.el(bx,by,33,35,(255,214,40)); g.rc(bx-14,by+30,bx+14,by+52,(140,140,150),r=5)
    if 'sparkle' in props:
        for k, (sx, sy) in enumerate([(52,120),(470,90),(40,360),(480,340)]):
            r = 14 + 13*abs(math.sin(t*5+k)); g.poly([(sx,sy-r),(sx+r*.25,sy-r*.25),(sx+r,sy),(sx+r*.25,sy+r*.25),(sx,sy+r),(sx-r*.25,sy+r*.25),(sx-r,sy),(sx-r*.25,sy-r*.25)], (255,221,60))
    if 'cloud' in props:
        for q in ((-50,0,38),(0,-14,50),(52,2,36)): g.el(x+q[0], 52+q[1]+3*math.sin(t*3), q[2], q[2]*.72, (120,130,150))
        for k in range(5): yy = 82 + (t*160+k*31) % 60; g.line([(x-56+k*28,yy),(x-60+k*28,yy+14)], 4, (100,170,240))
    return g.img().resize((CW, CH), Image.LANCZOS)

# =================== places
W, H = 1080, 1920
def sky(g, a, b, h=1500): g.rc(0,0,W,h,a,grad=((0,0),(0,h),b))
def palm(g, x, y, h, s=1, lean=30):
    g.line([(x,y),(x+lean*.3,y-h*.5),(x+lean,y-h)], 24*s, (141,98,62), smooth=True)
    for k in range(9):
        a = math.radians(-200+k*27.5); L = 190*s; q = (x+lean+L*math.cos(a), y-h+L*.62*math.sin(a)+60*s); m = (x+lean+L*.55*math.cos(a), y-h+L*.7*math.sin(a)-20*s)
        g.blob([(x+lean,y-h),(m[0],m[1]-14*s),q,(m[0],m[1]+20*s)], (46,140+k%3*18,74))
    for d in (-16,8,24): g.el(x+lean+d*s, y-h+18*s, 15*s, 17*s, (120,170,60))
def cloud(g, x, y, s=1):
    for q in ((-70,8,46),(-20,-16,62),(44,-6,54),(90,14,36)): g.el(x+q[0]*s, y+q[1]*s, q[2]*s, q[2]*.8*s, (255,255,255), a=235)
def flags(g, y, cols, n=13, sag=60):
    f = lambda x: y+sag*math.sin(x/W*math.pi); g.line([(x,f(x)) for x in range(0,W+1,60)], 5, (110,80,60), smooth=True)
    for k in range(n): x = (k+.5)*W/n; g.poly([(x-30,f(x)),(x+30,f(x)),(x,f(x)+64)], cols[k%len(cols)])
CO = [(239,83,80),(255,202,40),(102,187,106),(66,165,245),(171,71,188),(255,138,61)]
def s_teashop(g):
    sky(g,(255,204,128),(255,243,214)); g.el(840,330,120,120,(255,241,170)); palm(g,70,1400,900,1.1,60); palm(g,1010,1400,760,1,-40)
    g.rc(110,640,970,1480,(141,85,52)); 
    for k in range(9): g.rc(110+k*96,760,114+k*96,1480,(116,68,40))
    g.poly([(40,680),(150,520),(930,520),(1040,680)],(214,84,60)); 
    for k in range(9): g.line([(70+k*118,676),(160+k*95,526)],5,(176,60,44))
    g.rc(170,800,910,1130,(74,44,30)); g.rc(170,950,910,966,(180,120,70)); 
    for k in range(7): x=220+k*104; g.rc(x-30,860,x+30,948,CO[k%6],r=12,a=235); g.rc(x-24,842,x+24,862,(230,230,230),r=5)
    for k in range(5): g.line([(260+k*140,690),(260+k*140,740)],4,(90,60,40)); g.blob([(240+k*140,740),(280+k*140,740),(290+k*140,830),(262+k*140,850),(236+k*140,830)],(255,213,60))
    g.rc(180,1040,320,1130,(192,192,200),r=16); g.el(250,1040,60,14,(225,225,232)); g.rc(0,1470,W,H,(222,184,135))
def s_backwater(g):
    sky(g,(100,196,246),(214,243,255)); g.el(200,300,80,80,(255,238,130)); cloud(g,720,300,1.2); cloud(g,360,470,.8)
    g.blob([(-60,900),(200,800),(500,850),(800,790),(1140,890),(1140,1000),(-60,1000)],(96,170,96))
    for x,h,l in ((60,420,30),(220,340,-20),(900,430,-40),(1030,360,20),(700,300,20)): palm(g,x,940,h,.7,l)
    g.rc(0,930,W,H,(54,160,190),grad=((0,930),(0,1500),(24,104,150)))
    for k in range(26): x=(k*211)%W; y=960+(k*67)%470; g.line([(x,y),(x+80,y)],5,(190,234,246),a=150)
    g.blob([(160,1090),(300,1160),(780,1160),(930,1080),(860,1230),(240,1230)],(104,64,38)); g.blob([(280,1130),(300,960),(520,890),(760,960),(790,1130)],(206,162,96)); 
    for k in range(7): g.line([(320+k*70,1125),(340+k*62,945-14*math.sin(k/6*3.14))],5,(166,122,66))
    g.rc(440,1010,620,1130,(90,56,36),r=20)
def s_temple(g):
    sky(g,(255,152,92),(255,224,160)); 
    for k,(w,y) in enumerate(((760,1080),(640,930),(520,790),(400,660))): 
        g.rc(540-w/2+50,y,540+w/2-50,1480 if k==0 else y+170,(250,236,206)); g.poly([(540-w/2-20,y+10),(540-w/2+70,y-80),(540+w/2-70,y-80),(540+w/2+20,y+10)],(188,74,48)); g.rc(540-w/2-20,y+4,540+w/2+20,y+20,(255,202,60))
    g.rc(530,520,550,590,(255,202,40)); g.el(540,520,20,26,(255,202,40)); g.rc(440,1160,640,1480,(110,60,36),r=6); g.rc(462,1185,618,1480,(60,34,24))
    for s in (-1,1):
        x=540+s*420; g.rc(x-9,1060,x+9,1480,(212,160,40))
        for k in range(6): g.el(x,1080+k*62,62-k*3,11,(236,186,60)); [g.el(x+q*(50-k*3),1068+k*62,6,11,(255,236,120)) for q in (-1,-.4,.4,1)]
        g.line([(x-s*30,1000),(x-s*30,1480)],10,(140,90,50)); g.blob([(x-s*30-110,860),(x-s*30-60,770),(x-s*30,740),(x-s*30+60,770),(x-s*30+110,860)],CO[0 if s<0 else 3])
        for q in range(9): g.el(x-s*30-108+q*27,868,9,13,(255,213,79))
    flags(g,300,[(255,140,0),(255,213,60)]); flags(g,410,[(240,80,60),(255,255,255)],11,50); g.rc(0,1470,W,H,(226,190,140))
def s_studio(g):
    g.rc(0,0,W,H,(120,144,220),grad=((0,0),(0,1500),(196,214,255))); g.blob([(230,560),(850,560),(870,1400),(960,1560),(120,1560),(210,1400)],(255,255,255)); g.rc(200,540,880,572,(90,90,110),r=14)
    for s in (-1,1):
        x=540+s*430; g.line([(x,800),(x,1480)],12,(50,50,66)); g.poly([(x-100,640+s*20),(x+100,640-s*20),(x+60,810),(x-60,810)],(44,44,60)); g.poly([(x-86,656+s*18),(x+86,656-s*18),(x+50,796),(x-50,796)],(255,248,210)); g.el(x,730,150,130,(255,248,200),a=90,blur=40)
    for k in range(4): x=110+k*70; g.rc(x,250+k%2*40,x+56,330+k%2*40,CO[k],r=6); g.rc(x+660,250+k%2*40,x+716,330+k%2*40,CO[k+2],r=6)
    g.rc(0,1470,W,H,(158,120,96))
def s_living(g):
    g.rc(0,0,W,H,(255,224,178),grad=((0,0),(0,1500),(255,243,224))); 
    for k in range(9): g.rc(k*120,0,k*120+60,1480,(255,214,160),a=90)
    g.rc(90,250,400,720,(141,110,99),r=10); g.rc(112,272,378,698,(144,214,250)); cloud(g,240,400,.6); palm(g,200,698,250,.6,20); g.rc(238,272,252,698,(141,110,99))
    for s,x in ((1,70),(-1,420)): g.blob([(x-30,230),(x+30,230),(x+20*s+16,500),(x-10,770),(x-46,770)],(77,182,172))
    for k,(x,y,w,h) in enumerate(((640,300,150,190),(820,280,180,130),(820,440,130,160),(660,520,130,120))): g.rc(x,y,x+w,y+h,(121,85,72),r=6); g.rc(x+14,y+14,x+w-14,y+h-14,mix(CO[k],.4)); g.el(x+w/2,y+h/2,24,28,CO[k])
    g.rc(80,1010,1000,1330,(239,108,90),r=70); g.rc(110,1180,970,1420,(229,90,74),r=40); g.rc(40,1110,170,1440,(211,76,62),r=46); g.rc(910,1110,1040,1440,(211,76,62),r=46); g.rc(230,1080,390,1220,(255,213,79),r=26); g.rc(700,1080,860,1220,(77,182,172),r=26)
    g.line([(1000,760),(1000,1440)],12,(100,80,70)); g.poly([(910,790),(1070,790),(1040,660),(940,660)],(255,236,150)); g.rc(0,1430,W,H,(188,134,94)); g.el(540,1640,480,110,(120,144,206))
def s_class(g):
    g.rc(0,0,W,H,(178,223,219),grad=((0,0),(0,1500),(232,245,233))); g.rc(120,520,960,1010,(121,85,60),r=12); g.rc(144,544,936,986,(38,94,76)); 
    g.el(330,760,60,60,(255,213,79),w=6); 
    for r_,q in ((100,.4),(150,2.4),(200,4.5)): g.el(330,760,r_,r_*.72,(230,240,235),w=3,a=190); g.el(330+r_*math.cos(q),760+r_*.72*math.sin(q),15,15,CO[int(q)])
    g.line([(620,860),(700,680),(780,860),(620,860)],6,(240,240,235)); g.line([(820,640),(900,640)],6,(255,202,140)); g.line([(820,690),(880,690)],6,(240,240,235)); g.rc(200,1000,880,1022,(160,115,80))
    flags(g,240,CO,11,40); 
    for x in (30,960): g.rc(x,560,x+90,900,(141,110,99)); g.rc(x+10,572,x+80,888,(150,220,250))
    for x in (60,400,740): g.rc(x,1210,x+280,1246,(200,140,90),r=8); g.rc(x+20,1246,x+44,1460,(150,100,64)); g.rc(x+236,1246,x+260,1460,(150,100,64)); g.rc(x+90,1180,x+190,1210,CO[x%6],r=4)
    g.rc(0,1450,W,H,(206,168,128))
def s_market(g):
    sky(g,(130,210,240),(236,250,250)); cloud(g,220,250); cloud(g,860,330,.8)
    for i,x in enumerate((-120,370,860)):
        c=CO[(i*2+1)%6]; g.rc(x+20,640,x+440,1480,mix(c,.55)); g.rc(x+10,1100,x+450,1480,(170,112,70))
        for k in range(8): g.poly([(x-10+k*60,760),(x+30+k*50,560),(x+80+k*50,560),(x+50+k*60,760)],c if k%2 else (255,255,255)); g.el(x+20+k*60,760,30,24,c if k%2 else (255,255,255))
        for k in range(7):
            for j in range(3): g.el(x+50+k*58+(j%2)*18,1094-j*38,29,29,[(255,152,0),(229,57,53),(124,179,66)][(i+j//2)%3]); g.el(x+42+k*58+(j%2)*18,1084-j*38,8,8,(255,255,255),a=120)
        for k in range(4): g.line([(x+90+k*90,790),(x+90+k*90,840)],4,(100,80,60)); g.blob([(x+70+k*90,838),(x+110+k*90,838),(x+116+k*90,910),(x+90+k*90,930),(x+64+k*90,910)],(255,214,60))
    g.rc(0,1470,W,H,(200,190,180))
def s_beach(g):
    sky(g,(255,138,101),(255,224,178),1000); g.el(560,820,150,150,(255,245,180)); g.el(560,820,230,230,(255,240,170),a=80,blur=40); g.rc(0,840,W,1200,(38,166,190),grad=((0,840),(0,1200),(128,222,234)))
    for k in range(14): g.line([(480+(k*37)%160-k*8,860+k*22),(560+(k*37)%160+k*6,860+k*22)],6,(255,243,200),a=200)
    g.blob([(-40,1190),(260,1150),(560,1200),(860,1150),(1140,1190),(1140,1960),(-40,1960)],(255,224,160)); g.line([(-20,1190),(260,1152),(560,1200),(860,1152),(1110,1190)],14,(255,255,255),smooth=True)
    palm(g,40,1420,900,1.2,90); palm(g,1040,1400,700,1,-70); g.blob([(170,930),(330,960),(500,920),(450,990),(220,990)],(120,70,50)); g.poly([(320,950),(320,720),(450,900)],(255,255,255))
    g.line([(860,1420),(820,980)],12,(240,240,240)); g.blob([(620,1060),(700,930),(830,890),(950,940),(1010,1070)],(229,57,53)); g.blob([(740,1040),(780,920),(830,890),(870,930),(890,1050)],(255,255,255))
def s_kitchen(g):
    g.rc(0,0,W,H,(200,230,201),grad=((0,0),(0,1500),(241,248,233))); 
    for r_ in range(6):
        for k in range(12): g.rc(k*92-40+(r_%2)*46,820+r_*62,k*92+46+(r_%2)*46,876+r_*62,(255,255,255) if (k+r_)%3 else (129,199,170),r=6)
    for x in (40,360,740): g.rc(x,460,x+290,780,(255,167,96),r=12); g.rc(x+16,476,x+140,764,(255,190,130),r=8); g.rc(x+150,476,x+274,764,(255,190,130),r=8); g.el(x+128,620,8,8,(120,80,50)); g.el(x+162,620,8,8,(120,80,50))
    for k in range(6): g.line([(130+k*160,300),(130+k*160,350)],5,(120,120,120)); g.el(130+k*160,390,46,40,(176,184,190) if k%2 else (208,130,80)); 
    g.line([(60,300),(1020,300)],10,(120,90,70)); g.rc(0,1190,W,1240,(240,240,240)); g.rc(0,1240,W,1500,(141,170,150)); g.rc(120,1100,330,1190,(176,190,197),r=18); g.el(225,1100,100,16,(220,226,230)); g.rc(740,1080,800,1190,(255,112,67),r=10); g.rc(820,1050,880,1190,(255,213,79),r=10); g.rc(900,1090,960,1190,(66,165,245),r=10)
    g.rc(0,1470,W,H,(214,180,150))
def s_ground(g):
    sky(g,(64,170,240),(205,238,255)); g.el(900,260,90,90,(255,238,130)); cloud(g,300,310,1.2); 
    g.blob([(-60,900),(160,760),(420,830),(700,740),(1140,860),(1140,1000),(-60,1000)],(72,150,100)); 
    for x,h in ((40,460),(180,360),(960,460),(1050,340)): palm(g,x,960,h,.75,20 if x<500 else -30)
    g.rc(0,950,W,H,(124,190,90),grad=((0,950),(0,1500),(84,160,70)))
    for k in range(5): g.rc(0,980+k*100,W,1030+k*100,(140,204,100),a=120)
    g.line([(250,1220),(250,900),(830,900),(830,1220)],16,(255,255,255)); 
    for k in range(12): g.line([(270+k*48,908),(270+k*48,1210)],2,(255,255,255),a=170)
    for k in range(6): g.line([(256,940+k*48),(824,940+k*48)],2,(255,255,255),a=170)
    for x,c in ((110,0),(970,3)): g.line([(x,760),(x,1240)],8,(230,230,230)); g.poly([(x,760),(x+110*(1 if x<500 else -1),800),(x,840)],CO[c])
def s_busstop(g):
    sky(g,(255,213,150),(224,242,241)); cloud(g,300,270); 
    for x,h,c in ((-20,620,(144,202,249)),(150,480,(255,204,188)),(330,700,(197,225,165)),(740,560,(255,224,130)),(900,720,(206,147,216))):
        g.rc(x,1300-h,x+200,1300,c)
        for r_ in range(h//110):
            for k in range(3): g.rc(x+22+k*60,1330-h+r_*100,x+58+k*60,1380-h+r_*100,(255,255,255),a=200,r=4)
    g.rc(60,560,1020,620,(0,121,107),r=14); g.rc(90,620,114,1420,(96,125,139)); g.rc(966,620,990,1420,(96,125,139)); g.rc(130,640,950,1180,(178,223,219),a=130); g.rc(180,1210,900,1250,(141,85,52),r=8)
    g.rc(560,860,1080,1330,(229,57,53),r=40); g.rc(560,1090,1080,1130,(255,213,79)); 
    for k in range(4): g.rc(590+k*124,910,694+k*124,1050,(187,222,251),r=12)
    for x in (680,980): g.el(x,1330,62,62,(40,40,44)); g.el(x,1330,28,28,(200,200,205))
    g.rc(0,1390,W,H,(120,124,134)); g.rc(0,1390,W,1412,(255,255,255)); [g.rc(k*200+40,1660,k*200+150,1682,(255,235,130)) for k in range(6)]
def s_boutique(g):
    g.rc(0,0,W,H,(244,180,200),grad=((0,0),(0,1500),(255,236,240))); g.rc(60,470,1020,486,(130,90,70)); g.rc(60,880,1020,896,(130,90,70))
    for r_,y in ((0,486),(1,896)):
        for k in range(9): x=90+k*104; c=CO[(k+r_*2)%6]; g.poly([(x+10,y+34),(x+80,y+34),(x+96,y+320),(x-6,y+320)],c); g.line([(x+45,y),(x+45,y+34)],4,(110,110,110)); g.rc(x-4,y+286,x+94,y+304,(255,221,110)); g.line([(x+30,y+40),(x+22,y+318)],4,mix(c,-.2)); g.line([(x+60,y+40),(x+66,y+318)],4,mix(c,-.2))
    for k in range(4): x=170+k*250; g.line([(x,0),(x,170)],4,(120,90,80)); g.el(x,200,46,40,(255,241,180)); g.el(x,200,90,80,(255,241,170),a=80,blur=26)
    g.rc(0,1450,W,H,(216,170,140))
SC = dict(teashop=s_teashop, backwater=s_backwater, temple=s_temple, studio=s_studio, living=s_living, classroom=s_class, market=s_market, beach=s_beach, kitchen=s_kitchen, ground=s_ground, busstop=s_busstop, boutique=s_boutique)
WALL = dict(teashop=(0,121,107), backwater=(141,85,52), temple=(173,60,40), studio=(69,80,140), living=(121,85,72), classroom=(46,110,150), market=(104,140,60), beach=(38,150,170), kitchen=(230,120,80), ground=(60,110,60), busstop=(70,90,110), boutique=(160,50,100))
def scene(name, bright=True):
    g = G(W, H); SC[name](g); im = g.img().convert('RGB')
    if bright: return im
    a = np.asarray(im).astype('float32'); l = a.mean(2, keepdims=True); a = (l*.4 + a*.6) * np.array([.62,.68,.86]) + np.array([4,8,22])   # rainy, dull 'problem' light
    g = G(W, H); r = random.Random(3)
    for _ in range(110): x, y = r.randint(0,W), r.randint(0,1450); g.line([(x,y),(x-10,y+46)], 3, (210,225,245), a=80)
    im = Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGBA')
    if name not in ('living','classroom','kitchen','boutique','studio'): im.alpha_composite(g.img())
    return im.convert('RGB')
def counter(name):
    c = WALL[name]; g = G(W, 520); g.rc(0,20,W,520,c,grad=((0,20),(0,520),mix(c,-.35))); g.rc(-10,0,W+10,48,mix(c,.35),r=10)
    for k in range(5): x=108+k*216; g.poly([(x,120),(x+80,220),(x,320),(x-80,220)], mix(c,.14)); g.poly([(x,165),(x+44,220),(x,275),(x-44,220)], mix(c,-.12))
    return g.img()
if __name__ == '__main__':
    import sys
    S = Image.new('RGB', (290*7, 400*2+4), (240,240,240)); E = ['happy','shock','worried','angry','idea','sad','happy']; Q = ['wave','head','hips','point','idea','down','up']
    for i, n in enumerate(CAST): im = person(n, E[i%7], Q[(i+i//7)%7], 1+i*.3, i%3==0, ('sweat',) if i%7==2 else ()).resize((290,400)); S.paste(im, (i%7*290, i//7*402), im)
    S.save(sys.argv[1] + '/cast.png'); S = Image.new('RGB', (270*6, 480*2)) 
    for i, n in enumerate(SC): S.paste(scene(n, i%4!=3).resize((270,480)), (i%6*270, i//6*480))
    S.save(sys.argv[1] + '/scenes.png')
