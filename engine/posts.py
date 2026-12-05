"""Render a 4:5 image post or carousel from a topic JSON.
Usage: posts.py post topic.json out.jpg | posts.py carousel topic.json outdir"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel
W, H = 1080, 1350
reel.W, reel.H = W, H
from PIL import Image

def compose(bg, els):
    fr = reel.bg(bg).convert('RGBA')
    for e in els:
        im = reel.element(e)
        fr.alpha_composite(im, ((W - im.width) // 2, int(e['y'] - im.height // 2)))
    return fr.convert('RGB')

def footer(y0=1080):
    return [dict(type='box', title='അച്ചടിശാല', sub='പാരിപ്പള്ളി', w=860, h=330, size=120, y=y0),
            dict(text='Follow ചെയ്താൽ 5% OFF  •  94464 45151', size=50, color='red', y=y0 + 215)]

def post(t, out):
    els = [dict(type='logo', w=420, y=95),
           dict(text=t['hook'][0], size=70, color='dark', y=255),
           dict(text=t['hook'][1], size=88, color='red', y=370),
           dict(text=t['punch'][1] + ' ' + t['punch'][2], size=76, color='red', y=500)]
    els += [dict(text=c, size=50, color='red', pill='outline', shadow=False, y=630 + 115 * i) for i, c in enumerate(t['chips'][:3])]
    els += [dict(type='box', title='അച്ചടിശാല', sub='പാരിപ്പള്ളി', w=860, h=310, size=100, y=1060),
            dict(text='Follow ചെയ്താൽ 5% OFF  •  94464 45151', size=48, color='red', y=1270)]
    compose('cream', els).save(out, quality=92)

def carousel(t, outdir):
    os.makedirs(outdir, exist_ok=True)
    slides = [
        ('red', [dict(type='logo', w=420, alpha=0.6, y=160), dict(text=t['hook'][0], size=84, color='white', y=560),
                 dict(text=t['hook'][1], size=96, color='gold', y=720), dict(text='സ്വൈപ്പ് ചെയ്യൂ  >>', size=52, color='white', y=1180)]),
        ('cream', [dict(text=t['problem'][0], size=70, color='dark', y=400), dict(text=t['problem'][1], size=76, color='red', y=520),
                   dict(text=t['problem'][2], size=70, color='dark', y=780), dict(text=t['problem'][3], size=100, color='red', y=920)]),
        ('red', [dict(text=t['punch'][0], size=96, color='white', y=420), dict(text=t['punch'][1], size=130, color='gold', y=610),
                 dict(text=t['punch'][2], size=120, color='white', y=790), dict(text=t['punch'][3], size=52, color='white', y=1030)]),
        ('cream', [dict(text=t['cta_title'], size=100, color='red', y=260), dict(text=t['cta_sub'], size=62, color='dark', y=400)] +
                  [dict(text=c, size=60, color='red', pill='outline', shadow=False, y=600 + 160 * i) for i, c in enumerate(t['chips'][:3])]),
        ('cream', [dict(type='logo', w=760, y=260),
                   dict(type='box', title='അച്ചടിശാല', sub='പാരിപ്പള്ളി', w=900, h=400, y=700),
                   dict(text='Follow ചെയ്താൽ 5% OFF', size=80, color='red', y=1030),
                   dict(text='94464 45151', size=76, color='dark', pill='gold', shadow=False, y=1200)]),
    ]
    for i, (bg, els) in enumerate(slides, 1):
        compose(bg, els).save(os.path.join(outdir, f'slide{i}.jpg'), quality=92)

if __name__ == '__main__':
    mode, topic, out = sys.argv[1:4]
    t = json.load(open(topic, encoding='utf-8'))
    (post if mode == 'post' else carousel)(t, out)
