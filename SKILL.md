---
name: chaoxing-work-export
description: 把学习通（超星 Chaoxing）作业/回顾页零切割导出为 DOCX/PDF 题册：文字按 DOM 序、图片原位插回、保留平台答案与解析，省纸排版（选项/短答案横排、图缩至题答同页）。Use when the user asks to export, bind, or compile 学习通/超星 assignments, homework, review pages, or question banks into Word/PDF books, or mentions mooc1.chaoxing.com work/view pages. Requires a logged-in desktop browser plus Python with python-docx, Pillow, PyMuPDF; PDF conversion uses Windows Word COM.
---

# Chaoxing Work Export

整页捕获 → 解析 → 下图 → 提取 → 成册 → PDF。文字与图片零切割：不 OCR、不重排题干，图片按网页原位插回。

## 目录约定

所有脚本接受 `name`（作业名）与 `base`（工作目录）两个位置参数。base 下自动维护：

- `原始HTML/<name>.json`（浏览器落盘整页）、`<name>.html`、`cookie.txt`
- `题目结构/<name>.json`、`<name>_图url.json`、`<name>_worknote.txt`、`<name>_total.txt`
- `图片/<name>/imgN.png`
- 输出 `<prefix><name>.docx`（prefix 为 cx_book 第三参数，可空）

## 管道

单份（脚本在本 skill 的 scripts/ 下）：

```
python scripts/cx_parse.py   <name> <base>          # json → html + cookie
python scripts/cx_extract.py <name> <base>          # html → 题目结构 + 图位编号
python scripts/cx_imgs.py    <name> <base>          # 带 Cookie/Referer 下图（缓存跳过）
python scripts/cx_book.py    <name> <base> [prefix] # 成册 DOCX
```

批量（key 为浏览器下载落盘的 json 文件名，不含扩展名）：

```
python scripts/cx_batch.py <base> <name>=<key> ...
```

下载目录搜索顺序：环境变量 `CX_DL_DIR`、`~/Downloads`。浏览器下载目录以其设置为准，先确认再跑批量。

## 阶段 1：捕获（浏览器）

读 [references/capture.md](references/capture.md) 后再操作。要点：

1. 用已登录的桌面浏览器（computer-use 或 DevTools 控制台均可）；headless 不共享登录态。
2. 作业列表页的入口在 li 的 data 属性（workId/answerId/enc），不是 href；拼 `work/view` 直连，**不要用 work/task**（开新窗污染下载）。
3. 每页控制台注入 Blob 下载 `{h: outerHTML, c: cookie}` 为 json；多文件下载权限弹窗须用户同意。
4. 捕获失败或结构异常时读 [references/pitfalls.md](references/pitfalls.md)。

## 阶段 2-4：解析与图

cx_extract 用 HTMLParser 状态机覆盖：questionLi、mark_name（题号/题型/分数）、qtContent、mark_letter、rightAnswerContent（span/dd/p 变体）、qtAnalysis 与 div.analysis 兜底、knowledgeList、共用选项 order_answer/B-info、完型 gestalt_row/gestalt_max、页顶作业说明 pcon、sup/sub 转 unicode。图以 `{img:n}` 段原位占位；排除 stuAnswerContent（学生答案照片）与 popClose。

核对提取输出：题量、题型 Counter、`no answer` 列表、imgs placed。思考题类页面题干在页顶作业说明，题块为空属正常。

## 阶段 5：成册与 PDF

排版参数（横排阈值、缩图 dpi、行距、带圈序号口径）全部在 cx_book.py 顶部与选项/答案/图分支，改排版只改这里；口径说明见 [references/layout.md](references/layout.md)。

PDF（Windows，Word COM）：

```powershell
$w = New-Object -ComObject Word.Application
$d = $w.Documents.Open("<docx 绝对路径>", $false, $true)   # ReadOnly 避开已打开实例
$d.SaveAs2("<pdf 绝对路径>", 17)
$d.Close($false); $w.Quit()
```

## 验收

PyMuPDF 渲染抽查页（dpi≈110）：选项横排无换行恶化、案例图题+图+答同页、填空答案横排、无截字。批量时先单份跑通再铺开；每份核对题量与 `no answer`。
