#!/usr/bin/env python3
"""Rebuild /home/claude/dir/publish_queue.json and /home/claude/newsroom/manifest.json from the website's data/site.json
(used after a workspace reset). Usage: rebuild_state.py <repo data/site.json>"""
import json, os, sys, datetime
d = json.load(open(sys.argv[1])); now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
os.makedirs('/home/claude/dir', exist_ok=True); os.makedirs('/home/claude/newsroom/assets/news-images', exist_ok=True)
qp = '/home/claude/dir/publish_queue.json'
if not os.path.exists(qp):
    q = [{'slug': a['slug'], 'done': True, 'approvedAt': a.get('approvedAt'), 'liveAt': a.get('liveAt'), 'note': f'rebuilt {now} after workspace reset'} for a in d['articles']]
    json.dump({'queue': q}, open(qp, 'w'), ensure_ascii=False, indent=1); print('queue', len(q))
mp = '/home/claude/newsroom/manifest.json'
if not os.path.exists(mp):
    m = []
    for a in d['articles']:
        im = a.get('image') or {}
        if im.get('sourceUrl') or im.get('assetId'):
            m.append({'file': None, 'sourceUrl': im.get('sourceUrl'), 'credit_line': im.get('credit'), 'licence': im.get('licence'), 'asset_id': im.get('assetId'), 'used_in': [a['slug']], 'note': 'rebuilt from site.json'})
    json.dump(m, open(mp, 'w'), ensure_ascii=False, indent=1); print('manifest', len(m))
