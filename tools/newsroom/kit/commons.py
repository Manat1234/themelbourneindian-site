#!/usr/bin/env python3
"""Wikimedia Commons helper (retries on 429).
  commons.py search "<query>" [n]        -> file titles
  commons.py cat "Category:Name"          -> files and subcategories
  commons.py info "File:Name.jpg" [...]   -> licence, author, date, size, description, credit
  commons.py dl <outdir> [width] "File:Name.jpg" [...]  -> downloads (default width 1920)"""
import json, sys, time, urllib.parse, urllib.request, os, re, html
UA = {'User-Agent': 'TheMelbourneIndian-newsroom/1.0 (news@themelbourneindian.com.au)'}
API = 'https://commons.wikimedia.org/w/api.php?'
def get(url, raw=False):
    for i in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            return r if raw else json.loads(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503): time.sleep(8 * (i + 1)); continue
            raise
    raise SystemExit('gave up (rate limited): ' + url)
def strip(s): return html.unescape(re.sub('<[^>]+>', '', s or '')).strip()
cmd = sys.argv[1]
if cmd == 'search':
    n = sys.argv[3] if len(sys.argv) > 3 else '30'
    d = get(API + urllib.parse.urlencode({'action': 'query', 'list': 'search', 'srnamespace': 6, 'srlimit': n, 'format': 'json', 'srsearch': sys.argv[2]}))
    for r in d['query']['search']: print(r['title'])
elif cmd == 'cat':
    d = get(API + urllib.parse.urlencode({'action': 'query', 'list': 'categorymembers', 'cmtitle': sys.argv[2], 'cmlimit': 200, 'format': 'json'}))
    for r in d['query']['categorymembers']: print(r['title'])
elif cmd == 'info':
    for t in sys.argv[2:]:
        d = get(API + urllib.parse.urlencode({'action': 'query', 'titles': t, 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata', 'format': 'json'}))
        for p in d['query']['pages'].values():
            ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata', {})
            g = lambda k: strip(md.get(k, {}).get('value'))
            print(json.dumps({'title': t, 'w': ii.get('width'), 'h': ii.get('height'), 'licence': g('LicenseShortName'),
                'licence_url': g('LicenseUrl'), 'artist': g('Artist'), 'credit': g('Credit'), 'date': g('DateTimeOriginal') or g('DateTime'),
                'desc': g('ImageDescription')[:400], 'restrictions': g('Restrictions'), 'page': ii.get('descriptionurl')}, ensure_ascii=False))
        time.sleep(1)
elif cmd == 'dl':
    out = sys.argv[2]; args = sys.argv[3:]; w = 1920
    if args and args[0].isdigit(): w = int(args[0]); args = args[1:]
    os.makedirs(out, exist_ok=True)
    for t in args:
        d = get(API + urllib.parse.urlencode({'action': 'query', 'titles': t, 'prop': 'imageinfo', 'iiprop': 'url|mime', 'iiurlwidth': w, 'format': 'json'}))
        ii = list(d['query']['pages'].values())[0]['imageinfo'][0]
        url = ii.get('thumburl') or ii['url']
        data = get(url, raw=True)
        if data[:15].lower().startswith(b'<!doctype') or data[:5] == b'<html': raise SystemExit('got HTML not an image: ' + t)
        fn = re.sub(r'[^A-Za-z0-9._-]+', '_', t.split(':', 1)[1])
        open(os.path.join(out, fn), 'wb').write(data); print('saved', fn, len(data)); time.sleep(2)
