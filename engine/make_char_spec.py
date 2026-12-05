"""Build a character reel spec: 3D character clips (assets/clips) framed on red/cream, with the topic's Malayalam lines, then the CTA.
Usage: make_char_spec.py topic.json spec.json [day_number]
A topic may pin clips with "clips": [hook, problem, punch]; otherwise they rotate by day."""
import json, os, sys, subprocess
t = json.load(open(sys.argv[1], encoding='utf-8'))
day = int(sys.argv[3]) if len(sys.argv) > 3 else 0
CL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'clips')
moods = json.load(open(os.path.join(CL, 'moods.json')))
pick = lambda m, k: sorted(n for n, v in moods.items() if v == m)[(day + k) % len([1 for v in moods.values() if v == m])]
clips = t.get('clips') or [pick('hook', 0), pick('problem', 0), pick('solution' if day % 2 == 0 else 'happy', 0)]
dur = lambda n: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(CL, n + '.mp4')]))
L = lambda **k: k
CY = 930  # clip window centre
def scene(bg, clip, top, bottom, minimum):
    d = max(minimum, dur(clip) + 0.7)
    fg, acc = ('white', 'gold') if bg == 'red' else ('dark', 'red')
    els = [L(type='clip', clip=clip, y=CY, at=0, anim='pop')]
    for i, s in enumerate(top): els.append(L(text=s, size=86 if i == 0 else 74, color=acc if i == 0 else fg, y=230 + 125 * i, at=0.2 + 0.6 * i))
    for i, s in enumerate(bottom): els.append(L(text=s, size=96 if i == len(bottom) - 1 else 76, color=acc if i == len(bottom) - 1 else fg, y=1480 + 140 * i, at=1.0 + 0.8 * i, anim='pop' if i == len(bottom) - 1 else 'up'))
    els.append(L(type='logo', w=300, alpha=0.9, y=1820, at=0.3))
    return {'bg': bg, 'dur': d, 'elements': els}
spec = {'title': t['title'], 'scenes': [
    scene('red', clips[0], [t['hook'][0]], [t['hook'][1]], 3.6),
    scene('cream', clips[1], t['problem'][:2], t['problem'][2:4], 4.5),
    scene('red', clips[2], t['punch'][:1], t['punch'][1:3], 4.2),
    {'bg': 'cream', 'dur': 9.5, 'fade': False, 'elements': [L(text=t['cta_title'], size=104, color='red', y=220, at=0.1, anim='pop'),
        L(text=t['cta_sub'], size=62, color='dark', y=350, at=0.6)] +
        [L(text=c, size=58, color='red', pill='outline', shadow=False, y=520 + 145 * i, at=1.1 + 0.3 * i) for i, c in enumerate(t['chips'][:3])] +
        [L(type='box', title='അച്ചടിശാല', sub='പാരിപ്പള്ളി', w=990, h=430, y=1150, at=2.4, anim='pop'),
         L(text='Follow ചെയ്താൽ 5% OFF', size=80, color='red', y=1500, at=3.4, anim='pop'),
         L(text='94464 45151', size=76, color='dark', pill='gold', shadow=False, y=1720, at=4.2, anim='pop')]}]}
json.dump(spec, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
