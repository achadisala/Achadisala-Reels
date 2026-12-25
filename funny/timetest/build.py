"""15-a-day time test (24-27 Dec 2026): jokes.txt -> 2D funny Reels + captions + manifest.json.
Usage: python3 build.py [slot-prefix]   e.g. "2026-12-24 16"; no argument = everything not rendered yet."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); ENG = H + '/../engine/funny_reel.py'
RAW = 'https://raw.githubusercontent.com/achadisala/achadisala-reels/refs/heads/claude/project-thread-xz8xwj/funny/timetest/'
DI = {'T': 'തിരുവനന്തപുരം', 'R': 'തൃശ്ശൂർ', 'K': 'കോഴിക്കോട്', 'P': 'പാലക്കാട്'}
BG = dict(night=('night_shop', 'glow_shop'), street=('street_dark', 'street_glow'), inside=('inside_dim', 'inside_lit'), studio=('studio_dull', 'studio_lit'),
          build=('build_dull', 'build_done'), play=('play_dull', 'play_lit'), room=('room', 'home'), campus=('campus', 'shop'))
# topic: service line, English keyword, 2 hashtags, who to tag
S = {l.split('|')[0]: l.split('|')[1:] for l in '''flex_board|ഫ്ലെക്സ് ബോർഡ് • ബാനർ|flex board printing|#flexprinting|പുതിയ കട തുടങ്ങുന്ന
visiting_card|വിസിറ്റിംഗ് കാർഡ്|visiting card printing|#visitingcard|കാർഡ് ഇല്ലാതെ നടക്കുന്ന ബിസിനസ്സുകാരനായ
jersey|ജേഴ്സി പ്രിന്റിംഗ്|jersey printing|#jerseyprinting|ഫുട്ബോൾ ടീമിലെ
photostat|ഫോട്ടോസ്റ്റാറ്റ് • പ്രിന്റൗട്ട്|photostat and printout|#photostat|എപ്പോഴും കോപ്പി മറക്കുന്ന
logo_design|ലോഗോ ഡിസൈൻ|logo design|#logodesign|സ്വന്തം ബിസിനസ് തുടങ്ങിയ
birthday_banner|ബർത്ത്ഡേ ബാനർ • ഫ്ലെക്സ്|birthday banner printing|#birthdaybanner|അടുത്ത പിറന്നാളുകാരനായ
spiral_binding|സ്പൈറൽ ബൈൻഡിംഗ്|spiral binding|#spiralbinding|പേജെല്ലാം പറത്തിക്കളയുന്ന
wedding_card|കല്യാണക്കുറി • ഇൻവിറ്റേഷൻ|wedding card printing|#weddingcard|കല്യാണം അടുത്ത
rubber_seal|സീൽ • സെൽഫ് ഇങ്ക് സീൽ|rubber stamp and seal|#rubberstamp|ഒപ്പിട്ട് മടുത്ത
house_name_board|ഹൗസ് നെയിം ബോർഡ്|house name board|#houseNameBoard|പുതിയ വീട് വെച്ച
photo_mug|ഫോട്ടോ മഗ് • ഗിഫ്റ്റ്|photo mug printing|#photomug|എപ്പോഴും ചായ കുടിക്കുന്ന
sticker|സ്റ്റിക്കർ പ്രിന്റിംഗ്|sticker printing|#stickerprinting|സാധനങ്ങൾ മാറിപ്പോകുന്ന
id_card|ID കാർഡ് • ലാനിയാർഡ്|ID card printing|#idcard|ID കാർഡ് എപ്പോഴും മറക്കുന്ന
paper_bag|പേപ്പർ ബാഗ് പ്രിന്റിംഗ്|paper bag printing|#paperbag|കട നടത്തുന്ന
notice|നോട്ടീസ് പ്രിന്റിംഗ്|notice printing|#noticeprinting|ക്ലബ്ബ് സെക്രട്ടറിയായ
tshirt|ടി-ഷർട്ട് പ്രിന്റിംഗ്|T-shirt printing|#tshirtprinting|ഗ്യാങ്ങിലെ
calendar_2027|2027 കലണ്ടർ പ്രിന്റിംഗ്|2027 calendar printing|#calendar2027|തീയതി മറക്കുന്ന
led_board|LED ബോർഡ് • നെയിം ബോർഡ്|LED name board|#ledboard|രാത്രിയും കട തുറക്കുന്ന
student_project|പ്രോജക്ട് ബൈൻഡിംഗ് • DTP|project binding and DTP|#projectbinding|അവസാന നിമിഷം പ്രോജക്ട് ചെയ്യുന്ന
nri_gift|ഫോട്ടോ ഗിഫ്റ്റ് • NRI ഗിഫ്റ്റ്|customised gifts|#nrigifts|ഗൾഫിലുള്ള
bill_book|ബിൽബുക്ക് പ്രിന്റിംഗ്|bill book printing|#billbook|കടം കൊടുത്ത് കുടുങ്ങിയ
flag|കൊടി • ഫെസ്റ്റിവൽ ഫ്ലാഗ്|flag printing|#flagprinting|ഉത്സവ കമ്മിറ്റിയിലെ
lamination|ലാമിനേഷൻ|lamination|#lamination|എല്ലാം തട്ടിമറിക്കുന്ന
biodata|ബയോഡാറ്റ • റെസ്യൂമെ|biodata and resume|#biodata|പെണ്ണുകാണാൻ നടക്കുന്ന
photo_frame|ഫോട്ടോ ഫ്രെയിം|photo frame|#photoframe|പഴയ ഫോട്ടോ സൂക്ഷിക്കുന്ന
label|പ്രോഡക്ട് ലേബൽ പ്രിന്റിംഗ്|product label printing|#labelprinting|അച്ചാർ വിൽക്കുന്ന
discount_card|ഡിസ്കൗണ്ട് കാർഡ്|discount card printing|#discountcard|കട നടത്തുന്ന
video_ad|വീഡിയോ പരസ്യം|video advertisement|#videoads|സ്വയം പരസ്യം എടുക്കുന്ന
memento|മൊമെന്റോ • ട്രോഫി|memento and trophy|#memento|എപ്പോഴും ജയിക്കുന്ന
diary|ഡയറി പ്രിന്റിംഗ്|diary printing|#diary2027|കണക്ക് മറക്കുന്ന
photo_restore|പഴയ ഫോട്ടോ റിസ്റ്റോർ|old photo restoration|#photorestoration|പഴയ ആൽബം സൂക്ഷിക്കുന്ന
vinyl_print|വിനൈൽ പ്രിന്റിംഗ്|vinyl printing|#vinylprinting|സ്വന്തം വണ്ടി പൊന്നുപോലെ നോക്കുന്ന
utsavam_flex|ഉത്സവ ഫ്ലെക്സ്|utsavam flex printing|#utsavam|ഉത്സവ കമ്മിറ്റിയിലെ
interactive_brochure|ഇന്ററാക്ടീവ് ബ്രോഷർ|interactive digital brochure|#digitalbrochure|ബിസിനസ് നടത്തുന്ന
acp_sheet|ACP ഷീറ്റ് പ്രിന്റിംഗ് • ബോർഡ്|ACP sheet printing|#acpboard|പുതിയ കട തുടങ്ങുന്ന
offset_print|ഓഫ്സെറ്റ് പ്രിന്റിംഗ്|offset printing|#offsetprinting|എല്ലാം വീട്ടിൽ പ്രിന്റ് ചെയ്യുന്ന
nonwoven_bag|നോൺ വൂവൻ ബാഗ് പ്രിന്റിംഗ്|non woven bag printing|#nonwovenbags|കട നടത്തുന്ന
interactive_notice|ഇന്ററാക്ടീവ് ഉത്സവ നോട്ടീസ്|interactive utsavam notice|#utsavanotice|ഉത്സവ കമ്മിറ്റിയിലെ
uv_print|UV പ്രിന്റിംഗ്|UV printing|#uvprinting|പുതിയ ഓഫീസ് തുടങ്ങിയ
photo_color|പഴയ ഫോട്ടോ കളറിംഗ്|old photo colouring|#photocoloring|പഴയ ഫോട്ടോ സൂക്ഷിക്കുന്ന
thermocol|തെർമോകോൾ കട്ടിംഗ്|thermocol cutting|#thermocolcutting|സ്റ്റേജ് ഡെക്കറേഷൻ ചെയ്യുന്ന
screen_print|സ്ക്രീൻ പ്രിന്റിംഗ്|screen printing|#screenprinting|കട നടത്തുന്ന
utsavam_badge|ഉത്സവ ബാഡ്ജ്|utsavam badge printing|#utsavambadge|ഉത്സവ കമ്മിറ്റിയിലെ
cloth_print|ക്ലോത്ത് പ്രിന്റിംഗ്|cloth printing|#clothprinting|കല്യാണത്തിന് ഒരുങ്ങുന്ന
photo_retouch|ഫോട്ടോ റീടച്ച്|photo retouching|#photoretouching|ഫോട്ടോ എപ്പോഴും കുളമാക്കുന്ന
foam_sheet|ഫോം ഷീറ്റ് പ്രിന്റിംഗ്|foam sheet printing|#foamboard|എക്സിബിഷന് ഒരുങ്ങുന്ന
shirt_print|ഷർട്ട് പ്രിന്റിംഗ് • യൂണിഫോം|shirt printing|#shirtprinting|ഹോട്ടൽ നടത്തുന്ന'''.splitlines()}
A1 = [('worried', 'head', ['sweat']), ('shock', 'hips', []), ('sad', 'down', ['cloud']), ('worried', 'hips', ['sweat']), ('shock', 'head', [])]
A2 = [('angry', 'point', []), ('happy', 'point', []), ('shock', 'up', []), ('angry', 'hips', []), ('happy', 'hips', [])]
B1 = [('happy', 'up', ['sparkle']), ('idea', 'idea', ['bulb']), ('happy', 'wave', []), ('happy', 'hips', ['sparkle'])]
B2 = [('happy', 'wave', []), ('happy', 'up', ['sparkle']), ('idea', 'point', ['bulb']), ('happy', 'point', [])]
rows = [[c.strip() for c in l.rstrip('\n').split('|')] for l in open(H + '/jokes.txt', encoding='utf-8') if not l.startswith('#')]
PROPS = {l.split('|')[0]: [c.strip() for c in l.rstrip('\n').split('|')[1:]] for l in open(H + '/props.txt', encoding='utf-8') if not l.startswith('#')}
W = {'m': 'man', 'w': 'woman'}

def ch(who, e, talk): return dict(who=W[who], expr=e[0], pose=e[1], props=e[2], talk=talk)

def entry(i, r):
    day, hr = r[0].split(); t = r[1]; sl, en, tag, who = S[t]; di = [DI[c] for c in r[2]]; svc = sl.split(' • ')[0]
    name = f'{day}_{int(hr):02d}00_{t}'
    a, re, b = PROPS.get(r[0], ('', '', ''))
    spec = dict(style='2d', props=dict(a=a, react=re, b=b), look=[(i * 5 + 1) % 6 if r[4][0] == 'm' else i % 4, (i * 5 + 3) % 6 if r[4][1] == 'm' else (i + 2) % 4], burst=i, service_line=sl, scenes=[
        dict(dialect=di[0], hook=[r[5], r[6]], say=r[7]), dict(dialect=di[1], hook=[r[8], r[9]], say=r[10]),
        dict(dialect=di[2], hook=[r[11]], say=r[12])],
        a=dict(bg=BG[r[3]][0], chars=[ch(r[4][0], A1[i % 5], True), ch(r[4][1], A2[(i + i // 5) % 5], False)]),
        b=dict(bg=BG[r[3]][1], chars=[ch(r[4][0], B1[i % 4], False), ch(r[4][1], B2[(i + i // 4) % 4], True)]))
    foot = '📲 WhatsApp: 94464 45151\n📍 അച്ചടിശാല, പാരിപ്പള്ളി, കൊല്ലം'
    EN = en[0].upper() + en[1:]
    # search: Instagram matches typed words with the caption, so service + place (Malayalam and English) sit in line 1 and in one plain sentence
    cap = (f'{r[5]} {r[6]} 😂 {svc} | {EN} Parippally\n\n{r[7]}\n\n{r[10]}\n\n{svc} വേണോ? {r[12]}\n'
           f'👉 {who} ആ കൂട്ടുകാരന് ഈ {di[0]} ഡയലോഗ് Share ചെയ്യൂ!\n\n'
           f'🔎 മലയാളം കോമഡി റീൽ | {di[0]} സ്ലാങ്. {EN} in Parippally, Kollam, Kerala. {svc} പാരിപ്പള്ളി, കൊല്ലം. Printing press Parippally near Chathannoor, Kalluvathukkal and Varkala.\n\n'
           f'🎁 Follow ചെയ്താൽ 5% OFF\n{foot}\n\n#malayalamcomedy {tag} #achadisala #parippally #kollam')
    fb = (f'{r[7]} 😂\n{who} ആ കൂട്ടുകാരനെ ഇവിടെ tag ചെയ്യൂ 👇\n\nനിങ്ങൾക്കും ഇങ്ങനെ പറ്റിയിട്ടുണ്ടോ? കമന്റ് ചെയ്യൂ 😄\n\n{r[10]}\n'
          f'{svc} ({en}) പാരിപ്പള്ളിയിലെ അച്ചടിശാലയിൽ (Parippally, Kollam).\n\n🎁 Page Like ചെയ്താൽ 5% OFF\n{foot}\n📸 Instagram: instagram.com/achadisala\n\n'
          f'#Achadisala #Parippally #{en.title().replace(" ", "").replace("-", "")}')
    com = [f'{who} ഒരു കൂട്ടുകാരൻ നിങ്ങൾക്കും ഇല്ലേ? ഇവിടെ tag ചെയ്യൂ 😂👇', f'{di[0]}, {di[1]}, {di[2]}... ഏത് സ്ലാങ്ങാ കൂടുതൽ ഇഷ്ടപ്പെട്ടത്? പറയൂ 😄👇',
           'ഇത് വായിച്ചപ്പോ ആരെയാ ഓർമ്മ വന്നത്? ആളെ tag ചെയ്യൂ 😂👇'][i % 3]
    e = dict(date=day, hour=int(hr), slot=f'time_{int(hr):02d}00', topic=t, service=svc, service_en=en, video=RAW + f'nolabel/{name}.mp4', cover=RAW + f'nolabel/{name}_cover.jpg',
             instagram_caption=cap, instagram_comment=com, facebook_description=fb)
    return name, spec, e

def render(name, spec):
    out = f'{H}/nolabel/{name}.mp4'
    if os.path.exists(out): return
    d = f'/tmp/nl/{name}'; os.makedirs(d, exist_ok=True); os.makedirs(H + '/nolabel', exist_ok=True)
    json.dump(spec, open(d + '/spec.json', 'w'), ensure_ascii=False)
    subprocess.run(['python3', ENG, d, d + '/o.mp4'], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '1.2', '-i', d + '/o.mp4', '-frames:v', '1', '-q:v', '4', out[:-4] + '_cover.jpg'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', d + '/o.mp4', '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy',
                    '-movflags', '+faststart', out], check=True)
    print(name, os.path.getsize(out) // 1024, 'KB', flush=True)

if __name__ == '__main__':
    es = [x for x in (entry(i, r) for i, r in enumerate(rows)) if x[2]['date'] >= '2026-12-25']   # 24 Dec used the older look (out/)
    es.sort(key=lambda x: (x[2]['date'], x[2]['hour']))
    json.dump([e for _, _, e in es], open(H + '/manifest.json', 'w'), ensure_ascii=False, indent=1)
    pre = sys.argv[1].replace(' ', '_') if len(sys.argv) > 1 else ''
    with ThreadPoolExecutor(4) as x: list(x.map(lambda e: render(e[0], e[1]), [e for e in es if e[0].startswith(pre) and e[0] >= os.environ.get("FROM", "")]))
