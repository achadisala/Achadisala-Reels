"""Build a 3D-style Reel spec from a topic JSON and two Pixar-style 3D stills (problem scene, solution scene).
Usage: make_3d_spec.py topic.json problem.png solution.png spec.json [vo.json]
Scenes (one voice clip each): 0 hook (big text on screen from the first frame), 1 problem, 2 solution, 3 'go to Achadisala' + logo, 4 CTA card.
Each scene is stretched to fit its voice clip (0.3 s lead-in, 0.4 s tail)."""
import json, sys
t = json.load(open(sys.argv[1], encoding='utf-8')); A, B = sys.argv[2], sys.argv[3]
L = lambda **k: k
LOGO = dict(type='logo', w=230, x=30, y=110, at=0, anim='none')  # Achadisala logo in every scene
def band(text, y, at, size=80, color='white', anim='up'): return L(text=text, size=size, color=color, pill='band', shadow=False, y=y, at=at, anim=anim)
spec = {'title': t['title'], 'scenes': [
  {'img': A, 'z0': 1.0, 'z1': 1.05, 'fy': 0.45, 'dur': 3.4, 'fade': False, 'elements': [
      LOGO, band(t['hook'][0], 330, 0, 78, 'white', 'none'), band(t['hook'][1], 490, 0, 104, 'gold', 'none')]},
  {'img': A, 'z0': 1.05, 'z1': 1.12, 'fy': 0.45, 'dur': 5.0, 'elements': [
      LOGO, band(t['problem'][0], 330, 0.1, 70), band(t['problem'][1], 470, 0.8, 74, 'gold'),
      band(t['problem'][2], 1520, 2.0, 70), band(t['problem'][3], 1680, 2.8, 90, 'gold', 'pop')]},
  {'img': B, 'z0': 1.0, 'z1': 1.08, 'fy': 0.45, 'dur': 5.0, 'elements': [
      LOGO, band(t['punch'][0], 330, 0.1, 96, 'gold', 'pop'), band(t['punch'][1] + ' ' + t['punch'][2], 500, 0.9, 92, 'white', 'pop'),
      band(t['punch'][3], 1700, 2.0, 52)]},
  {'img': B, 'z0': 1.08, 'z1': 1.14, 'fy': 0.45, 'dur': 3.6, 'elements': [
      L(type='logo', w=560, y=380, at=0.1, anim='pop'), band('നേരെ അച്ചടിശാലയിലേക്ക്!', 1360, 0.4, 80, 'white', 'pop'),
      band(t.get('share', 'Like & Share ചെയ്യൂ'), 1530, 1.0, 74, 'white', 'pop'),
      band('Follow ചെയ്താൽ 5% OFF', 1700, 1.6, 84, 'gold', 'pop')]},
  {'bg': 'cream', 'dur': 9.0, 'fade': False, 'elements': [dict(LOGO, w=200, x=860, y=90), L(text=t['cta_title'], size=104, color='red', y=220, at=0.1, anim='pop'),
      L(text=t['cta_sub'], size=62, color='dark', y=350, at=0.6)] +
      [L(text=c, size=58, color='red', pill='outline', shadow=False, y=520 + 145 * i, at=1.1 + 0.3 * i) for i, c in enumerate(t['chips'][:3])] +
      [L(type='box', title='അച്ചടിശാല', sub='പാരിപ്പള്ളി', w=990, h=430, y=1150, at=2.4, anim='pop'),
       L(text='Follow ചെയ്താൽ 5% OFF', size=80, color='red', y=1500, at=3.4, anim='pop'),
       L(text='94464 45151', size=76, color='dark', pill='gold', shadow=False, y=1720, at=4.2, anim='pop')]}]}
if len(sys.argv) > 5:
    vo = json.load(open(sys.argv[5], encoding='utf-8'))['clips']
    for sc, c in zip(spec['scenes'], vo):
        sc['dur'] = round(max(sc['dur'], float(c['dur']) + 0.7), 2)
json.dump(spec, open(sys.argv[4], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
