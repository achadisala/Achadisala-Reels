"""10-second before/after ad (flex, 3D LED board, LED scrolling board): problem hook -> board reveal -> CTA.
Hook text is on the first frame (that frame is the cover). Exactly 10 s unless the voice-over needs more.
Usage: make_10s_spec.py topic.json spec.json [vo.json]
topic keys: title, hook[2], b_punch[2] (or punch), chips[3], reveal ('flex' | '3d' | 'scroll'), board, marquee.
vo.json: {"clips":[{"url","dur"} x3]}: a scene only grows if its line would not fit."""
import json, sys
t = json.load(open(sys.argv[1], encoding='utf-8'))
L = lambda **k: k
CY = 1120
def ch(who, x, expr, pose, talk=(0, 0), props=(), **k): return L(type='char', who=who, expr=expr, pose=pose, x=x, y=CY, at=0, anim='none', talk_from=talk[0], talk_to=talk[1], props=list(props), **k)
def bubble(lines, tail, at, y=560): return L(type='bubble', lines=lines, tail=tail, y=y, at=at, anim='pop')
def say(text, y, at, color='white', size=96, anim='pop', pill=None): return L(text=text, size=size, color=color, y=y, at=at, anim=anim, **({'pill': pill, 'shadow': False} if pill else {}))
rv = t.get('reveal', 'flex')
# own backgrounds, different from the regular reels (night_shop / campus / glow_shop / pop)
reveal_bg = 'print' if rv == 'flex' else 'glow_shop'
if rv == 'scroll':
    board = [L(type='marquee', text=t.get('marquee', 'സ്വാഗതം'), w=860, h=170, y=570, at=0, anim='none')]
else:
    board = [L(text=t.get('board', 'അച്ചടിശാല'), size=96, color='red' if rv in ('3d', 'flex') else 'gold', y=570, at=0, anim='pop' if rv == '3d' else 'none', shadow=rv not in ('3d', 'flex'))]
punch = t.get('b_punch', t['punch'])
spec = {'title': t['title'], 'scenes': [
  {'bg': 'rain', 'dur': 2.8, 'fade': False, 'elements': [dict(ch('man', 290, 'shock', 'head', (0.3, 2.6), ('sweat',)), at=-0.3),
      say(t['hook'][0], 300, 0, 'dark', 84, 'none', 'gold'), say(t['hook'][1], 1640, 0, 'gold', 120, 'none')]},
  {'bg': reveal_bg, 'dur': 3.8, 'elements': board + [ch('man', 20, 'happy', 'up', (0, 0), ('sparkle',)), ch('woman', 560, 'idea', 'idea', (0.2, 3.6), ('bulb',), slide=600),
      bubble([punch[0]], 0.75, 0.2, 300), say(punch[1], 1600, 0.9, 'red', 86, 'pop', 'gold')] +
      [L(text=c, size=54, color='red', pill='outline', shadow=False, y=1730, x=30 + 345*i, at=1.4 + 0.2*i, anim='up') for i, c in enumerate(t['chips'][:3])]},
  {'bg': 'burst', 'dur': 3.4, 'fade': False, 'elements': [L(type='logo', w=520, y=360, at=0, anim='pop'),
      L(type='box', title='അച്ചടിശാല', sub='പാരിപ്പള്ളി, കൊല്ലം', w=960, h=400, y=880, at=0.2, anim='pop'),
      say('Follow ചെയ്താൽ 5% OFF', 1290, 0.6, 'white', 88), say('WhatsApp 94464 45151', 1480, 1.0, 'dark', 76, 'pop', 'gold')]}]}
if len(sys.argv) > 3:
    vo = json.load(open(sys.argv[3], encoding='utf-8'))['clips']
    for sc, c in zip(spec['scenes'], vo):
        sc['dur'] = round(max(sc['dur'], float(c['dur']) + 0.4), 2)
    # give the time back from the middle scene, if its line still fits, to stay at 10 s
    extra = sum(sc['dur'] for sc in spec['scenes']) - 10.0
    if extra > 0 and len(vo) > 1:
        sc = spec['scenes'][1]; sc['dur'] = round(max(float(vo[1]['dur']) + 0.4, sc['dur'] - extra), 2)
json.dump(spec, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
