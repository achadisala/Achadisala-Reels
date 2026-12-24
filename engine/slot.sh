#!/bin/bash
# Prepare the Reel for one slot (morning, noon, evening or night). REELS ONLY: never posters, image posts or carousels.
# Order (owner's rule, 13 Dec 2026): 1) the oldest not-yet-posted video Deepu uploaded to the Input folder;
# 2) if there is none (or every one is skipped with SKIP_VIDEO), a freshly auto-made 2D cartoon Reel with Malayalam
# voice-over on a topic not posted today: big hook text in the first second -> problem -> solution -> Achadisala end card.
#   bash engine/slot.sh <slot> vo-lines          -> NO_VO_NEEDED=input_video ... | TOPIC= + JSON list of 5 Malayalam voice lines
#   VO_JSON=/tmp/vo.json bash engine/slot.sh <slot>   (VO_JSON optional; without it the Reel has music only)
#   SKIP_VIDEO="<file>[,<file>]"  pass over uploaded videos (same topic as a Reel already posted today, or booked for later)
#   AUTO_ONLY=1                    ignore uploaded videos and make the auto Reel
# Prints KIND= (input_video | text_reel), FILES=, URLS= (public raw URLs on the CURRENT branch), CAPTION_FILE=, MARK=, STORY_URL=.
# Shared state lives in the project folder ($STATE: posted.txt, slot_topics.txt, replied.txt), because scheduled runs push to their own branch.
# After publishing: bash engine/slot.sh mark '<MARK>' '<slot>' '<service in English>'   (service only for uploaded videos)
set -e
SLOT=$1
cd "$(dirname "$0")/.."
fc-list | grep -q Manjari || (apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq fonts-smc libraqm0 >/dev/null)
STATE=${STATE_DIR:-/mnt/project-files/automation/state}
mkdir -p "$STATE/queue"; touch "$STATE/posted.txt" "$STATE/replied.txt" "$STATE/slot_topics.txt"
D=$(TZ=Asia/Kolkata date +%F)
if [ "$SLOT" = mark ]; then
  echo "$2" >> "$STATE/posted.txt"
  if [ -n "$4" ]; then L="$D ${3:-slot} $(echo "$4" | tr ' ' '_')"; grep -qxF "$L" "$STATE/slot_topics.txt" || echo "$L" >> "$STATE/slot_topics.txt"; fi
  echo "MARKED=$2"; exit 0; fi
# extra topic files written into the project folder join the rotation (lets topics change without a code merge)
cp -n "$STATE"/queue/[0-9]*.json queue/ 2>/dev/null || true
BR=$(git rev-parse --abbrev-ref HEAD)
RAW=https://raw.githubusercontent.com/achadisala/Achadisala-Reels/refs/heads/$BR
mkdir -p reels specs
SKIP=$(printf "%s" "$SKIP_VIDEO" | tr ',' '\n')
# Oldest Input-folder video not yet in posted.txt
find_input() {
  local IN=${INPUT_DIR:-/mnt/project-files/Input} ts f
  [ -d "$IN" ] || return 0
  while read -r ts f; do
    printf '%s\n' "$SKIP" | grep -qxF "$(basename "$f")" && continue
    grep -qxF "video:$(basename "$f")" "$STATE/posted.txt" || { echo "$f"; break; }
  done < <(find "$IN" -maxdepth 2 -type f \( -iname '*.mp4' -o -iname '*.mov' \) -printf '%T@ %p\n' 2>/dev/null | sort -n)
}
# 9:16 convert + 5% end card for an owner video
post_input() {
    local VID=$1 n slug OUT w h dur
    n=$(basename "$VID"); slug=$(echo "${n%.*}" | tr -c 'A-Za-z0-9_-' '_' | sed 's/_*$//')
    OUT=reels/${D}_input_${slug}.mp4
    IFS=x read w h < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$VID")
    if [ $((w*16)) -eq $((h*9)) ]; then ffmpeg -loglevel error -y -i "$VID" -vf scale=1080:1920 -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k "$OUT"
    else ffmpeg -loglevel error -y -i "$VID" -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5,eq=brightness=-0.08[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k "$OUT"; fi
    if [ -z "$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$OUT")" ]; then
      ffmpeg -loglevel error -y -i "$OUT" -f lavfi -i anullsrc=r=48000:cl=stereo -shortest -c:v copy -c:a aac "${OUT%.mp4}_sa.mp4" && mv "${OUT%.mp4}_sa.mp4" "$OUT"; fi
    ffmpeg -loglevel error -y -i "$OUT" -i assets/endcard_5percent.mp4 -filter_complex "[0:v]fps=30,format=yuv420p,setsar=1[v0];[1:v]fps=30,format=yuv420p,setsar=1[v1];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 20 -c:a aac -b:a 160k "${OUT%.mp4}_ec.mp4" && mv "${OUT%.mp4}_ec.mp4" "$OUT"
    dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT" | cut -d. -f1); [ "$dur" -le 60 ] && echo "STORY_URL=$RAW/$OUT"
    ffmpeg -loglevel error -y -ss $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VID" | awk '{printf "%.2f", $1*0.35}') -i "$OUT" -frames:v 1 -q:v 3 "${OUT%.mp4}_cover.jpg" && echo "COVER_URL=$RAW/${OUT%.mp4}_cover.jpg" && COV=" ${OUT%.mp4}_cover.jpg"
    echo "KIND=input_video"; echo "SOURCE=$VID"; echo "FILES=$OUT$COV"; echo "URLS=$RAW/$OUT"; echo "CAPTION_FILE=WRITE_ONE"; echo "MARK=video:$n"
}
caption() { python3 - "$TOPIC" "$STATE/tags.txt" "$D" "$SLOT" <<'PY'
import json,sys,datetime,os
t=json.load(open(f'queue/{sys.argv[1]}.json',encoding='utf-8'))
try: tags=[l.split()[0] for l in open(sys.argv[2],encoding='utf-8') if l.strip() and not l.startswith('#')]
except OSError: tags=[]
ment=''
if tags:
    S=['morning','noon','evening','night']
    k=(datetime.date.fromisoformat(sys.argv[3]).toordinal()*len(S)+(S.index(sys.argv[4]) if sys.argv[4] in S else 0))*4
    ment='\n\n'+' '.join(tags[(k+i)%len(tags)] for i in range(min(4,len(tags))))
kw=json.load(open(os.path.join('engine','keywords.json'),encoding='utf-8'))
key=t.get('keywords') or next((v for k,v in kw.items() if k!='_default' and k in sys.argv[1]),kw['_default'])
topic=[h for h in t['tags'].split() if h.startswith('#') and h.lower() not in ('#achadisala','#parippally','#kollam')][:2]
hs=' '.join(topic+['#achadisala','#parippally','#kollam'])
print(t['caption']+"\n\n🔎 "+key+"\n\n🎁 Follow ചെയ്താൽ 5% OFF\n📲 WhatsApp: 94464 45151\n📍 അച്ചടിശാല, പാരിപ്പള്ളി, കൊല്ലം\n\n"+hs+ment)
PY
}
# 1) Deepu's uploaded video first
if [ -z "$AUTO_ONLY" ]; then
  VID=$(find_input)
  if [ -n "$VID" ]; then
    if [ "$2" = vo-lines ]; then echo "NO_VO_NEEDED=input_video ($VID: run bash engine/slot.sh $SLOT)"; exit 0; fi
    post_input "$VID"; exit 0
  fi
fi
# 2) Auto-made Reel on a topic not posted today
TOPIC=${FORCE_TOPIC:-$(python3 engine/pick_topic.py "$STATE/slot_topics.txt" "$D" "$SLOT")}
[ "$TOPIC" = QUEUE_EMPTY ] && { echo "QUEUE_EMPTY (every topic was already posted today: post nothing)"; exit 0; }
grep -qxF "$D $SLOT $TOPIC" "$STATE/slot_topics.txt" || echo "$D $SLOT $TOPIC" >> "$STATE/slot_topics.txt"
echo "TOPIC=$TOPIC"
if [ "$2" = vo-lines ]; then python3 engine/vo_lines.py queue/$TOPIC.json; exit 0; fi
OUT=reels/${D}_${TOPIC}_${SLOT}.mp4; SPEC=specs/${TOPIC}_${SLOT}.json; FILES=$OUT
# 3D style (owner's choice): IMG_A=<problem scene> IMG_B=<solution scene> (Pixar-style 3D stills, new customer character each Reel)
mkspec() { if [ -n "$IMG_A" ] && [ -n "$IMG_B" ]; then mkdir -p reels/img; cp "$IMG_A" reels/img/${D}_${SLOT}_a.jpg; cp "$IMG_B" reels/img/${D}_${SLOT}_b.jpg
    python3 engine/make_3d_spec.py queue/$TOPIC.json "$(pwd)/reels/img/${D}_${SLOT}_a.jpg" "$(pwd)/reels/img/${D}_${SLOT}_b.jpg" $SPEC $1; echo "STYLE=3d"
  else python3 engine/make_2d_spec.py queue/$TOPIC.json $SPEC $1; echo "STYLE=2d"; fi; }
if [ -n "$VO_JSON" ]; then
  VJ=${OUT%.mp4}.vo.json; cp "$VO_JSON" $VJ
  mkspec $VJ; python3 engine/reel.py $SPEC $OUT
  python3 engine/mix_vo.py --starts $SPEC $VJ
  if python3 engine/mix_vo.py $VJ $OUT ${OUT%.mp4}_vo.mp4 >/dev/null; then mv ${OUT%.mp4}_vo.mp4 $OUT; echo "VOICE_OVER=1"; else echo "VO_FAILED=1"; fi
  FILES="$OUT $VJ"; [ -n "$IMG_A" ] && FILES="$FILES reels/img/${D}_${SLOT}_a.jpg reels/img/${D}_${SLOT}_b.jpg"
elif [ -z "$IMG_A" ] && [ -f funny/engine/funny_reel.py ]; then   # 2D without voice: the fast hook opening (24 Dec 2026, viewers skipped the still 4 s opening)
  WK=$(mktemp -d); python3 engine/make_hook_spec.py queue/$TOPIC.json $WK && python3 funny/engine/funny_reel.py $WK $OUT; echo "STYLE=2d_hook"; COVER_AT=${COVER_AT:-1.2}
else
  mkspec; python3 engine/reel.py $SPEC $OUT
fi
caption > ${OUT%.mp4}.caption.txt
# unique cover per Reel (never the same preview twice): pass COVER_URL as cover_url to create_video_post
python3 engine/cover.py $OUT queue/$TOPIC.json ${OUT%.mp4}_cover.jpg ${COVER_AT:-2.6} >/dev/null && FILES="$FILES ${OUT%.mp4}_cover.jpg" && echo "COVER_URL=$RAW/${OUT%.mp4}_cover.jpg"
echo "KIND=text_reel"; echo "GENERATED=1"; echo "FILES=$FILES ${OUT%.mp4}.caption.txt"; echo "URLS=$RAW/$OUT"; echo "CAPTION_FILE=${OUT%.mp4}.caption.txt"; echo "MARK=reel:$D:$TOPIC:$SLOT"; echo "STORY_URL=$RAW/$OUT"
