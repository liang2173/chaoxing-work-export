# -*- coding: utf-8 -*-
"""从学习通整页 HTML 提取题目结构：文字按 DOM 序，图片原位占位 {img:n}。"""
import json
import os
import re
import io
import sys
from html.parser import HTMLParser

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = sys.argv[2] if len(sys.argv) > 2 else os.getcwd()
D = os.path.join(BASE, '原始HTML')
OUT = os.path.join(BASE, '题目结构')
os.makedirs(OUT, exist_ok=True)
h = open(os.path.join(D, (sys.argv[1] if len(sys.argv) > 1 else 'homework') + '.html'), encoding='utf-8').read()
NAME = sys.argv[1] if len(sys.argv) > 1 else 'homework'

IMG_URLS = []
SUP = {'0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵',
       '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹', '-': '⁻', '+': '⁺'}
SUB = {'0': '₀', '1': '₁', '2': '₂', '3': '₃', '4': '₄', '5': '₅',
       '6': '₆', '7': '₇', '8': '₈', '9': '₉', '-': '₋', '+': '₊'}
WORK_NOTE = ''


def img_idx(src):
    if src.startswith('//'):
        src = 'https:' + src
    if src not in IMG_URLS:
        IMG_URLS.append(src)
    return IMG_URLS.index(src) + 1


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.questions = []
        self.cur = None
        self.target = None      # body / option / answer / analysis / knowledge
        self.buf = []
        self.segs = []          # for body/analysis: text + img segments
        self.opt_buf = []

    def cls(self, attrs):
        return dict(attrs).get('class', '') or ''

    def nearest(self, *names):
        for tag, c in reversed(self.stack):
            for n in names:
                if n in c:
                    return n
        return None

    def flush_text(self):
        t = ''.join(self.buf).replace('\xa0', ' ')
        t = re.sub(r'[ \t]+', ' ', t)
        self.buf = []
        return t

    def push_seg_text(self):
        t = self.flush_text()
        if t.strip():
            if self.segs and isinstance(self.segs[-1], str):
                self.segs[-1] += t
            else:
                self.segs.append(t)

    def handle_starttag(self, tag, attrs):
        c = self.cls(attrs)
        self.stack.append((tag, c))
        if tag == 'div' and 'questionLi' in c:
            self.cur = {'no': None, 'type': '', 'score': '', 'body': [],
                        'options': [], 'subquestions': [], 'shared_note': '',
                        'gestalt': [], 'answer': '', 'analysis': [], 'knowledge': []}
            self.questions.append(self.cur)
            self.target = None
            self.segs = []
        if tag == 'img' and self.target in ('body', 'analysis') and not self.nearest('stuAnswerContent'):
            src = dict(attrs).get('src', '')
            if src and 'popClose' not in src:
                n = img_idx(src)
                self.push_seg_text()
                self.segs.append({'img': n})
        if tag == 'br':
            if self.target in ('body', 'analysis', 'option', 'answer'):
                self.buf.append('\n')
        if tag == 'p' and self.target in ('body', 'analysis', 'answer', 'subq', 'worknote'):
            self.buf.append('\n')
        if tag == 'li' and 'mark_letter' in (self.nearest('mark_letter') or '') and self.target == 'option':
            t = self.flush_text()
            if t.strip():
                self.cur['options'].append(t.strip())
            self.opt_buf = []
        if tag == 'span' and 'qtContent' in c:
            self.target = 'body'
            self.segs = self.cur['body']
            self.buf = []
        if tag == 'ul' and 'mark_letter' in c:
            self.target = 'option'
            self.buf = []
        if tag in ('span', 'dd', 'p') and 'rightAnswerContent' in c:
            self.target = 'answer'
            self.buf = []
        if tag in ('span', 'i') and 'qtAnalysis' in c:
            self.target = 'analysis'
            self.segs = self.cur['analysis']
            self.buf = []
        if tag == 'a' and self.nearest('knowledgeList'):
            self.target = 'knowledge'
            self.buf = []
        if tag == 'div' and 'order_answer' in c:
            self.target = 'subq'
            self.buf = []
        if tag == 'p' and 'B-info' in c:
            self.target = 'note'
            self.buf = []
        if tag == 'div' and 'pcon' in c:
            self.target = 'worknote'
            self.buf = []
        if tag == 'dl' and 'gestalt_row' in c:
            self.g_row = {'no': '', 'options': []}
            self.g_phase = None
            self.target = 'gopt'
            self.buf = []
        if tag == 'dt' and self.target == 'gopt':
            self.g_phase = 'no'
            self.buf = []
        if tag == 'dd' and self.target == 'gopt':
            self.g_phase = 'opt'
            self.buf = []
        if tag == 'dd' and 'gestalt_max' in c and self.nearest('colorGreen'):
            self.target = 'answer'
            self.buf = []
        if tag == 'span' and 'gestalt_fill' in c and self.target == 'answer':
            self.buf.append(' ')
        if tag == 'div' and 'analysis' in c.split() and self.target is None and self.cur:
            self.target = 'analysis'
            self.segs = self.cur['analysis']
            self.buf = []

    def handle_endtag(self, tag):
        # pop until matching tag
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                popped = self.stack[i:]
                del self.stack[i:]
                break
        else:
            popped = []
        pc = [c for t, c in popped]
        if any('qtContent' in c for c in pc) and self.target == 'body':
            self.push_seg_text()
            self.target = None
        if any('mark_letter' in c for c in pc) and self.target == 'option':
            t = self.flush_text()
            if t.strip():
                self.cur['options'].append(t.strip())
            self.target = None
        if any('rightAnswerContent' in c for c in pc) and self.target == 'answer':
            t = re.sub(r'[ \t]+', ' ', self.flush_text())
            t = '\n'.join(x.strip() for x in t.split('\n') if x.strip())
            self.cur['answer'] = (self.cur['answer'] + '\n' + t) if self.cur['answer'] else t
            self.target = None
        if any('qtAnalysis' in c for c in pc) and self.target == 'analysis':
            self.push_seg_text()
            self.target = None
        if any('knowledgeList' in c for c in pc) and self.target == 'knowledge':
            t = self.flush_text().strip()
            if t:
                self.cur['knowledge'].append(t)
            self.target = None
        if any('order_answer' in c for c in pc) and self.target == 'subq':
            t = re.sub(r'\s+', ' ', self.flush_text()).strip()
            if t:
                self.cur['subquestions'].append(t)
            self.target = None
        if any('B-info' in c for c in pc) and self.target == 'note':
            self.cur['shared_note'] = re.sub(r'\s+', ' ', self.flush_text()).strip()
            self.target = None
        if any('pcon' in c for c in pc):
            global WORK_NOTE
            WORK_NOTE = re.sub(r'[ \t]+', ' ', self.flush_text()).strip()
            self.target = None
        if tag == 'dt' and self.target == 'gopt' and self.g_phase == 'no':
            self.g_row['no'] = self.flush_text().strip()
        if tag == 'dd' and self.target == 'gopt' and self.g_phase == 'opt':
            t = re.sub(r'\s+', ' ', self.flush_text()).strip()
            if t:
                self.g_row['options'].append(t)
        if tag == 'dl' and any('gestalt_row' in c for c in pc):
            self.cur['gestalt'].append(self.g_row)
            self.target = None
        if any('gestalt_max' in c for c in pc) and self.target == 'answer':
            t = re.sub(r'\s+', ' ', self.flush_text()).strip()
            self.cur['answer'] = (self.cur['answer'] + '\n' + t) if self.cur['answer'] else t
            self.target = None
        if tag == 'div' and any('analysis' in c.split() for c in pc) and self.target == 'analysis':
            self.push_seg_text()
            self.target = None
        if tag == 'h3' and self.cur and self.cur['no'] is None:
            pass

    def handle_data(self, data):
        if self.target == 'worknote':
            self.buf.append(data)
            return
        if self.cur is None:
            return
        if any(t == 'i' and 'custom-style' in c and 'qtAnalysis' not in c
               for t, c in self.stack):
            return
        if any(t == 'sup' for t, c in self.stack):
            data = ''.join(SUP.get(ch, ch) for ch in data)
        elif any(t == 'sub' for t, c in self.stack):
            data = ''.join(SUB.get(ch, ch) for ch in data)
        if self.target:
            self.buf.append(data)
        elif self.stack and any('mark_name' in c for t, c in self.stack):
            # question number + type header text
            m = re.match(r'\s*(\d+)\.\s*$', data)
            if m:
                self.cur['no'] = int(m.group(1))
            m2 = re.search(r'\(([^,，]+)[,，]\s*([\d.]+)分\)', data)
            if m2:
                self.cur['type'] = m2.group(1).strip()
                self.cur['score'] = m2.group(2)
            else:
                m3 = re.search(r'\(([^)]+)\)', data)
                if m3 and not self.cur['type']:
                    self.cur['type'] = m3.group(1).strip()


p = P()
p.feed(h)
qs = p.questions
for q in qs:
    for k in ('body', 'analysis'):
        q[k] = [s for s in q[k] if not (isinstance(s, str) and not s.strip())]
    if isinstance(q['answer'], str):
        q['answer'] = q['answer'].strip()

json.dump(qs, open(os.path.join(OUT, NAME + '.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
json.dump(IMG_URLS, open(os.path.join(OUT, NAME + '_图url.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
open(os.path.join(OUT, NAME + '_worknote.txt'), 'w', encoding='utf-8').write(WORK_NOTE)
mt = re.search(r'满分:\s*(\d+)', h)
open(os.path.join(OUT, NAME + '_total.txt'), 'w', encoding='utf-8').write(mt.group(1) if mt else '')

print('questions:', len(qs))
from collections import Counter
print(Counter(q['type'] for q in qs))
print('imgs placed:', sum(1 for q in qs for s in q['body'] + q['analysis'] if isinstance(s, dict)))
print('img urls:', len(IMG_URLS))
missing_ans = [q['no'] for q in qs if not q['answer']]
print('no answer:', missing_ans)


def render(segs):
    out = []
    for s in segs:
        out.append('[IMG%d]' % s['img'] if isinstance(s, dict) else s)
    return ''.join(out)


for q in qs[:2] + [q for q in qs if q['no'] == 26]:
    print('---', q['no'], q['type'], q['score'])
    print('body:', render(q['body'])[:300])
    print('opts:', q['options'])
    print('ans:', q['answer'][:120])
    print('analysis:', render(q['analysis'])[:200])
