# 更新日志 · Changelog

格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2026-12-08

首个可用版本。在一份真实作业上跑通全链路：捕获 → 解析 → 提取 → 下图 → 成册 → PDF，并在批量场景下复核过题量与缺答清单。

### 新增

- `scripts/cx_parse.py`：整页 JSON 拆成 HTML 与 `cookie.txt`
- `scripts/cx_extract.py`：`HTMLParser` 状态机提取题目结构，覆盖单选、多选、填空、简答、组合题、完型与共用选项，图片以 `{img:n}` 原位占位
- `scripts/cx_imgs.py`：按图位编号带 Cookie / Referer 下载，带缓存跳过（>1000 字节才算有效）
- `scripts/cx_book.py`：python-docx 成册，选项与短答案按显示宽度自动分列，图片按 220dpi 下限反算宽度
- `scripts/cx_batch.py`：批量管道，串起四个阶段
- `references/capture.md`、`layout.md`、`pitfalls.md`：捕获方法、排版口径、已验证的死路

### 说明

- PDF 转换走 Word COM，仅 Windows
- 平台未公布答案的题目标注"平台未公布"，不推断、不编造
- 仓库不含任何抓取数据；运行时产物全部在 `.gitignore` 内
