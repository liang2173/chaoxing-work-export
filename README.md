# 学习通作业题册导出 · Chaoxing Work Export

[![CI](https://github.com/liang2173/chaoxing-work-export/actions/workflows/ci.yml/badge.svg)](https://github.com/liang2173/chaoxing-work-export/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

中文 · [English](README_EN.md)

把学习通（超星）的作业 / 回顾页整页导出成一份**能打印的题册**：文字按网页原顺序、图片原位插回、平台给的答案与解析一并保留。不做 OCR，不重排题干，不做二创。

---

## 它解决什么问题

在线看题有三件事很难受：一页一屏来回翻、题目里的图被切到下一页、想打印时题干和答案永远不在同一张纸上。

这个工具的做法是：**在浏览器里把整页 HTML 原样落盘**，再在本地解析。因为拿到的是原始 DOM，文字顺序、图片位置、答案层级都是平台自己排好的，导出只需要"还原"，不需要"猜测"。

## 工作流

```
捕获（浏览器） → 解析 → 提取结构 → 按原位下图 → 成册 DOCX → 转 PDF
```

| 阶段 | 脚本 | 做什么 |
| --- | --- | --- |
| 1 捕获 | 浏览器控制台 | 把 `outerHTML` + `cookie` 打包成 JSON 下载到本地 |
| 2 解析 | `scripts/cx_parse.py` | JSON → HTML + `cookie.txt` |
| 3 提取 | `scripts/cx_extract.py` | HTMLParser 状态机 → 题目结构 JSON + 图位编号 |
| 4 下图 | `scripts/cx_imgs.py` | 带 Cookie / Referer 按原位下载，带缓存跳过 |
| 5 成册 | `scripts/cx_book.py` | python-docx 生成 DOCX，按宽度自动折算列数 |
| 6 转 PDF | Word COM | `SaveAs2(path, 17)`，只读打开避免实例冲突 |

批量时用 `scripts/cx_batch.py` 串起 2–5 步，逐份跑完。

## 目录结构

```
chaoxing-work-export/
├── SKILL.md                  # 面向 Agent 的技能说明（流程、约定、验收）
├── references/
│   ├── capture.md            # 捕获：入口 URL、控制台注入、操作坑
│   ├── layout.md             # 排版口径：列数阈值、缩图 dpi、序号规则
│   └── pitfalls.md           # 死路清单：哪些做法已验证走不通
├── scripts/
│   ├── cx_parse.py           # 整页 JSON → HTML + cookie
│   ├── cx_extract.py         # HTML → 题目结构（含图位 {img:n}）
│   ├── cx_imgs.py            # 按图位下载（Cookie + Referer）
│   ├── cx_book.py            # 成册 DOCX
│   └── cx_batch.py           # 批量管道
└── requirements.txt
```

运行时在工作目录下自动维护 `原始HTML/`、`题目结构/`、`图片/` 三个中间目录，产出 `<name>.docx`。这些目录已写入 `.gitignore`。

## 快速开始

前提：Windows（PDF 一步依赖 Word COM）、Python 3.10+、一个**已经登录**的桌面浏览器（headless 不共享登录态）。

```bash
pip install -r requirements.txt

# 1) 在作业回顾页的控制台执行注入脚本，落盘 KEY.json（见 references/capture.md）
# 2) 单份跑通
python scripts/cx_parse.py   homework  ./work
python scripts/cx_extract.py homework  ./work
python scripts/cx_imgs.py    homework  ./work
python scripts/cx_book.py    homework  ./work

# 3) 批量（key 为落盘 json 的文件名，不含扩展名）
python scripts/cx_batch.py ./work 作业一=KEY1 作业二=KEY2
```

## 设计要点

- **零切割**：题干、选项、答案、解析全部按 DOM 顺序输出，图片以 `{img:n}` 占位，成册时插回原位置。
- **不做 OCR**：平台文字直接取，避免识别误差；图片只缩放不重绘。
- **答案口径**：平台给了就照抄，没给就写"平台未公布"，不编造、不推断。
- **序号口径**：引用平台原文的带圈序号保留原样（它们是答案要点的第二层），自拟条目才用 `(1)(2)`，避免两层序号撞车。
- **省纸排版**：按字符显示宽度（CJK 记 1、ASCII 记 0.5）估算选项/短答案宽度，自动决定 4 列、2 列或竖排；图片按 220dpi 下限反算宽度，保证打印不糊。
- **参数集中**：所有排版阈值都在 `cx_book.py` 顶部与选项/答案/图分支，改版式只改一处。
- **安全写入**：目标 docx 被 Word 占用时，以只读方式打开再 `SaveAs2` 到新路径，不写回原文件。

## 已知限制

- 必须用**已登录的桌面浏览器**：headless 或独立 profile 拿不到登录态。
- 作业入口参数在列表页 `li` 的 data 属性里，不在 `href`；要用 `work/view` 直连，`work/task` 会 `window.open` 新窗并把下载落到错误的页面上下文。
- 不要用 localhost 起接收服务接 `outerHTML`：会触发浏览器本地网络权限拦截，实测走不通。
- 下载目录以浏览器设置为准，未必是 `~/Downloads`；批量前先用 `CX_DL_DIR` 指定，或先跑一份样本确认落盘位置。
- 图床偶发 `ConnectionResetError(10054)`，重试一次后改用本地缓存；缓存判定为"存在且 >1000 字节"，防止半截文件。
- 只导出**页面本身已渲染的内容**，不绕过任何付费墙或权限控制。

## 隐私与合规

- 本仓库**不包含任何抓取数据**：没有 cookie、没有作业页 HTML、没有题目 JSON、没有图片，也没有课程或个人信息。
- `cookie.txt`、`原始HTML/`、`题目结构/`、`图片/`、`*.docx`、`*.pdf` 全部在 `.gitignore` 中，跑起来也不会误提交。
- 请仅用于**导出本人已提交的作业**做复习归档；遵守平台服务条款与课程内容的版权，不要传播他人的课件、答案或试卷。

## License

MIT，见 [LICENSE](LICENSE)。
