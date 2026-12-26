"""27 Dec 2026 Reels re-made with new people and new places (Deepu, 26 Dec: "another background and another person"). Jokes, captions and hours unchanged.
Usage: python3 newcast.py [stills]   renders to newcast/, writes newcast.json {slot: {video, cover}}."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import build as B
H = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get('WORK', '/tmp/nc')
RAW = 'https://raw.githubusercontent.com/achadisala/achadisala-reels/refs/heads/claude/project-thread-m3iucp/funny/timetest/newcast/'
# hour: (place, first person, second person); no person or place repeats in two Reels in a row
N = {6: ('teashop','chef','office'), 7: ('backwater','driver','grandpa'), 8: ('temple','hipster','uncle'), 9: ('market','student','driver'),
     10: ('boutique','uncle','grandma'), 11: ('ground','kid','coach'), 12: ('studio','hipster','curlygirl'), 13: ('classroom','schoolgirl','grandpa'),
     14: ('beach','chef','driver'), 15: ('ground','coach','student'), 16: ('living','driver','grandma'), 17: ('busstop','hipster','uncle'),
     18: ('kitchen','chef','grandma'), 19: ('living','driver','curlygirl'), 20: ('teashop','student','chef'), 21: ('busstop','coach','hijab'),
     22: ('backwater','hipster','grandma')}
hs = sorted(N); assert all(not set(N[a]) & set(N[b]) for a, b in zip(hs, hs[1:])), 'repeat in two Reels in a row'
es = sorted((x for x in (B.entry(i, r) for i, r in enumerate(B.rows)) if x[2]['date'] == '2026-12-27'), key=lambda x: x[2]['hour'])
def go(x):
    name, s, e = x; bg, p1, p2 = N[e['hour']]; s['cast'] = 'new'; s['burst'] = (e['hour'] * 5 + 2) % 6
    for k in 'ab': s[k]['bg'] = bg; s[k]['chars'][0]['who'] = p1; s[k]['chars'][1]['who'] = p2
    d = f'{W}/{name}'; os.makedirs(d, exist_ok=True); json.dump(s, open(d + '/spec.json', 'w'), ensure_ascii=False)
    if 'stills' in sys.argv: subprocess.run(['python3', B.ENG, d, 'x'], check=True, env={**os.environ, 'STILLS': '0,1.2,2.5,4.5,7,9'}); return
    out = f'{H}/newcast/{name}'; os.makedirs(H + '/newcast', exist_ok=True)
    subprocess.run(['python3', B.ENG, d, d + '/o.mp4'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '1.2', '-i', d + '/o.mp4', '-frames:v', '1', '-q:v', '4', out + '_cover.jpg'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', d + '/o.mp4', '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', out + '.mp4'], check=True)
    return e['slot'], dict(topic=e['topic'], video=RAW + name + '.mp4', cover=RAW + name + '_cover.jpg')
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as x: r = list(x.map(go, es))
    if 'stills' not in sys.argv: json.dump(dict(r), open(H + '/newcast.json', 'w'), ensure_ascii=False, indent=1)
