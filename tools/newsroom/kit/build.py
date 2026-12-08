#!/usr/bin/env python3
"""Build published article objects from story modules and add them to site.json.
Usage: build.py <live site.json> <approvedAt Z> <img.json> <date YYYY-MM-DD> <desk_note> mod.py [mod.py ...]
- writes /home/claude/desk_snap/pub_<date>_<slug>.json (the desk document, = site article)
- writes /home/claude/tmi-hero/data/site.json (live file + new articles appended; existing slugs replaced)
- copies each web image to /home/claude/tmi-sportimg/assets/<assetId>.jpg
- copies originals to /home/claude/newsroom/assets/news-images/<sub>/ and appends to /home/claude/newsroom/manifest.json
img.json maps module stem -> {assetId, web, orig, sub, fn, alt, caption{en,hi,pa}, credit, licence, licence_url,
  restrictions, sourceUrl, photographer, depicts, verified_by, note}"""
import importlib.util, json, os, shutil, sys, datetime
live, approved, imgf, date, note = sys.argv[1:6]; mods = sys.argv[6:]
img = json.load(open(imgf))
site = json.load(open(live))
manp = '/home/claude/newsroom/manifest.json'
man = json.load(open(manp)) if os.path.exists(manp) else []
used = {e.get('sourceUrl') for e in man} | {(a.get('image') or {}).get('sourceUrl') for a in site['articles']}
os.makedirs('/home/claude/desk_snap', exist_ok=True); os.makedirs('/home/claude/tmi-sportimg/assets', exist_ok=True)
def load(p):
    spec = importlib.util.spec_from_file_location('m', p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
for p in mods:
    m = load(p); stem = os.path.splitext(os.path.basename(p))[0]; im = img[stem]
    if im['sourceUrl'] in used and not any(a['slug'] == m.SLUG for a in site['articles']):
        sys.exit(f'{stem}: photo already used on the site: {im["sourceUrl"]}')
    a = {
        'approvedAt': approved, 'approvedBy': 'publisher', 'byline': 'The Melbourne Indian newsroom',
        'created': approved, 'date': date, 'desk_note': note,
        'en': m.EN, 'hi': m.HI, 'pa': m.PA, 'featured': m.META.get('featured', False), 'figure': m.FIGURE,
        'image': {'addedAt': approved, 'addedBy': 'claude', 'alt': {'en': im['alt']}, 'assetId': im['assetId'],
                  'caption': im['caption'], 'credit': im['credit'], 'licence': im['licence'],
                  'sourceUrl': im['sourceUrl'], 'url': '/_blob/' + im['assetId']},
        'priority': m.META.get('priority', 7), 'related': m.RELATED, 'risk': m.META.get('risk', 'green'), 'risk_note': m.RISK,
        'section': m.META['section'], 'slug': m.SLUG, 'sources': m.SOURCES, 'status': 'published',
        'translations': {'hi': 'reviewed', 'pa': 'reviewed'}, 'type': m.META.get('type', 'news'), 'updated': approved}
    if m.META.get('expires'): a['expires'] = m.META['expires']  # ISO date/time after which the story leaves the front page (time-bound pieces)
    json.dump(a, open(f'/home/claude/desk_snap/pub_{date}_{m.SLUG}.json', 'w'), ensure_ascii=False)
    site['articles'] = [x for x in site['articles'] if x['slug'] != m.SLUG] + [a]
    shutil.copy(im['web'], f'/home/claude/tmi-sportimg/assets/{im["assetId"]}.jpg')
    if im.get('orig') and os.path.exists(im['orig']):
        d = f'/home/claude/newsroom/assets/news-images/{im["sub"]}'; os.makedirs(d, exist_ok=True); shutil.copy(im['orig'], os.path.join(d, im['fn']))
    man.append({'file': f'assets/news-images/{im["sub"]}/{im["fn"]}', 'subject': im['sub'], 'depicts': im['depicts'],
                'sourceUrl': im['sourceUrl'], 'photographer': im.get('photographer'), 'credit_line': im['credit'],
                'licence': im['licence'], 'licence_url': im.get('licence_url'), 'restrictions': im.get('restrictions'),
                'retrieved': approved, 'verified_by': im.get('verified_by'), 'asset_id': im['assetId'],
                'used_in': [m.SLUG], 'note': im.get('note')})
    print('built', m.SLUG)
json.dump(site, open('/home/claude/tmi-hero/data/site.json', 'w'), ensure_ascii=False)
json.dump(man, open(manp, 'w'), ensure_ascii=False, indent=1)
print('articles now', len(site['articles']))
