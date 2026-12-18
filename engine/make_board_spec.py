"""Before/after board reveal reel (flex, 3D LED board, LED scrolling board): dark dull shop at night -> board reveal -> bright CTA.
Hook text is on the first frame (that frame is the cover). ~18-20 s; "min_durs" stretches scenes (e.g. 25 s for the 8 AM slot).
Usage: make_board_spec.py topic.json spec.json [vo.json]
topic keys: title, hook[2], problem[2], punch[2], chips[3], reveal ('flex' | '3d' | 'scroll'), board (text on the new board),
            marquee (scrolling text, for reveal 'scroll'), min_durs[4]. vo.json: {"clips":[{"url","dur"} x4]} stretches scenes to fit."""
import json, sys
t = json.load(open(sys.argv[1], encoding='utf-8'))
L = lambda **k: k
CY = 1120
def ch(who, x, expr, pose, talk=(0, 0), props=(), **k): return L(type='char', who=who, expr=expr, pose=pose, x=x, y=CY, at=0, anim='none', talk_from=talk[0], talk_to=talk[1], props=list(props), **k)
def bubble(lines, tail, at, y=560): return L(type='bubble', lines=lines, tail=tail, y=y, at=at, anim='pop')
def say(text, y, at, color='white', size=96, anim='pop', pill=None): return L(text=text, size=size, color=color, y=y, at=at, anim=anim, **({'pill': pill, 'shadow': False} if pill else {}))
rv = t.get('reveal', 'flex')
BGS = {'flex': ('build_dull', 'build_done', 'pop'), '3d': ('street_dark', 'street_glow', 'pop_teal'), 'scroll': ('inside_dim', 'inside_lit', 'pop_green')}
before_bg, reveal_bg, cta_bg = BGS.get(rv, BGS['flex'])
board = []
if rv == 'scroll':
    board = [L(type='marquee', text=t.get('marquee', 'സ്വാഗതം'), w=860, h=170, y=570, at=0, anim='none')]
else:
    board = [L(text=t.get('board', 'അച്ചടിശാല'), size=96, color='red' if rv == '3d' else 'gold', y=570, at=0, anim='pop' if rv == '3d' else 'none', shadow=rv != '3d')]
spec = {'title': t['title'], 'scenes': [
  {'bg': before_bg, 'dur': 4.0, 'fade': False, 'elements': [dict(ch('man', 290, 'shock', 'head', (0.6, 3.9), ('sweat',)), at=-0.3),
      say(t['hook'][0], 300, 0, 'dark', 84, 'none', 'gold'), say(t['hook'][1], 1640, 0, 'gold', 120, 'none')]},
  {'bg': before_bg, 'dur': 4.4, 'elements': [ch('man', 290, 'sad', 'down', (0.3, 3.8), ('cloud',)),
      bubble([t.get('b_problem', t['problem'])[0]], 0.5, 0.2, 330), say(t.get('b_problem', t['problem'])[1], 1640, 1.6, 'gold', 110)]},
  {'bg': reveal_bg, 'dur': 5.2, 'elements': board + [ch('man', 20, 'happy', 'up', (0, 0), ('sparkle',)), ch('woman', 560, 'idea', 'idea', (0.3, 4.2), ('bulb',), slide=600),
      bubble([t.get('b_punch', t['punch'])[0]], 0.75, 0.3, 300), say(t.get('b_punch', t['punch'])[1], 1600, 1.4, 'red', 86, 'pop', 'gold')] +
      [L(text=c, size=54, color='red', pill='outline', shadow=False, y=1730, x=30 + 345*i, at=2.2 + 0.3*i, anim='up') for i, c in enumerate(t['chips'][:3])]},
  {'bg': cta_bg, 'dur': 5.0, 'fade': False, 'elements': [L(type='logo', w=560, y=380, at=0, anim='pop'),
      L(type='box', title='അച്ചടിശാല', sub='പാരിപ്പള്ളി, കൊല്ലം', w=960, h=400, y=900, at=0.3, anim='pop'),
      say('Follow ചെയ്താൽ 5% OFF', 1290, 1.0, 'white', 88), say('WhatsApp 94464 45151', 1480, 1.6, 'dark', 76, 'pop', 'gold')]}]}
for sc, m in zip(spec['scenes'], t.get('min_durs', [])): sc['dur'] = max(sc['dur'], m)
if len(sys.argv) > 3:
    vo = json.load(open(sys.argv[3], encoding='utf-8'))['clips']
    for sc, c in zip(spec['scenes'], vo):
        sc['dur'] = round(max(sc['dur'], float(c['dur']) + 0.7), 2)
json.dump(spec, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
