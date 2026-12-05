"""One-time: cut short silent 960x800 character clips from the owner's 3D ads into assets/clips/.
Usage: cut_clips.py GIFT_VIDEO REELS_AD_VIDEO"""
import json, os, subprocess, sys
G, A = sys.argv[1], sys.argv[2]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'clips')
# name, source, start s, dur s, crop centre x (0-1), crop centre y (0-1), mood
CAT = [
 ('boy_worried',   G, 0.2, 2.8, 0.45, 0.5, 'hook'),
 ('tea_man',       A, 0.3, 2.6, 0.5, 0.50, 'hook'),
 ('shock_man',     A, 15.1, 2.6, 0.5, 0.50, 'hook'),
 ('rain_sad',      A, 6.4, 4.4, 0.5, 0.47, 'problem'),
 ('duo_laugh',     A, 4.0, 2.8, 0.5, 0.68, 'happy'),
 ('idea_woman',    A, 12.1, 2.8, 0.5, 0.47, 'solution'),
 ('ponnu_shop',    G, 13.0, 2.0, 0.55, 0.45, 'solution'),
 ('heat_press',    G, 15.0, 1.9, 0.5, 0.5, 'solution'),
 ('mug_frame',     G, 16.0, 2.0, 0.5, 0.5, 'solution'),
 ('delivery',      G, 18.0, 2.0, 0.5, 0.5, 'happy'),
 ('grandma_gift',  G, 20.0, 4.0, 0.5, 0.5, 'happy'),
 ('busy_orders',   A, 23.5, 3.0, 0.5, 0.50, 'happy'),
]
os.makedirs(OUT, exist_ok=True)
for name, src, ss, dur, cx, cy, mood in CAT:
    vw, vh = map(int, subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x',src]).decode().strip().split('x'))
    if vw / vh > 1.2: ch = vh; cw = int(ch * 1.2)
    else: cw = vw; ch = int(cw / 1.2)
    x = int(min(max(cx * vw - cw / 2, 0), vw - cw)); y = int(min(max(cy * vh - ch / 2, 0), vh - ch))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(ss),'-t',str(dur),'-i',src,'-an','-vf',
        f'crop={cw}:{ch}:{x}:{y},scale=960:800:flags=lanczos,fps=30','-c:v','libx264','-crf','22','-pix_fmt','yuv420p',
        os.path.join(OUT, name + '.mp4')], check=True)
json.dump({n: m for n, *_, m in CAT}, open(os.path.join(OUT, 'moods.json'), 'w'), indent=1)
