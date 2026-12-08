# 贡献指南 · Contributing

这个项目只有一条硬规矩：**不要提交任何抓取到的数据**。其他都好商量。

## 环境

- Windows（PDF 一步依赖 Word COM；其余步骤在 Linux/macOS 上也能跑，但没验证过）
- Python 3.10+
- 依赖：`pip install -r requirements.txt`
- 自测需要：一个已登录学习通的桌面浏览器（headless 不共享登录态）

## 目录约定

- `scripts/` 放可执行脚本，一个阶段一个文件，互不 import，靠命令行参数串起来
- `references/` 放"为什么这么做"和"什么做法走不通"，不放代码
- `SKILL.md` 是给 Agent 读的流程说明，改脚本行为时同步改它

## 改动前

1. 读 `references/pitfalls.md`，里面有已经验证为死路的做法，别重复踩；
2. 涉及排版阈值（列数、缩进、dpi）的改动，先读 `references/layout.md`，那里记录了每个数字的来由；
3. 大改动开 issue 先说方案，别直接写完整实现。

## 提交前自查

```bash
python -m py_compile scripts/*.py
python scripts/cx_parse.py   homework ./work
python scripts/cx_extract.py homework ./work
python scripts/cx_imgs.py    homework ./work
python scripts/cx_book.py    homework ./work
```

然后用单份真实作业跑一遍，PyMuPDF 渲染抽查页（dpi≈110）看排版。**批量场景不在自测范围内**：批量只是循环调用单份，单份通就算通。

## 不要提交

- `cookie.txt`、`原始HTML/`、`题目结构/`、`图片/`
- 任何 `.docx`、`.pdf`、题目截图
- 带真实路径、课程名、姓名、学号的日志

这些都在 `.gitignore` 里，但提交前还是扫一眼 `git status`。

## PR

- 一个 PR 只做一件事，改动超过 300 行先开 issue 讨论
- 描述里写清：改了什么、为什么、怎么验证的
- 排版类改动请附改动前后的对比页截图（只截页面，不要截题干内容）

---

**English (short version)**

One rule: never commit captured data — no cookies, page HTML, question JSON, images, or documents. Keep one script per pipeline stage under `scripts/`, keep the rationale in `references/`, and run `python -m py_compile scripts/*.py` plus a single-assignment end-to-end pass before opening a PR. Prove layout changes with a before/after page render.
