# 坑与死路（失败时先读这里）

## 捕获层

- localhost 接收服务：触发 Chrome 本地网络权限弹窗，已验证被屏蔽即死路 → Blob 下载。
- 剪贴板：自动化浏览器与 shell 不共享 → 死路。
- work/task URL：window.open 新窗，Blob 落列表页（~21KB 污染）→ work/view 直连。
- DevTools 内 Ctrl+L：清控制台而非定位地址栏 → 点击地址栏。
- headless/独立 profile：不共享桌面登录态，History 也查不到 → 用已登录桌面浏览器。
- 多文件下载权限弹窗：须用户同意；同意后气泡残留可代点。

## 解析层

- rightAnswerContent 容器有 span/dd/p 三种变体（案例题 dd、共用选项 p）；只认 span 会漏整段答案。
- 多空答案 dd 逐空出现：累加而非覆盖，否则只剩末空。
- 表图无 ans-ued-img class：靠 width/height+style 属性识别；img 分支条件为 target∈(body,analysis) 且非 stuAnswerContent 且非 popClose。
- 解析容器变体：div.analysis 直接含 p（无 qtAnalysis span）需兜底；i.custom-style 是「答案解析：」标签须跳过，否则混入正文。
- 平台把下一大题标题混入解析末尾 → 噪声正则过滤（见 layout.md）。
- 思考题题块全空 ≠ 抓取失败：题干在页顶 pcon 作业说明。
- 题块无分数（思考题）：标题省略分数段，满分取页眉 `_total.txt`，否则出现「，分」残句。

## 下载层

- ananas 图床偶发 ConnectionResetError(10054)：重试一次即换本地缓存资产（图片目录旧文件编号若合可直接复用）。
- 缓存判定：exists 且 >1000B 才跳过，防半截文件。

## 运行层

- 默认 python 可能是沙箱运行时（无 docx/PIL）：显式用装有 python-docx、Pillow、PyMuPDF 的解释器。
- win32com 未必装：PDF 走 PowerShell `New-Object -ComObject Word.Application`。
- runpy 串跑多脚本：各脚本用 `sys.stdout.reconfigure`，**不要**包 TextIOWrapper——共享 buffer 被 GC 关流报 closed file。
- Word 正打开目标 docx：COM 新实例以 ReadOnly 打开再 SaveAs2 到别路径，不写回原文件。

## 流程层

- 批量前先单份样本跑通并渲染验收；样本失败即停，不铺批量。
- 用户提排版意见 ≠ 授权改所有文件：先确认范围再重跑。
