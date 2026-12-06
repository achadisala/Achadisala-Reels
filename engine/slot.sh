#!/bin/bash
# Prepare today's content for one slot: morning (2D cartoon reel, optional voice-over), noon (carousel), evening (Input-folder video, else 4:5 image post).
# A per-slot file queue/slots/<topic>.<slot>.json can swap in a ready-made video or the owner's Input video (see below).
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
# Per-slot content written into the project folder overrides the repo copy (lets content change without a code merge)
mkdir -p queue/slots; cp "$STATE"/queue/slots/*.json queue/slots/ 2>/dev/null || true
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
# Optional per-slot version of today's topic (different theme per slot): queue/slots/<topic>.<slot>.json (working copy only, never committed)
SLOTJ=queue/slots/$TOPIC.$SLOT.json
[ -f "$SLOTJ" ] && cp "$SLOTJ" "queue/$TOPIC.json"
# Per-slot options in that file:
#   "video": "<file>"      post a ready-made video (e.g. a cartoon reel with voice-over made in advance) from $STATE/prerendered/<file>
#   "input_video": true    post the owner's newest new video from the Input folder; "input_after": "<ISO time>" ignores older files,
#                          "input_skip": ["<file name>", ...] ignores those files.
#                          If there is none, the slot falls back to its normal content and prints FALLBACK=...
jget() { [ -f "$SLOTJ" ] && python3 -c "import json,sys;v=json.load(open(sys.argv[1],encoding='utf-8')).get(sys.argv[2]);print('' if v in (None,False) else (1 if v is True else v))" "$SLOTJ" "$1" || true; }
PRE=$(jget video); WANT_INPUT=$(jget input_video); AFTER=$(jget input_after)
SKIP=$([ -f "$SLOTJ" ] && python3 -c "import json,sys;print('\n'.join(json.load(open(sys.argv[1],encoding='utf-8')).get('input_skip',[])))" "$SLOTJ" || true)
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
# Instagram now caps captions at 5 hashtags: 2 topic tags + 3 brand/local tags
topic=[h for h in t['tags'].split() if h.startswith('#') and h.lower() not in ('#achadisala','#parippally','#kollam')][:2]
hs=' '.join(topic+['#achadisala','#parippally','#kollam'])
print(t['caption']+"\n\n🔎 "+key+"\n\n🎁 Follow ചെയ്താൽ 5% OFF\n📲 WhatsApp: 94464 45151\n📍 അച്ചടിശാല, പാരിപ്പള്ളി, കൊല്ലം\n\n"+hs+ment)
PY
}
# Newest (with a cutoff epoch in $1) or oldest (no cutoff) Input-folder video not yet in posted.txt
find_input() {
  local IN=${INPUT_DIR:-/mnt/project-files/Input} ord=-n ts f
  [ -d "$IN" ] || return 0
  [ -n "$1" ] && ord=-rn
  while read -r ts f; do
    [ -n "$1" ] && [ "${ts%.*}" -le "$1" ] && continue
    printf '%s\n' "$SKIP" | grep -qxF "$(basename "$f")" && continue
    grep -qxF "video:$(basename "$f")" "$STATE/posted.txt" || { echo "$f"; break; }
  done < <(find "$IN" -maxdepth 2 -type f \( -iname '*.mp4' -o -iname '*.mov' \) -printf '%T@ %p\n' 2>/dev/null | sort $ord)
}
# 9:16 convert + 5% end card for an owner video; prints the KIND=input_video lines
post_input() {
    local VID=$1 n slug OUT w h dur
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
    dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT" | cut -d. -f1); [ "$dur" -le 60 ] && echo "STORY_URL=$RAW/$OUT"
    echo "KIND=input_video"; echo "SOURCE=$VID"; echo "TOPIC_FILE=queue/$TOPIC.json"; echo "FILES=$OUT"; echo "URLS=$RAW/$OUT"; echo "CAPTION_FILE=WRITE_ONE"; echo "MARK=video:$n"
}
# Ready-made video for this slot (voice-over already mixed in)
if [ -n "$PRE" ]; then
  if [ "$2" = vo-lines ]; then echo "PRERENDERED=1 (this slot's video already has its voice-over: skip the voice-over steps and run: bash engine/slot.sh $SLOT)"; exit 0; fi
  SRC="$STATE/prerendered/$PRE"
  if [ -f "$SRC" ]; then
    OUT=reels/${D}_${TOPIC}_${SLOT}.mp4; cp "$SRC" "$OUT"; caption > ${OUT%.mp4}.caption.txt
    echo "KIND=text_reel"; echo "VOICE_OVER=1"; echo "FILES=$OUT"; echo "URLS=$RAW/$OUT"; echo "CAPTION_FILE=${OUT%.mp4}.caption.txt"; echo "MARK=reel:$D:$TOPIC:$SLOT"; echo "STORY_URL=$RAW/$OUT"; exit 0
  fi
  echo "PRERENDERED_MISSING=$SRC (making the slot's normal content instead)"
fi
case $SLOT in
morning)
  OUT=reels/${D}_${TOPIC}.mp4
  if [ "$2" = vo-lines ]; then python3 engine/vo_lines.py queue/$TOPIC.json; exit 0; fi
  if [ -n "$VO_JSON" ]; then
    # Malayalam voice-over: one clip per scene (lines from engine/vo_lines.py), scenes stretch to fit.
    # Needs the clip host (elevenlabsusercontent.com) allowed in the environment's network access.
    VJ=reels/${D}_${TOPIC}.vo.json; cp "$VO_JSON" $VJ
    python3 engine/make_2d_spec.py queue/$TOPIC.json specs/$TOPIC.json $VJ; python3 engine/reel.py specs/$TOPIC.json $OUT
    python3 engine/mix_vo.py --starts specs/$TOPIC.json $VJ
    if python3 engine/mix_vo.py $VJ $OUT ${OUT%.mp4}_vo.mp4 >/dev/null; then mv ${OUT%.mp4}_vo.mp4 $OUT; else echo "VO_FAILED=1"; fi
    FILES="$OUT $VJ"
  else
    python3 engine/make_2d_spec.py queue/$TOPIC.json specs/$TOPIC.json; python3 engine/reel.py specs/$TOPIC.json $OUT
    FILES=$OUT
  fi
  caption > reels/${D}_${TOPIC}.caption.txt
  echo "KIND=text_reel"; echo "FILES=$FILES"; echo "URLS=$RAW/$OUT"; echo "CAPTION_FILE=reels/${D}_${TOPIC}.caption.txt"; echo "MARK=reel:$D:$TOPIC"; echo "STORY_URL=$RAW/$OUT";;
noon)
  if [ -n "$WANT_INPUT" ]; then
    CUT=0; [ -n "$AFTER" ] && CUT=$(date -d "$AFTER" +%s)
    VID=$(find_input "$CUT")
    if [ -n "$VID" ]; then post_input "$VID"; exit 0; fi
    echo "FALLBACK=no_new_input_video (no new video in the Input folder, posting the carousel instead)"
  fi
  DIR=posts/${D}_${TOPIC}_carousel
  python3 engine/posts.py carousel queue/$TOPIC.json $DIR; caption > $DIR/caption.txt
  U=""; for i in 1 2 3 4 5; do U="$U $RAW/$DIR/slide$i.jpg"; done
  python3 engine/story.py frame $DIR/slide1.jpg $DIR/story.jpg; echo "KIND=carousel"; echo "STORY_URL=$RAW/$DIR/story.jpg"; echo "FILES=$DIR"; echo "URLS=${U# }"; echo "CAPTION_FILE=$DIR/caption.txt"; echo "MARK=carousel:$D:$TOPIC";;
evening)
  CUT=""; [ -n "$WANT_INPUT" ] && { CUT=0; [ -n "$AFTER" ] && CUT=$(date -d "$AFTER" +%s); }
  VID=$(find_input "$CUT")
  if [ -n "$VID" ]; then
    post_input "$VID"
  else
    # no new Input video: the morning slot already posted today's reel, so post the 4:5 poster instead
    OUT=posts/${D}_${TOPIC}_post.jpg
    python3 engine/posts.py post queue/$TOPIC.json $OUT; caption > posts/${D}_${TOPIC}_post.caption.txt
    python3 engine/story.py frame $OUT ${OUT%.jpg}_story.jpg; echo "STORY_URL=$RAW/${OUT%.jpg}_story.jpg"
    echo "KIND=image"; echo "FILES=$OUT ${OUT%.jpg}_story.jpg"; echo "URLS=$RAW/$OUT"; echo "CAPTION_FILE=posts/${D}_${TOPIC}_post.caption.txt"; echo "MARK=post:$D:$TOPIC"
  fi;;
esac
