"""Pick the topic for an auto-made Reel. Usage: pick_topic.py <slot_topics.txt> <date> <slot>
Prints the queue topic slug (e.g. 02_seal) or QUEUE_EMPTY.
- A slot that already has a topic today keeps it (a re-run of the same slot).
- Never a topic whose service was already posted today, by an uploaded video or an auto-made Reel (owner's rule: no repeat on one day).
- Among the rest, the topic used longest ago (never-used first), so all services rotate."""
import glob, os, sys
lines = [l.split() for l in open(sys.argv[1], encoding='utf-8') if len(l.split()) >= 3] if os.path.exists(sys.argv[1]) else []
day, slot = sys.argv[2], sys.argv[3]
topics = sorted(os.path.basename(f)[:-5] for f in glob.glob('queue/*.json'))
# words in a service name (from an uploaded video's mark, e.g. "jersey_printing") that mean the same topic
ALIAS = {'calendar': ['calendar'], 'seal': ['seal', 'stamp'], 'flex_led': ['flex', 'led', 'board'],
         'nri_gift': ['gift', 'nri', 'mug'], 'tshirt_jersey': ['tshirt', 't-shirt', 'jersey'],
         'student_project': ['project', 'binding', 'student', 'thesis'], 'festival_notice': ['festival', 'notice', 'utsav'],
         'logo_branding': ['logo', 'branding'], 'social_media': ['social', 'design_video'],
         'flag_printing': ['flag'], 'memento': ['memento', 'momento', 'trophy'], 'paper_bag': ['paper_bag', 'bag'],
         'wedding_card': ['wedding', 'invitation'], 'visiting_card': ['visiting', 'business_card']}
def key(t): return t.split('_', 1)[1] if '_' in t else t
def same(topic, service):
    if topic == service: return True
    words = ALIAS.get(key(topic), [key(topic)])
    return any(w in service.lower() for w in words)
for d, s, t in (l[:3] for l in lines):
    if d == day and s == slot and t in topics: print(t); sys.exit(0)
today = [t for d, s, t in (l[:3] for l in lines) if d == day]
free = [t for t in topics if not any(same(t, x) for x in today)]
if not free: print('QUEUE_EMPTY'); sys.exit(0)
last = {t: max([d for d, s, x in (l[:3] for l in lines) if same(t, x)] or ['0000']) for t in free}
print(min(free, key=lambda t: (last[t], topics.index(t))))
