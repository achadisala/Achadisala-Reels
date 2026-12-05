"""English subtitles (.srt) for a reel spec, using engine/en.json (Malayalam line -> English).
Usage: subs.py spec.json out.srt   (exit 2 and list the lines if any translation is missing)"""
import json, sys, os
spec = json.load(open(sys.argv[1], encoding='utf-8'))
en = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'en.json'), encoding='utf-8'))
def ts(s): ms = int(round(s * 1000)); return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
cues, missing, t0 = [], [], 0.0
for sc in spec['scenes']:
    lines = []
    for e in sc['elements']:
        k = e.get('type', 'text')
        txt = ' '.join(e['lines']) if k == 'bubble' else e.get('text') if k == 'text' else ' / '.join([e['title'], e['sub']]) if k == 'box' else None
        if not txt: continue
        parts = txt.split(' / ')
        tr = [en.get(p) or en.get(p.strip()) for p in parts]
        if k == 'bubble' and not all(tr): tr = [' '.join(filter(None, (en.get(x) for x in e['lines'])))] if all(en.get(x) for x in e['lines']) else [None]
        if not all(tr): missing.append(txt); continue
        lines.append((e.get('at', 0), ', '.join(tr)))
    lines.sort()
    for i, (at, _) in enumerate(lines):
        end = lines[i + 1][0] if i + 1 < len(lines) else sc['dur']
        if end - at < 0.3: continue
        cues.append((t0 + at, t0 + end, '\n'.join(x for _, x in lines[max(0, i - 1):i + 1])))
    t0 += sc['dur']
if missing:
    print('MISSING_TRANSLATIONS (add to engine/en.json):'); [print(' ', m) for m in missing]; sys.exit(2)
with open(sys.argv[2], 'w', encoding='utf-8') as f:
    for n, (a, b, x) in enumerate(cues, 1): f.write(f'{n}\n{ts(a)} --> {ts(b)}\n{x}\n\n')
print(f'SRT={sys.argv[2]} cues={len(cues)}')
