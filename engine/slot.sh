#!/bin/bash
# Prepare today's Reel for one slot (noon or evening). OWNER VIDEOS ONLY: this script never makes posters, image posts,
# carousels or auto-generated videos. Each slot posts the oldest not-yet-posted video the owner uploaded to the Input folder
# (9:16 + 5% end card); if there is none it prints SKIP=no_new_input_video and the slot posts nothing.
# SKIP_VIDEO="<file name>[,<file name>...]" passes over videos (e.g. same topic as a Reel already posted today) for this run.
# Prints KIND=input_video, SOURCE=, FILES=, URLS= (public raw URLs on the CURRENT branch), CAPTION_FILE=WRITE_ONE, MARK=, STORY_URL=.
# Shared state lives in the project folder ($STATE: posted.txt, slot_topics.txt, replied.txt), because scheduled runs push to their own branch, not main.
# After publishing: bash engine/slot.sh mark '<MARK line>' '<slot>' '<service in English, e.g. flag printing>'
set -e
SLOT=$1
cd "$(dirname "$0")/.."
fc-list | grep -q Manjari || (apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq fonts-smc libraqm0 >/dev/null)
STATE=${STATE_DIR:-/mnt/project-files/automation/state}
mkdir -p "$STATE/queue"; touch "$STATE/posted.txt" "$STATE/today.txt" "$STATE/replied.txt"
if [ "$SLOT" = mark ]; then
  echo "$2" >> "$STATE/posted.txt"
  [ -n "$4" ] && echo "$(TZ=Asia/Kolkata date +%F) ${3:-slot} $(echo "$4" | tr ' ' '_')" >> "$STATE/slot_topics.txt"
  echo "MARKED=$2"; exit 0; fi
cp -n "$STATE"/queue/*.json queue/ 2>/dev/null || true
# Per-slot content written into the project folder overrides the repo copy (lets content change without a code merge)
mkdir -p queue/slots; cp "$STATE"/queue/slots/*.json queue/slots/ 2>/dev/null || true
D=$(TZ=Asia/Kolkata date +%F)
BR=$(git rev-parse --abbrev-ref HEAD)
RAW=https://raw.githubusercontent.com/achadisala/Achadisala-Reels/refs/heads/$BR
mkdir -p reels posts
SKIP=$(printf "%s" "$SKIP_VIDEO" | tr ',' '\n')
TOPIC=input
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
    echo "KIND=input_video"; echo "SOURCE=$VID"; echo "FILES=$OUT"; echo "URLS=$RAW/$OUT"; echo "CAPTION_FILE=WRITE_ONE"; echo "MARK=video:$n"
}
if [ "$2" = vo-lines ]; then echo "NO_VO_NEEDED=owner_videos_only"; exit 0; fi
VID=$(find_input "")
if [ -z "$VID" ]; then echo "SKIP=no_new_input_video (no new owner video in the Input folder: post nothing this slot)"; exit 0; fi
post_input "$VID"
