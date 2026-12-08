#!/usr/bin/env python3
"""Check a story module: structure, lengths, and that every number in EN also
appears in HI and PA (and vice versa). Usage: check.py <module.py> [...]"""
import importlib.util, re, sys, collections
NUM = re.compile(r'\d+(?:[.,]\d+)*')
def load(p):
    spec = importlib.util.spec_from_file_location('m', p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def texts(L):
    out = [L['headline'], L['dek']]
    for b in L['body']:
        if isinstance(b, str): out.append(b)
        elif 'h' in b: out.append(b['h'])
        elif 'note' in b: out.append(b['note'])
        elif 'ul' in b: out += b['ul']
    return out
def shape(L):
    return [('s' if isinstance(b, str) else ('ul%d' % len(b['ul']) if 'ul' in b else next(iter(b)))) for b in L['body']]
def nums(L): return collections.Counter(n.replace(',', '') for t in texts(L) for n in NUM.findall(t))
ok = True
for p in sys.argv[1:]:
    m = load(p); errs = []
    for k in ('SLUG', 'META', 'EN', 'HI', 'PA', 'FIGURE', 'SOURCES', 'RELATED', 'RISK'):
        if not hasattr(m, k): errs.append('missing ' + k)
    if not errs:
        if m.META.get('section') not in ('civic', 'community', 'business', 'sport', 'india', 'education', 'culture'): errs.append('bad section')
        if not re.fullmatch(r'[a-z0-9-]{10,120}', m.SLUG): errs.append('bad slug')
        se = shape(m.EN)
        for lang in ('HI', 'PA'):
            L = getattr(m, lang)
            if shape(L) != se: errs.append(f'{lang} body shape differs: {shape(L)} vs {se}')
            ne, nl = nums(m.EN), nums(L)
            if ne != nl: errs.append(f'{lang} numbers differ: EN-only {dict(ne - nl)} {lang}-only {dict(nl - ne)}')
        for lang in ('hi', 'pa'):
            if lang not in m.FIGURE: errs.append('FIGURE missing ' + lang)
        if len(m.EN['headline']) > 170: errs.append('headline long (%d)' % len(m.EN['headline']))
        if not m.SOURCES or not all(s.get('url') for s in m.SOURCES): errs.append('sources need urls')
    print(p, 'OK' if not errs else 'FAIL'); [print('  -', e) for e in errs]
    ok &= not errs
sys.exit(0 if ok else 1)
