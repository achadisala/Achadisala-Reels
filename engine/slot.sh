#!/bin/bash
# Prepare today's content for one slot: morning (2D cartoon reel), noon (carousel), evening (Input-folder video, else 4:5 image post).
# Prints KIND=, FILES= (repo paths), URLS= (public raw URLs on the CURRENT branch, space separated), CAPTION_FILE=, MARK=.
# Shared state lives in the project folder ($STATE: posted.txt, today.txt, replied.txt, queue/), because scheduled runs push to their own branch, not main.
# After publishing: bash engine/slot.sh mark '<MARK line>'
set -e
SLOT=$1
cd "$(dirname "$0")/.."
fc-list | grep -q Manjari || (apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq fonts-smc libraqm0 >/dev/null)
STATE=${STATE_DIR:-/mnt/project-files/automation/state}
mkdir -p "$STATE/queue"; touch "$STATE/posted.txt" "$STATE/today.txt" "$STATE/replied.txt"
if [ "$SLOT" = mark ]; then echo "$2" >> "$STATE/posted.txt"; echo "MARKED=$2"; exit 0; fi
cp -n "$STATE"/queue/*.json queue/ 2>/dev/null || true
D=$(TZ=Asia/Kolkata date +%F)
BR=$(git rev-parse --abbrev-ref HEAD)
RAW=https://raw.githubusercontent.com/achadisala/Achadisala-Reels/refs/heads/$BR
mkdir -p reels posts
# Topic of the day: reuse today's if already chosen, else next topic not yet used.
TOPIC=$(awk -v d="$D" '$1==d{print $2}' "$STATE/today.txt" | tail -1)
if [ -z "$TOPIC" ]; then
  TOPIC=$(for f in queue/*.json; do b=$(basename $f .json); grep -q " $b\$" "$STATE/today.txt" || { echo $b; break; }; done)
  [ -z "$TOPIC" ] && { echo "QUEUE_EMPTY"; exit 0; }
  echo "$D $TOPIC" >> "$STATE/today.txt"
fi
caption() { python3 - "$TOPIC" "$STATE/tags.txt" "$D" "$SLOT" <<'PY'
import json,sys,datetime
t=json.load(open(f'queue/{sys.argv[1]}.json',encoding='utf-8'))
# rotate 4 local pages to tag (one handle per line in tags.txt; '#' lines are comments)
try: tags=[l.split()[0] for l in open(sys.argv[2],encoding='utf-8') if l.strip() and not l.startswith('#')]
except OSError: tags=[]
ment=''
if tags:
    k=(datetime.date.fromisoformat(sys.argv[3]).toordinal()*3+['morning','noon','evening'].index(sys.argv[4]))*4
    ment='\n\n'+' '.join(tags[(k+i)%len(tags)] for i in range(min(4,len(tags))))
import os
kw=json.load(open(os.path.join('engine','keywords.json'),encoding='utf-8'))
key=t.get('keywords') or next((v for k,v in kw.items() if k!='_default' and k in sys.argv[1]),kw['_default'])
print(t['caption']+"\n\n🔎 "+key+"\n\n🎁 Follow ചെയ്താൽ 5% OFF\n📲 WhatsApp: 94464 45151\n📍 അച്ചടിശാല, പാരിപ്പള്ളി, കൊല്ലം\n\n#achadisala #parippally #kollam #kollamprinting #printingshop #kerala "+t['tags']+ment)
PY
}
case $SLOT in
youtube)
  # Today's morning reel as a YouTube Short, with English subtitles. Uploads directly (engine/youtube.py).
  grep -qxF "yt:$D:$TOPIC" "$STATE/posted.txt" && { echo "YT_ALREADY_POSTED=yt:$D:$TOPIC"; exit 0; }
  OUT=reels/${D}_${TOPIC}.mp4; SPEC=specs/$TOPIC.json
  [ -f "$SPEC" ] || python3 engine/make_2d_spec.py queue/$TOPIC.json $SPEC
  [ -f "$OUT" ] || python3 engine/reel.py $SPEC $OUT
  python3 engine/subs.py $SPEC reels/${D}_${TOPIC}.en.srt
  caption > reels/${D}_${TOPIC}.yt.txt
  META=$(python3 - "$TOPIC" reels/${D}_${TOPIC}.yt.txt <<'PY'
import json,sys
t=json.load(open(f'queue/{sys.argv[1]}.json',encoding='utf-8')); en=json.load(open('engine/en.json',encoding='utf-8'))
e=lambda s: en.get(s,'')
title=f"{t['title']} | {e(t['title'])} | Achadisala Parippally #Shorts"
d=open(sys.argv[2],encoding='utf-8').read()
eng=' '.join(filter(None,[e(t['hook'][0]),e(t['hook'][1])]))+' '+e(t['cta_title'])+': '+', '.join(filter(None,map(e,t['chips'][:3])))+'.'
d=d.replace('\n\n#',f"\n\n🇬🇧 {eng}\nOrder on WhatsApp: +91 94464 45151 | Achadisala, Parippally, Kollam, Kerala\n\n#Shorts #",1)
open(sys.argv[2],'w',encoding='utf-8').write(d)
pl=['Daily Shorts']+(['Gifts for family']if 'nri' in sys.argv[1] or 'gift' in sys.argv[1] else[])+(['Calendars & Festivals']if any(k in sys.argv[1] for k in('calendar','festival','onam','vishu','christmas'))else[])
tags=['Achadisala','Parippally','Kollam printing','printing shop Kerala',e(t['title']),t['title']]
print(json.dumps({'title':title,'pl':pl,'tags':','.join(x.replace(',','') for x in tags if x)},ensure_ascii=False))
PY
)
  T=$(echo "$META" | python3 -c 'import json,sys;print(json.load(sys.stdin)["title"])')
  TG=$(echo "$META" | python3 -c 'import json,sys;print(json.load(sys.stdin)["tags"])')
  PL=(); while IFS= read -r p; do PL+=(--playlist "$p"); done < <(echo "$META" | python3 -c 'import json,sys;[print(p) for p in json.load(sys.stdin)["pl"]]')
  echo "KIND=youtube_short"; echo "FILES=$OUT"; echo "TITLE=$T"
  python3 engine/youtube.py upload --video "$OUT" --title "$T" --desc-file reels/${D}_${TOPIC}.yt.txt --tags "$TG" --srt reels/${D}_${TOPIC}.en.srt "${PL[@]}"
  echo "MARK=yt:$D:$TOPIC";;
morning)
  OUT=reels/${D}_${TOPIC}.mp4
  python3 engine/make_2d_spec.py queue/$TOPIC.json specs/$TOPIC.json; python3 engine/reel.py specs/$TOPIC.json $OUT; caption > reels/${D}_${TOPIC}.caption.txt
  echo "KIND=text_reel"; echo "FILES=$OUT"; echo "URLS=$RAW/$OUT"; echo "CAPTION_FILE=reels/${D}_${TOPIC}.caption.txt"; echo "MARK=reel:$D:$TOPIC"; echo "STORY_URL=$RAW/$OUT";;
noon)
  DIR=posts/${D}_${TOPIC}_carousel
  python3 engine/posts.py carousel queue/$TOPIC.json $DIR; caption > $DIR/caption.txt
  U=""; for i in 1 2 3 4 5; do U="$U $RAW/$DIR/slide$i.jpg"; done
  python3 engine/story.py frame $DIR/slide1.jpg $DIR/story.jpg; echo "KIND=carousel"; echo "STORY_URL=$RAW/$DIR/story.jpg"; echo "FILES=$DIR"; echo "URLS=${U# }"; echo "CAPTION_FILE=$DIR/caption.txt"; echo "MARK=carousel:$D:$TOPIC";;
evening)
  IN=${INPUT_DIR:-/mnt/project-files/Input}
  VID=""
  if [ -d "$IN" ]; then
    while IFS= read -r f; do n=$(basename "$f"); grep -qxF "video:$n" "$STATE/posted.txt" || { VID="$f"; break; }; done < <(find "$IN" -maxdepth 2 -type f \( -iname '*.mp4' -o -iname '*.mov' \) -printf '%T@ %p\n' 2>/dev/null | sort -n | cut -d' ' -f2-)
  fi
  if [ -n "$VID" ]; then
    n=$(basename "$VID"); slug=$(echo "${n%.*}" | tr -c 'A-Za-z0-9_-' '_' | sed 's/_*$//')
    OUT=reels/${D}_input_${slug}.mp4
    IFS=x read w h < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$VID")
    if [ $((w*16)) -eq $((h*9)) ]; then ffmpeg -loglevel error -y -i "$VID" -vf scale=1080:1920 -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k "$OUT"
    else ffmpeg -loglevel error -y -i "$VID" -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5,eq=brightness=-0.08[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k "$OUT"; fi
    # inputs with no audio track get a silent one so the end card concat works
    if [ -z "$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$OUT")" ]; then
      ffmpeg -loglevel error -y -i "$OUT" -f lavfi -i anullsrc=r=48000:cl=stereo -shortest -c:v copy -c:a aac "${OUT%.mp4}_sa.mp4" && mv "${OUT%.mp4}_sa.mp4" "$OUT"; fi
    # append the 5% offer end card (logo, Follow 5% OFF, WhatsApp, Parippally)
    ffmpeg -loglevel error -y -i "$OUT" -i assets/endcard_5percent.mp4 -filter_complex "[0:v]fps=30,format=yuv420p,setsar=1[v0];[1:v]fps=30,format=yuv420p,setsar=1[v1];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 20 -c:a aac -b:a 160k "${OUT%.mp4}_ec.mp4" && mv "${OUT%.mp4}_ec.mp4" "$OUT"
    dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT" | cut -d. -f1); [ "$dur" -le 60 ] && echo "STORY_URL=$RAW/$OUT"; echo "KIND=input_video"; echo "SOURCE=$VID"; echo "FILES=$OUT"; echo "URLS=$RAW/$OUT"; echo "CAPTION_FILE=WRITE_ONE"; echo "MARK=video:$n"
  else
    # no new Input video: the morning slot already posted today's reel, so post the 4:5 poster instead
    OUT=posts/${D}_${TOPIC}_post.jpg
    python3 engine/posts.py post queue/$TOPIC.json $OUT; caption > posts/${D}_${TOPIC}_post.caption.txt
    python3 engine/story.py frame $OUT ${OUT%.jpg}_story.jpg; echo "STORY_URL=$RAW/${OUT%.jpg}_story.jpg"
    echo "KIND=image"; echo "FILES=$OUT ${OUT%.jpg}_story.jpg"; echo "URLS=$RAW/$OUT"; echo "CAPTION_FILE=posts/${D}_${TOPIC}_post.caption.txt"; echo "MARK=post:$D:$TOPIC"
  fi;;
esac
