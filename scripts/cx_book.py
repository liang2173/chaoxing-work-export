# -*- coding: utf-8 -*-
"""单份作业成册：文字+图按原位插回 DOCX。"""
import json
import os
import io
import sys
import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = sys.argv[2] if len(sys.argv) > 2 else os.getcwd()
NAME = sys.argv[1] if len(sys.argv) > 1 else 'homework'
PREFIX = sys.argv[3] if len(sys.argv) > 3 else ''
QS = json.load(open(os.path.join(BASE, '题目结构', NAME + '.json'), encoding='utf-8'))
IMG = os.path.join(BASE, '图片', NAME)
OUT = os.path.join(BASE, PREFIX + NAME + '.docx')

def clean(t):
    return t


def ow(s):
    return sum(1 if ord(ch) > 0x2E7F else 0.5 for ch in s)


doc = Document()
st = doc.styles['Normal']
st.font.name = '宋体'
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia', '宋体')
for sec in doc.sections:
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.2)
    sec.left_margin = Cm(2.4)
    sec.right_margin = Cm(2.4)

t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run((PREFIX.rstrip('_') + '　' if PREFIX else '') + NAME)
r.bold = True
r.font.size = Pt(16)
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
total = sum(float(q['score'] or 0) for q in QS)
if not total:
    tf = os.path.join(BASE, '题目结构', NAME + '_total.txt')
    if os.path.exists(tf):
        tv = open(tf, encoding='utf-8').read().strip()
        if tv:
            total = float(tv)
r = sub.add_run('共%d题' % len(QS) + ('　满分%g分' % total if total else '')
                + '　导出自学习通整页（文字与图片零切割）')
r.font.size = Pt(9)
r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
note = doc.add_paragraph()
r = note.add_run('说明：答案与解析来自平台；待批阅题为平台提供的参考答案。'
                 '图片按网页原位插入。')
r.font.size = Pt(9)
r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
WN = os.path.join(BASE, '题目结构', NAME + '_worknote.txt')
WN_TEXT = open(WN, encoding='utf-8').read().strip() if os.path.exists(WN) else ''
if WN_TEXT:
    p = doc.add_paragraph()
    r = p.add_run('作业说明：')
    r.bold = True
    for ln in WN_TEXT.split('\n'):
        if ln.strip():
            doc.add_paragraph().add_run(ln.strip())


def add_segs(segs, prefix=None):
    """segments: str / {img:n}；文字按换行分段，图独立段插入。"""
    pending_prefix = prefix
    for s in segs:
        if isinstance(s, dict):
            fn = os.path.join(IMG, 'img%d.png' % s['img'])
            w, hgt = Image.open(fn).size
            width_cm = 10.0
            if width_cm * hgt / w > 12:
                width_cm = 12.0 * w / hgt
            if w / (width_cm / 2.54) < 220:
                width_cm = w / 220 * 2.54
            width = Cm(width_cm)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(fn, width=width)
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            rr = cap.add_run('（图%d）' % s['img'])
            rr.font.size = Pt(8)
            rr.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
        else:
            lines = [x for x in clean(s).split('\n')
                     if x.strip() and not re.match(r'^[一二三四五六七八九十]+、\S{0,10}题$', x.strip())]
            for ln in lines:
                p = doc.add_paragraph()
                if pending_prefix:
                    rr = p.add_run(pending_prefix)
                    rr.bold = True
                    pending_prefix = None
                p.add_run(ln.strip())


for q in QS:
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(10)
    h.paragraph_format.keep_with_next = True
    r = h.add_run('%d. （%s%s）' % (q['no'], q['type'],
                                  '，%s分' % q['score'] if q['score'] else ''))
    r.bold = True
    r.font.size = Pt(11)
    add_segs(q['body'])
    if q.get('shared_note'):
        p = doc.add_paragraph()
        p.add_run(clean(q['shared_note']))
    opts = [clean(o) for o in q['options']]
    if opts:
        mw = max(ow(o) for o in opts)
        cols = 4 if mw <= 6 else (2 if mw <= 19 else 1)
        stops = [Cm((16.2 - 0.75) * i / cols) for i in range(1, cols)]
        for i in range(0, len(opts), cols):
            row = opts[i:i + cols]
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.line_spacing = 0.95
            p.paragraph_format.space_after = Pt(0)
            for s in stops:
                p.paragraph_format.tab_stops.add_tab_stop(s)
            p.add_run('\t'.join(row))
    for sq in q.get('subquestions', []):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.75)
        p.add_run(clean(sq))
    for g in q.get('gestalt', []):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.75)
        p.add_run(clean(g['no'] + '　' + '　'.join(g['options'])))
    if not q['body'] and WN_TEXT:
        p = doc.add_paragraph()
        p.add_run('（题干见上方作业说明）')
    label = '正确答案：' if q['no'] <= 18 else '参考答案：'
    raw = [x.strip() for x in q['answer'].split('\n') if x.strip()]
    ans_lines = []
    pend = None
    for x in raw:
        if re.match(r'^\(\d+\)$', x):
            if pend:
                ans_lines.append(pend)
            pend = x
        elif pend:
            ans_lines.append(pend + ' ' + x)
            pend = None
        else:
            ans_lines.append(x)
    if pend:
        ans_lines.append(pend)
    short_num = (len(ans_lines) >= 2 and
                 all(re.match(r'^\(\d+\)\s*\S', x) for x in ans_lines))
    cols = 0
    if q['answer'] and short_num:
        mw = max(ow(x) for x in ans_lines)
        cols = 3 if mw <= 12 else (2 if mw <= 20 else 0)
    if cols:
        p = doc.add_paragraph()
        r = p.add_run(label)
        r.bold = True
        stops = [Cm((16.2 - 0.75) * i / cols) for i in range(1, cols)]
        for i in range(0, len(ans_lines), cols):
            row = ans_lines[i:i + cols]
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.space_after = Pt(2)
            for s in stops:
                p.paragraph_format.tab_stops.add_tab_stop(s)
            p.add_run('\t'.join(row))
    elif q['answer']:
        add_segs(['\n'.join(ans_lines)], prefix=label)
    else:
        p = doc.add_paragraph()
        r = p.add_run(label)
        r.bold = True
        p.add_run('平台未公布')
    if q['analysis']:
        add_segs(q['analysis'], prefix='答案解析：')
    if q['knowledge']:
        p = doc.add_paragraph()
        r = p.add_run('知识点：')
        r.bold = True
        p.add_run('、'.join(clean(k) for k in q['knowledge']))

doc.save(OUT)
print('saved', OUT)
print('paragraphs', len(doc.paragraphs))
