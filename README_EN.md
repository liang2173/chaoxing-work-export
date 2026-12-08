# Chaoxing Work Export

[![CI](https://github.com/liang2173/chaoxing-work-export/actions/workflows/ci.yml/badge.svg)](https://github.com/liang2173/chaoxing-work-export/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

[中文](README.md) · English

Turn a Chaoxing (学习通) assignment review page into a **print-ready booklet**: text in DOM order, images put back where they stood, answers and analyses preserved. No OCR, no re-flowing, no rewriting.

---

## What it solves

Reading assignments online is painful in three ways: one screen at a time, images split across page breaks, and a question and its answer that never land on the same sheet when printed.

This tool **dumps the whole page's HTML from the browser**, then parses it locally. Because the source is the original DOM, text order, image placement and answer structure are already correct — the exporter only has to *restore*, never *guess*.

## Pipeline

```
Capture (browser) → Parse → Extract structure → Fetch images in place → Build DOCX → Convert to PDF
```

| Stage | Script | What it does |
| --- | --- | --- |
| 1 Capture | Browser console | Packs `outerHTML` + `cookie` into a JSON download |
| 2 Parse | `scripts/cx_parse.py` | JSON → HTML + `cookie.txt` |
| 3 Extract | `scripts/cx_extract.py` | `HTMLParser` state machine → question-structure JSON + image slots |
| 4 Fetch | `scripts/cx_imgs.py` | Downloads each slot with cookie and referer, skips cached files |
| 5 Build | `scripts/cx_book.py` | python-docx booklet, columns computed from measured text width |
| 6 PDF | Word COM | `SaveAs2(path, 17)`, opened read-only to avoid instance conflicts |

For batches, `scripts/cx_batch.py` chains stages 2–5 over a list of assignments.

## Layout

```
chaoxing-work-export/
├── SKILL.md                  # Agent-facing skill spec: workflow, conventions, acceptance
├── references/
│   ├── capture.md            # Entry URLs, console snippet, pitfalls
│   ├── layout.md             # Column thresholds, image dpi, numbering rules
│   └── pitfalls.md           # Verified dead ends
├── scripts/
│   ├── cx_parse.py           # Page JSON → HTML + cookie
│   ├── cx_extract.py         # HTML → question structure with {img:n} slots
│   ├── cx_imgs.py            # Slot-addressed image fetcher (cookie + referer)
│   ├── cx_book.py            # DOCX builder
│   └── cx_batch.py           # Batch pipeline
└── requirements.txt
```

At runtime it maintains three working directories — `原始HTML/`, `题目结构/`, `图片/` — and writes `<name>.docx`. All of them are gitignored.

## Quick start

Requirements: Windows (the PDF step relies on Word COM), Python 3.10+, and a **logged-in desktop browser** (headless sessions do not share the login state).

```bash
pip install -r requirements.txt

# 1) Run the console snippet on the review page to drop KEY.json (see references/capture.md)
# 2) Single assignment
python scripts/cx_parse.py   homework  ./work
python scripts/cx_extract.py homework  ./work
python scripts/cx_imgs.py    homework  ./work
python scripts/cx_book.py    homework  ./work

# 3) Batch (key = filename of the captured JSON, without extension)
python scripts/cx_batch.py ./work hw1=KEY1 hw2=KEY2
```

## Design notes

- **Zero re-flow.** Stem, options, answers and analyses are emitted in DOM order; images are held as `{img:n}` slots and inserted back where they were.
- **No OCR.** Text comes verbatim from the platform; images are only rescaled, never redrawn.
- **No invention.** If the platform publishes no answer, the booklet says so instead of guessing.
- **Numbering.** Circled numerals quoted from the platform are preserved, because they act as a second-level index inside answers; self-authored lists use `(1)(2)` so the two levels never collide.
- **Paper economy.** Column count (4 / 2 / 1) is chosen from measured display width — CJK counts as 1, ASCII as 0.5 — and images are sized against a 220 dpi floor so print stays sharp.
- **One place for knobs.** Every layout threshold lives at the top of `cx_book.py` and its option/answer/image branches.
- **Safe writes.** If the target docx is open in Word, it is opened read-only and saved to a new path; the original is never overwritten.

## Known limits

- Needs a **logged-in desktop browser**; headless or isolated profiles cannot see the session.
- Assignment parameters live in the list page's `li` data attributes, not in `href`. Use the `work/view` deep link — `work/task` opens a new window and misplaces the download context.
- Do not run a localhost receiver for `outerHTML`: the browser's local-network permission gate blocks it (verified dead end).
- The download directory follows the browser setting and may not be `~/Downloads`; set `CX_DL_DIR` or verify with one sample before batching.
- The image host occasionally resets the connection (`10054`); retry once, then fall back to the local cache. A file counts as cached only when it exists and exceeds 1000 bytes.
- Only content **already rendered on the page** is exported. No paywall or permission control is bypassed.

## Privacy and compliance

- This repository ships **no captured data**: no cookies, no page HTML, no question JSON, no images, and no course or personal information.
- `cookie.txt`, `原始HTML/`, `题目结构/`, `图片/`, `*.docx` and `*.pdf` are all gitignored, so a local run cannot be committed by accident.
- Use it only to **archive assignments you submitted yourself**. Respect the platform's terms of service and the copyright of course material; do not redistribute other people's slides, answers or exam papers.

## License

MIT — see [LICENSE](LICENSE).
