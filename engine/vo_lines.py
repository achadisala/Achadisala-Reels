"""Voice-over lines for the 2D cartoon reel, one per scene (same order as make_2d_spec.py).
Usage: vo_lines.py topic.json  -> prints a JSON list of 5 Malayalam lines.
A topic may override with "vo": [5 lines]."""
import json, sys
t = json.load(open(sys.argv[1], encoding='utf-8'))
if t.get('vo'):
    lines = t['vo']
else:
    j = lambda xs: ' '.join(x.strip() for x in xs)
    lines = [
        j(t['hook']),
        j(t['problem']),
        j(t['punch']),
        'നേരെ അച്ചടിശാലയിലേക്ക്! Follow ചെയ്താൽ അഞ്ച് ശതമാനം ഓഫ്!',
        f"{t['cta_title']}, {t['cta_sub']}. അച്ചടിശാല, പാരിപ്പള്ളി. WhatsApp ചെയ്യൂ: 9 4 4 6 4... 4 5 1 5 1.",
    ]
print(json.dumps(lines, ensure_ascii=False, indent=1))
