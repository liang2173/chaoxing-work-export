# -*- coding: utf-8 -*-
import json, re, os, io, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = sys.argv[2] if len(sys.argv) > 2 else os.getcwd()
D = os.path.join(BASE, '原始HTML')
NAME = sys.argv[1] if len(sys.argv) > 1 else 'homework'
j = json.load(open(os.path.join(D, NAME + '.json'), encoding='utf-8-sig'))
h, c = j['h'], j['c']
open(os.path.join(D, NAME + '.html'), 'w', encoding='utf-8').write(h)
open(os.path.join(D, 'cookie.txt'), 'w', encoding='utf-8').write(c)
imgs = re.findall(r'<img[^>]+src="([^"]+)"', h)
print('html chars', len(h), '| cookie chars', len(c), '| img tags', len(imgs))
seen = []
for u in imgs:
    if u not in seen:
        seen.append(u)
print('unique imgs', len(seen))
for u in seen[:20]:
    print(' ', u[:120])
