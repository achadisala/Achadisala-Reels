"""Colourful 2D cartoon reel (v2, after the shop-counter style under-performed): night study room -> sunny Achadisala front -> bright CTA.
Short (~18-22 s), no counter, big hook text from the first frame (that frame is the cover).
Usage: make_color_spec.py topic.json spec.json [vo.json]
topic keys: hook[2], problem[2], punch[2], chips[3]. vo.json: {"clips":[{"url","dur"} x4]} stretches scenes 1-4 to fit."""
import json, sys
t = json.load(open(sys.argv[1], encoding='utf-8'))
L = lambda **k: k
CY = 1120
def ch(who, x, expr, pose, talk=(0, 0), props=(), **k): return L(type='char', who=who, expr=expr, pose=pose, x=x, y=CY, at=0, anim='none', talk_from=talk[0], talk_to=talk[1], props=list(props), **k)
def bubble(lines, tail, at, y=560): return L(type='bubble', lines=lines, tail=tail, y=y, at=at, anim='pop')
def say(text, y, at, color='white', size=96, anim='pop', pill=None): return L(text=text, size=size, color=color, y=y, at=at, anim=anim, **({'pill': pill, 'shadow': False} if pill else {}))
spec = {'title': t['title'], 'scenes': [
  {'bg': 'room', 'dur': 4.0, 'fade': False, 'elements': [dict(ch('man', 290, 'shock', 'head', (0.6, 3.9), ('sweat',)), at=-0.3),
      say(t['hook'][0], 300, 0, 'dark', 84, 'none', 'gold'), say(t['hook'][1], 1640, 0, 'gold', 120, 'none')]},
  {'bg': 'room', 'dur': 4.4, 'elements': [ch('man', 290, 'sad', 'down', (0.3, 3.8), ('cloud',)),
      bubble([t['problem'][0]], 0.5, 0.2, 330), say(t['problem'][1], 1640, 1.6, 'gold', 110)]},
  {'bg': 'campus', 'dur': 4.8, 'elements': [ch('man', 20, 'happy', 'up', (0, 0), ('sparkle',)), ch('woman', 560, 'idea', 'idea', (0.3, 4.2), ('bulb',), slide=600),
      L(text='അച്ചടിശാല', size=96, color='gold', y=570, at=0, anim='none'),
      bubble([t['punch'][0]], 0.75, 0.3, 300), say(t['punch'][1], 1600, 1.4, 'red', 86, 'pop', 'gold')] +
      [L(text=c, size=54, color='red', pill='outline', shadow=False, y=1730 + 0*i, x=30 + 345*i, at=2.2 + 0.3*i, anim='up') for i, c in enumerate(t['chips'][:3])]},
  {'bg': 'pop', 'dur': 5.0, 'fade': False, 'elements': [L(type='logo', w=560, y=380, at=0, anim='pop'),
      L(type='box', title='അച്ചടിശാല', sub='പാരിപ്പള്ളി, കൊല്ലം', w=960, h=400, y=900, at=0.3, anim='pop'),
      say('Follow ചെയ്താൽ 5% OFF', 1290, 1.0, 'white', 88), say('WhatsApp 94464 45151', 1480, 1.6, 'dark', 76, 'pop', 'gold')]}]}
# optional per-topic locations and minimum scene lengths (e.g. to keep a reel inside a 25-40 s window)
for sc, b in zip(spec['scenes'], t.get('bgs', [])): sc['bg'] = b
for sc, m in zip(spec['scenes'], t.get('min_durs', [])): sc['dur'] = max(sc['dur'], m)
if t.get('board') is not None:
    for e in spec['scenes'][2]['elements']:
        if e.get('text') == 'അച്ചടിശാല': e['text'] = t['board'] or ' '
if len(sys.argv) > 3:
    vo = json.load(open(sys.argv[3], encoding='utf-8'))['clips']
    for sc, c in zip(spec['scenes'], vo):
        sc['dur'] = round(max(sc['dur'], float(c['dur']) + 0.7), 2)
json.dump(spec, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
