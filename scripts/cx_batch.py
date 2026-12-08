# -*- coding: utf-8 -*-
"""批量管道：cx_batch.py <base> name=key ...
key 为浏览器下载落盘的整页 json 文件名（不含扩展名）。
下载目录搜索顺序：环境变量 CX_DL_DIR、~/Downloads；也可用 CX_DL_DIR 直接指定浏览器下载目录。
每份依次 parse→extract→imgs→book；图已缓存则跳过下载。"""
import sys
import runpy
import os
import shutil

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
T = os.path.dirname(os.path.abspath(__file__))
BASE = sys.argv[1]
D = os.path.join(BASE, '原始HTML')
os.makedirs(D, exist_ok=True)
DL = ([os.environ['CX_DL_DIR']] if os.environ.get('CX_DL_DIR') else [])
DL += [os.path.expanduser('~/Downloads')]
for arg in sys.argv[2:]:
    name, key = arg.split('=')
    src = next((os.path.join(d, key + '.json') for d in DL
                if os.path.exists(os.path.join(d, key + '.json'))), None)
    if not src:
        print('MISSING download json:', key, flush=True)
        continue
    shutil.copy(src, os.path.join(D, name + '.json'))
    for script in ('cx_parse.py', 'cx_extract.py', 'cx_imgs.py', 'cx_book.py'):
        sys.argv = [script, name, BASE]
        runpy.run_path(os.path.join(T, script), run_name='__main__')
    print('DONE', name, flush=True)
