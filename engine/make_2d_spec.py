"""Build a 2D cartoon reel spec (shop-owner Chettan and Chechi at the shop counter) from a topic JSON, then the CTA.
Usage: make_2d_spec.py topic.json spec.json [vo.json]
vo.json (optional): {"clips": [{"url": ..., "dur": seconds}, x5]} -- one voice-over clip per scene;
each scene is stretched so its clip fits (0.3 s lead-in, 0.4 s tail)."""
import json, sys
t = json.load(open(sys.argv[1], encoding='utf-8'))
L = lambda **k: k
CY = 1050                       # character centre y
def man(x, expr, pose, talk=(0, 0), props=(), **k): return L(type='char', who='man', expr=expr, pose=pose, x=x, y=CY, at=0, anim='none', talk_from=talk[0], talk_to=talk[1], props=list(props), **k)
def woman(x, expr, pose, talk=(0, 0), props=(), **k): return L(type='char', who='woman', expr=expr, pose=pose, x=x, y=CY, at=0, anim='none', talk_from=talk[0], talk_to=talk[1], props=list(props), **k)
counter = L(type='counter', y=1610, at=0, anim='none')
def bubble(lines, tail, at): return L(type='bubble', lines=lines, tail=tail, y=380, at=at, anim='pop')
def say(text, y, at, color='white', size=80, anim='up'): return L(text=text, size=size, color=color, y=y, at=at, anim=anim)
# Each topic gets its own look so 2D Reels never share one preview: problem/solution backgrounds picked from the topic name
import zlib
_LOOKS = [('room', 'home'), ('street_dark', 'street_glow'), ('inside_dim', 'inside_lit'), ('night_shop', 'glow_shop'),
          ('studio_dull', 'studio_lit'), ('build_dull', 'build_done'), ('play_dull', 'play_lit'), ('campus', 'shop'),
          ('pop_blue', 'pop_green'), ('pop_violet', 'pop_teal')]
_h = zlib.crc32((t.get('slug') or sys.argv[1]).encode())
BG_A, BG_B = t.get('bg_2d') or _LOOKS[_h % len(_LOOKS)]
spec = {'title': t['title'], 'scenes': [
  {'bg': BG_A, 'dur': 4.2, 'elements': [man(290, 'worried', 'head', (0.2, 2.2), ('sweat',)), counter,
      bubble([t['hook'][0]], 0.5, 0.0), say(t['hook'][1], 1600, 0.0, 'gold', 104, 'none')]},
  {'bg': BG_A, 'dur': 5.0, 'elements': [man(290, 'sad', 'down', (0.3, 2.6), ('cloud',)), counter,
      bubble(t['problem'][:2], 0.5, 0.3), say(t['problem'][2], 1530, 2.0, 'white', 70), say(t['problem'][3], 1680, 2.8, 'gold', 90, 'pop')]},
  {'bg': BG_B, 'dur': 5.0, 'elements': [man(20, 'shock', 'down'), woman(560, 'idea', 'idea', (0.8, 3.0), ('bulb',), slide=600), counter,
      bubble([t['punch'][0]], 0.75, 0.8), say(t['punch'][1] + ' ' + t['punch'][2], 1550, 1.8, 'gold', 100, 'pop'), say(t['punch'][3], 1720, 3.0, 'white', 52)]},
  {'bg': BG_B, 'dur': 3.6, 'elements': [man(20, 'happy', 'up', (0.3, 2.0), ('sparkle',)), woman(560, 'happy', 'wave', (0, 0), ('sparkle',)), counter,
      bubble(['നേരെ അച്ചടിശാലയിലേക്ക്!'], 0.3, 0.3), say('Follow ചെയ്താൽ 5% OFF', 1610, 1.0, 'gold', 84, 'pop')]},
  {'bg': 'cream', 'dur': 9.0, 'fade': False, 'elements': [L(text=t['cta_title'], size=104, color='red', y=220, at=0.1, anim='pop'),
      L(text=t['cta_sub'], size=62, color='dark', y=350, at=0.6)] +
      [L(text=c, size=58, color='red', pill='outline', shadow=False, y=520 + 145 * i, at=1.1 + 0.3 * i) for i, c in enumerate(t['chips'][:3])] +
      [L(type='box', title='അച്ചടിശാല', sub='പാരിപ്പള്ളി', w=990, h=430, y=1150, at=2.4, anim='pop'),
       L(text='Follow ചെയ്താൽ 5% OFF', size=80, color='red', y=1500, at=3.4, anim='pop'),
       L(text='94464 45151', size=76, color='dark', pill='gold', shadow=False, y=1720, at=4.2, anim='pop')]}]}
if len(sys.argv) > 3:
    vo = json.load(open(sys.argv[3], encoding='utf-8'))['clips']
    for sc, c in zip(spec['scenes'], vo):
        sc['dur'] = round(max(sc['dur'], float(c['dur']) + 0.7), 2)
json.dump(spec, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
