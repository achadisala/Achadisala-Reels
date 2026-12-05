#!/bin/bash
# Render the next unposted reel from queue/, commit it, and print the public URL and caption.
set -e
cd "$(dirname "$0")/.."
fc-list | grep -q Manjari || (apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq fonts-smc libraqm0 >/dev/null)
touch posted.txt
NEXT=$(for f in queue/*.json; do b=$(basename $f .json); grep -qx "$b" posted.txt || { echo $b; break; }; done)
[ -z "$NEXT" ] && { echo "QUEUE_EMPTY"; exit 0; }
D=$(TZ=Asia/Kolkata date +%F)
python3 engine/make_spec.py queue/$NEXT.json specs/$NEXT.json
python3 engine/reel.py specs/$NEXT.json reels/${D}_$NEXT.mp4
python3 - "$NEXT" > reels/${D}_$NEXT.caption.txt <<'PY'
import json,sys
t=json.load(open(f'queue/{sys.argv[1]}.json',encoding='utf-8'))
print(t['caption']+"\n\n🎁 Follow ചെയ്താൽ 5% OFF\n📲 WhatsApp: 94464 45151\n📍 അച്ചടിശാല, പാരിപ്പള്ളി, കൊല്ലം\n\n#achadisala #parippally #kollam #kerala #malayalam #printing "+t['tags'])
PY
echo "NEXT=$NEXT"
echo "VIDEO=reels/${D}_$NEXT.mp4"
echo "URL=https://raw.githubusercontent.com/achadisala/Achadisala-Reels/main/reels/${D}_$NEXT.mp4"
echo "CAPTION_FILE=reels/${D}_$NEXT.caption.txt"
