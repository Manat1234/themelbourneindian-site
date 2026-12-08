#!/usr/bin/env python3
"""Rebuilt 8 Dec 2026 after the workspace reset.
Copies the desk site.json to the sync file, leaving out any article that the
publish queue is still holding (an entry with done:false, or a notBefore time
that has not passed). Usage: queue_filter.py <site.json> <out.json>"""
import json, sys, datetime
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src))
try:
    q = json.load(open('/home/claude/dir/publish_queue.json')).get('queue', [])
except FileNotFoundError:
    q = []
now = datetime.datetime.now(datetime.timezone.utc)
held = set()
for e in q:
    nb = e.get('notBefore')
    if not e.get('done') or (nb and datetime.datetime.fromisoformat(nb.replace('Z', '+00:00')) > now):
        held.add(e['slug'])
d['articles'] = [a for a in d['articles'] if a['slug'] not in held]
# keep the liveAt release times already on the website (set when queued stories were released)
try:
    repo = json.load(open('/home/claude/themelbourneindian-site/data/site.json'))
    live = {a['slug']: a['liveAt'] for a in repo['articles'] if a.get('liveAt')}
except Exception:
    live = {}
for e in q:
    if e.get('liveAt'): live[e['slug']] = e['liveAt']
for a in d['articles']:
    if a['slug'] in live and not a.get('liveAt'): a['liveAt'] = live[a['slug']]
json.dump(d, open(out, 'w'), ensure_ascii=False)
print(f"kept {len(d['articles'])} articles, held {len(held)}")
