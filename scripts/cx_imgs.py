# -*- coding: utf-8 -*-
"""按提取器的图位编号下载题目图（不含我的答案照片）。"""
import os
import json
import io
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = sys.argv[2] if len(sys.argv) > 2 else os.getcwd()
NAME = sys.argv[1] if len(sys.argv) > 1 else 'homework'
D = os.path.join(BASE, '原始HTML')
IMG = os.path.join(BASE, '图片', NAME)
os.makedirs(IMG, exist_ok=True)
urls = json.load(open(os.path.join(BASE, '题目结构', NAME + '_图url.json'), encoding='utf-8'))
c = open(os.path.join(D, 'cookie.txt'), encoding='utf-8').read()
print('question imgs:', len(urls))
for i, u in enumerate(urls, 1):
    if u.startswith('//'):
        u = 'https:' + u
    fn = os.path.join(IMG, 'img%d.png' % i)
    if os.path.exists(fn) and os.path.getsize(fn) > 1000:
        print(i, 'cached', os.path.getsize(fn), 'bytes')
        continue
    req = urllib.request.Request(u, headers={
        'Cookie': c,
        'Referer': 'https://mooc1.chaoxing.com/',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0.0.0',
    })
    data = urllib.request.urlopen(req, timeout=30).read()
    fn = os.path.join(IMG, 'img%d.png' % i)
    open(fn, 'wb').write(data)
    print(i, len(data), 'bytes', u[-44:])
