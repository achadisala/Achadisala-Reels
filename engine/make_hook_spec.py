"""Main-slot topic JSON -> spec.json for funny/engine/funny_reel.py (fast hook opening, 24 Dec 2026).
Usage: make_hook_spec.py queue/<topic>.json <workdir>
Optional topic key "props": {"a": "3 problem emoji", "react": "1 face", "b": "2 solution emoji"} (see funny/engine/emoji/SOURCE.txt); else picked by topic name."""
import json, os, sys, zlib
t = json.load(open(sys.argv[1], encoding='utf-8')); slug = os.path.basename(sys.argv[1])[:-5]; h = zlib.crc32(slug.encode())
P = [('calendar', '📅 🏪 😡|😡|📆 📣'), ('diar', '📅 🎁 ❓|😱|📔 🎁'), ('house_name', '🏠 📦 ❓|😱|🏡 ✨'), ('memento', '🥇 🎤 ❌|😱|🏆 ✨'), ('scratch', '🏪 📣 ❓|😭|🎟️ 🎉'),
     ('discount', '🚶 🏪 💔|😭|🎟️ 🤝'), ('gst', '🧾 🔍 😨|😱|🧾 ✅'), ('bill_book', '🧾 💸 ❓|😱|🧾 💰'), ('receipt', '💸 🧾 ❓|🤔|🧾 ✅'), ('poetry', '📓 🖋️ 💔|😭|📚 ✨'), ('story', '📓 👴 💔|😭|📚 ✨'),
     ('label', '🫙 🏪 ❓|🤔|🏷️ ⭐'), ('visiting', '📞 📄 ❌|😱|📇 📞'), ('cover', '📄 ❓ 🏢|🤔|💌 ✅'), ('linen', '🛏️ 🧺 🏃|😱|🛏️ ✨'), ('hospital', '🏥 📁 ❓|😱|📁 ✅'), ('op_card', '🏥 📄 ❌|😱|🪪 ✅'),
     ('video', '📱 📉 🙄|😭|🎬 🚀'), ('biodata', '💼 📄 ❌|😭|📄 💯'), ('binding', '📚 📄 💨|😱|📒 💯'), ('student', '🕑 📚 💀|💀|📘 😴'), ('photostat', '📄 ❓ 🚌|😱|🖨️ ✅'), ('offset', '📰 📉 ❌|😱|🖨️ 📰'),
     ('screen', '👕 🧼 😭|😭|👕 ✨'), ('jersey', '⚽ 👕 ❓|🤣|👕 🏆'), ('tshirt', '👕 ❓ 😭|🤔|👕 😎'), ('wedding', '💍 💌 ❓|😱|💌 🤗'), ('badge', '🛕 👥 ❓|😱|🪪 🎉'), ('notice', '📰 ❌ 🛕|😱|📰 ✅'),
     ('flex', '🏪 📣 ❓|😱|🪧 🎉'), ('scroll', '🌙 🏪 👥|😭|💡 ✨'), ('board', '🏪 👥 ❓|😱|🪧 ✨'), ('seal', '🖋️ 📄 😰|😱|✅ 💼'), ('gift', '🎂 ✈️ 📱|😭|🎁 💝')]
a, re, b = next((v for k, v in P if k in slug), '❓ 🏪 😰|😱|✅ ✨').split('|')
LOOKS = [('room', 'home'), ('street_dark', 'street_glow'), ('inside_dim', 'inside_lit'), ('night_shop', 'glow_shop'), ('studio_dull', 'studio_lit'), ('build_dull', 'build_done'), ('play_dull', 'play_lit'), ('campus', 'shop')]
A, B = t.get('bg_2d') or LOOKS[6 if 'jersey' in slug else 7 if 'student' in slug else h % 6]; pu = t['punch']; who = ('man', 'woman') if h % 3 else ('woman', 'man')
spec = dict(style='2d', props=t.get('props') or dict(a=a, react=re, b=b), burst=h % 6, look=[(h // 7) % 6, (h // 11) % 6], service_line=t['cta_sub'] if len(t['cta_sub']) < 34 else t['cta_title'],
    scenes=[dict(hook=t['hook'][:2], say=' '.join(t['problem'])), dict(hook=[pu[0], (pu[1] + ' ' + pu[2]).strip()], say=pu[3] + ' നേരെ അച്ചടിശാലയിലേക്ക് വാ!'), dict(hook=[t['cta_title']], say='')],
    a=dict(bg=A, chars=[dict(who=who[0], expr='worried', pose='head', props=['sweat'], talk=True), dict(who=who[1], expr='shock', pose='up')]),
    b=dict(bg=B, chars=[dict(who=who[0], expr='happy', pose='up', props=['sparkle']), dict(who=who[1], expr='happy', pose='wave', talk=True)]))
if t.get('first'): who = tuple(t['first']); [c.update(who=w) for s in ('a', 'b') for c, w in zip(spec[s]['chars'], who)]  # optional: who speaks first
for k in ('look', 'burst'):  # optional outfit / hook colour override, so two Reels in a row differ
    if k in t: spec[k] = t[k]
os.makedirs(sys.argv[2], exist_ok=True); json.dump(spec, open(sys.argv[2] + '/spec.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
