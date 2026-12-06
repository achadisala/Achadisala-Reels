"""Mix per-scene voice-over clips into a rendered reel (music is turned down under the voice).
Usage: mix_vo.py vo.json in.mp4 out.mp4      (vo.json carries "starts", written by slot.sh)
       mix_vo.py --starts spec.json vo.json   (adds "starts" from the spec's scene durations to vo.json)
vo.json: {"clips": [{"url": "<https or local path>", "dur": s}, ...]} in scene order; clip i starts 0.3 s into scene i.
Clip URLs must be downloadable from where this runs (allow elevenlabsusercontent.com)."""
import json, os, subprocess, sys, tempfile, urllib.request
if sys.argv[1] == '--starts':
    spec = json.load(open(sys.argv[2], encoding='utf-8')); vo = json.load(open(sys.argv[3], encoding='utf-8'))
    t, st = 0.0, []
    for sc in spec['scenes'][:len(vo['clips'])]: st.append(round(t + 0.3, 2)); t += sc['dur']
    vo['starts'] = st; json.dump(vo, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1); sys.exit(0)
vo = json.load(open(sys.argv[1], encoding='utf-8'))
clips, starts = vo['clips'], vo['starts']
src, out = sys.argv[2], sys.argv[3]
tmp = tempfile.mkdtemp()
files = []
for i, c in enumerate(clips[:len(starts)]):
    f = os.path.join(tmp, f'c{i}.mp3')
    if c['url'].startswith('http'):
        urllib.request.urlretrieve(c['url'], f)
    else:
        f = c['url']
    files.append(f)
args = ['ffmpeg', '-y', '-loglevel', 'error', '-i', src]
for f in files: args += ['-i', f]
fc = '[0:a]volume=0.3[m];'
for i, s in enumerate(starts[:len(files)]):
    ms = int(s * 1000)
    fc += f'[{i+1}:a]aresample=44100,aformat=channel_layouts=mono,volume=1.6,adelay={ms}|{ms}[v{i}];'
fc += '[m]' + ''.join(f'[v{i}]' for i in range(len(files))) + f'amix=inputs={len(files)+1}:duration=first:normalize=0,alimiter=limit=0.95[a]'
args += ['-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', out]
subprocess.run(args, check=True)
print('MIXED', out)
