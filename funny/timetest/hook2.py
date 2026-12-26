"""27 Dec: 7 weak hooks (questions / abstract set-ups) rewritten as a visible everyday mishap, after the 25 Dec skip numbers.
Usage: python3 hook2.py          rewrites jokes.txt + props.txt rows, renders to hook2/, writes hook2.json (changed manifest entries)."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
# hour: hook1a, hook1b, line1 (None = keep), props a
N = {7: ('വിരുന്നുകാർ ബിരിയാണി', 'അയൽവീട്ടിൽ തിന്നു!', 'ചങ്ങായീ, അടയാളം പറഞ്ഞ മാവ് വെട്ടി! വിരുന്നുകാര് നേരെ അപ്പുറത്തെ വീട്ടിൽ കയറി!', '🍛 🏠 🌳'),
     8: ('ഉത്സവ പായസം', 'മുഴുവൻ തീർന്നു!', None, '🍲 💔 🎉'),
     14: ('എന്റെ ചായക്കാശ്', 'അയൽക്കടയ്ക്ക് പോയി!', 'ചങ്ങായീ, ലോഗോ നെറ്റീന്ന് എടുത്തതാ, അതേ ലോഗോ വേറെ മൂന്ന് കടയ്ക്കും ഉണ്ട്!', '☕ 💸 🏪'),
     16: ('കല്യാണത്തീയതി', 'മറന്നു പോയി!', 'കുട്ട്യേ, വീട്ടിൽ കലണ്ടർ ഇല്ല! തീയതി നോക്കാൻ അയൽക്കാരന്റെ ചുമരിലാ പോണത്!', '💍 📅 😱'),
     17: ('ഫോട്ടോ എടുക്കാൻ വന്നു', 'കോഴി പോസ് ചെയ്തു!', None, '🐔 📸 🏪'),
     18: ('കൈ കഴുകി', 'കടം മുഴുവൻ പോയി!', 'എടേ, പറ്റ് കണക്ക് കൈവെള്ളയിലാ എഴുതിയത്, മുഴുവൻ വാഷ്ബേസിനിൽ പോയി!', '✋ 🧼 💸'),
     21: ('സമ്മാനം പൊതി കീറി', 'റോഡിൽ വീണു!', 'ചങ്ങായീ, പഴയ പത്രത്തിലാ പൊതിഞ്ഞത്! എല്ലാരും നിന്ന് സിനിമാ വാർത്ത വായിക്കണ്!', '🎁 📰 💔')}
def sub(f, fn):
    L = open(f, encoding='utf-8').read().split('\n'); out = []
    for l in L:
        m = re.match(r'2026-12-27 (\d+)\|', l); h = int(m[1]) if m else None
        out.append(fn(l.split('|'), N[h]) if h in N else l)
    open(f, 'w', encoding='utf-8').write('\n'.join(out))
def j(c, n): c[5], c[6] = n[0], n[1]; c[7] = n[2] or c[7]; return '|'.join(c)
def p(c, n): c[1] = n[3]; return '|'.join(c)
sub(H + '/jokes.txt', j); sub(H + '/props.txt', p)
import build as B, subprocess
from concurrent.futures import ThreadPoolExecutor
RAW = 'https://raw.githubusercontent.com/achadisala/achadisala-reels/refs/heads/claude/project-thread-cjbfml/funny/timetest/hook2/'
es = [x for x in (B.entry(i, r) for i, r in enumerate(B.rows)) if x[2]['date'] == '2026-12-27' and x[2]['hour'] in N]
def go(x):
    name, spec, e = x; out = f'{H}/hook2/{name}'; d = f'/tmp/h2/{name}'; os.makedirs(d, exist_ok=True); os.makedirs(H + '/hook2', exist_ok=True)
    json.dump(spec, open(d + '/spec.json', 'w'), ensure_ascii=False)
    subprocess.run(['python3', B.ENG, d, d + '/o.mp4'], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '1.2', '-i', d + '/o.mp4', '-frames:v', '1', '-q:v', '4', out + '_cover.jpg'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', d + '/o.mp4', '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', out + '.mp4'], check=True)
    e['video'] = RAW + name + '.mp4'; e['cover'] = RAW + name + '_cover.jpg'; print(name, flush=True); return e
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as x: r = list(x.map(go, es))
    json.dump(r, open(H + '/hook2.json', 'w'), ensure_ascii=False, indent=1)
