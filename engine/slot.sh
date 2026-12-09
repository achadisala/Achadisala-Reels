#!/bin/bash
# Prepare today's Reel for one slot (morning, noon or evening). REELS ONLY: this script never makes posters, image posts or carousels.
# Order of choice per slot: a ready-made video from queue/slots/<topic>.<slot>.json -> the owner's new Input-folder video
# (noon only when the slot file asks for it; evening always) -> a freshly generated 2D cartoon Reel of the slot's topic.
# Every generated Reel runs problem -> solution -> where to get it (Achadisala end card).
# Each slot gets its own topic: the same topic is never used twice on one day, unless the topic has a separate
# per-slot file for this slot (a different theme prepared on purpose, e.g. noon jersey / evening logo).
# Prints KIND= (text_reel or input_video), FILES= (repo paths), URLS= (public raw URLs on the CURRENT branch), CAPTION_FILE=, MARK=, STORY_URL=.
# `slot.sh <slot> vo-lines` prints the 5 Malayalam voice-over lines when this slot will generate a Reel (else NO_VO_NEEDED=...);
# then run `VO_JSON=/tmp/vo.json slot.sh <slot>`. FORCE_GEN=1 skips ready-made/Input videos and generates the Reel.
# Shared state lives in the project folder ($STATE: posted.txt, today.txt, slot_topics.txt, replied.txt, queue/), because scheduled runs push to their own branch, not main.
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
# Topic for this slot. A topic is used for at most one slot a day, except when it has its own per-slot file for this slot.
# slot_topics.txt: "<date> <slot> <topic>" (so a re-run of the same slot keeps its topic).
touch "$STATE/slot_topics.txt"
TOPIC=$(awk -v d="$D" -v s="$SLOT" '$1==d && $2==s{print $3}' "$STATE/slot_topics.txt" | tail -1)
if [ -z "$TOPIC" ]; then
  for T in $(awk -v d="$D" '$1==d{print $2}' "$STATE/today.txt"); do
    # reuse today's topic only through a separate per-slot file for this slot (a different theme made on purpose)
    [ -f "queue/slots/$T.$SLOT.json" ] && { TOPIC=$T; break; }
  done
  if [ -z "$TOPIC" ]; then
    TOPIC=$(for f in queue/*.json; do b=$(basename $f .json); grep -q " $b\$" "$STATE/today.txt" || { echo $b; break; }; done)
    [ -z "$TOPIC" ] && { echo "QUEUE_EMPTY"; exit 0; }
    echo "$D $TOPIC" >> "$STATE/today.txt"
  fi
  echo "$D $SLOT $TOPIC" >> "$STATE/slot_topics.txt"
fi
echo "TOPIC=$TOPIC"
# Optional per-slot version of today's topic (different theme per slot): queue/slots/<topic>.<slot>.json (working copy only, never committed)
SLOTJ=queue/slots/$TOPIC.$SLOT.json
BASEJ=$(mktemp); cp "queue/$TOPIC.json" "$BASEJ"
[ -f "$SLOTJ" ] && cp "$SLOTJ" "queue/$TOPIC.json"
# Per-slot options in that file:
#   "video": "<file>"      post a ready-made video (e.g. a cartoon reel with voice-over made in advance) from $STATE/prerendered/<file>
#   "input_video": true    post the owner's newest new video from the Input folder; "input_after": "<ISO time>" ignores older files,
#                          "input_skip": ["<file name>", ...] ignores those files.
#                          If there is none, the slot falls back to its normal content and prints FALLBACK=...
jget() { [ -f "$SLOTJ" ] && python3 -c "import json,sys;v=json.load(open(sys.argv[1],encoding='utf-8')).get(sys.argv[2]);print('' if v in (None,False) else (1 if v is True else v))" "$SLOTJ" "$1" || true; }
PRE=$(jget video); WANT_INPUT=$(jget input_video); [ -n "$FORCE_GEN" ] && { PRE=""; WANT_INPUT=""; }; AFTER=$(jget input_after)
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
# Generated 2D cartoon Reel of the slot's topic: problem -> solution -> where (Achadisala end card). Optional Malayalam voice-over via $VO_JSON.
gen_reel() {
  local OUT=reels/${D}_${TOPIC}_${SLOT}.mp4 FILES
  # a per-slot file without the full story fields falls back to the topic's main file
  python3 -c "import json,sys;t=json.load(open(sys.argv[1],encoding='utf-8'));sys.exit(0 if all(k in t for k in ('hook','problem','punch','cta_title','cta_sub','chips','caption','tags')) else 1)" "queue/$TOPIC.json" || cp "$BASEJ" "queue/$TOPIC.json"
  if [ "$1" = vo-lines ]; then python3 engine/vo_lines.py queue/$TOPIC.json; exit 0; fi
  if [ -n "$VO_JSON" ]; then
    local VJ=${OUT%.mp4}.vo.json; cp "$VO_JSON" $VJ
    python3 engine/make_2d_spec.py queue/$TOPIC.json specs/${TOPIC}_${SLOT}.json $VJ; python3 engine/reel.py specs/${TOPIC}_${SLOT}.json $OUT
    python3 engine/mix_vo.py --starts specs/${TOPIC}_${SLOT}.json $VJ
    if python3 engine/mix_vo.py $VJ $OUT ${OUT%.mp4}_vo.mp4 >/dev/null; then mv ${OUT%.mp4}_vo.mp4 $OUT; else echo "VO_FAILED=1"; fi
    FILES="$OUT $VJ"
  else
    python3 engine/make_2d_spec.py queue/$TOPIC.json specs/${TOPIC}_${SLOT}.json; python3 engine/reel.py specs/${TOPIC}_${SLOT}.json $OUT
    FILES=$OUT
  fi
  caption > ${OUT%.mp4}.caption.txt
  echo "KIND=text_reel"; echo "GENERATED=1"; echo "FILES=$FILES"; echo "URLS=$RAW/$OUT"; echo "CAPTION_FILE=${OUT%.mp4}.caption.txt"; echo "MARK=reel:$D:$TOPIC:$SLOT"; echo "STORY_URL=$RAW/$OUT"
}
# 1) Ready-made video for this slot (voice-over already mixed in)
if [ -n "$PRE" ]; then
  if [ "$2" = vo-lines ]; then echo "NO_VO_NEEDED=prerendered (this slot's video already has its voice-over: run bash engine/slot.sh $SLOT)"; exit 0; fi
  SRC="$STATE/prerendered/$PRE"
  if [ -f "$SRC" ]; then
    OUT=reels/${D}_${TOPIC}_${SLOT}.mp4; cp "$SRC" "$OUT"; caption > ${OUT%.mp4}.caption.txt
    echo "KIND=text_reel"; echo "VOICE_OVER=1"; echo "FILES=$OUT"; echo "URLS=$RAW/$OUT"; echo "CAPTION_FILE=${OUT%.mp4}.caption.txt"; echo "MARK=reel:$D:$TOPIC:$SLOT"; echo "STORY_URL=$RAW/$OUT"; exit 0
  fi
  echo "PRERENDERED_MISSING=$SRC (generating the Reel instead)"
fi
# 2) Owner's new Input-folder video (evening always looks; noon/morning only when the slot file sets input_video)
if [ -z "$FORCE_GEN" ] && { [ "$SLOT" = evening ] || [ -n "$WANT_INPUT" ]; }; then
  CUT=""; [ -n "$WANT_INPUT" ] && { CUT=0; [ -n "$AFTER" ] && CUT=$(date -d "$AFTER" +%s); }
  [ "$SLOT" != evening ] && [ -z "$CUT" ] && CUT=0
  VID=$(find_input "$CUT")
  if [ -n "$VID" ]; then
    if [ "$2" = vo-lines ]; then echo "NO_VO_NEEDED=input_video ($VID; run bash engine/slot.sh $SLOT)"; exit 0; fi
    post_input "$VID"; exit 0
  fi
  [ -n "$WANT_INPUT" ] && echo "FALLBACK=no_new_input_video (generating the topic Reel instead)"
fi
# 3) Generated Reel (never a poster or carousel)
gen_reel "$2"
