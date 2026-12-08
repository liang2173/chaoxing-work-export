# 捕获：登录态、列表解析、整页落盘

## 入口与 URL

列表页：`https://mooc1.chaoxing.com/mooc2/work/list?courseId=<>&classId=<>&cpi=<>&ut=s&t=<ms>&stuenc=<>&enc=<>`（从课程作业入口进一次即可拿到全参数）。

列表里每次作业的链接**不在 href**，在 li 的 data 属性（workId、answerId、enc 等）。用控制台或 DOM 检查提取 name+参数对，存 `view_urls.json` 备批量。

直连回顾页（捕获用这个）：
`https://mooc1.chaoxing.com/mooc-ans/mooc2/work/view?courseId=<>&classId=<>&cpi=<>&workId=<>&answerId=<>&enc=<>`

**勿用 work/task 形式**：它 window.open 新窗，Blob 下载会落在列表页上下文，产出约 21KB 的列表页污染 json。enc 在 view 直连通用。

## 整页落盘（控制台注入）

在目标 view 页的 DevTools Console 执行：

```js
(() => {
  const b = new Blob([JSON.stringify({
    h: document.documentElement.outerHTML,
    c: document.cookie
  })], {type: 'application/json'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(b);
  a.download = 'KEY.json';   // KEY 与批量参数 name=key 对应
  a.click();
})();
```

落盘目录 = 浏览器设置的下载目录（未必是 ~/Downloads，以浏览器设置为准）。批量前用一份样本确认落盘位置。

## 操作坑

- 首次批量下载触发 Chrome「下载多个文件」权限弹窗：请求用户允许；用户口头同意后弹窗仍在时可代点「允许」。
- DevTools 聚焦时 Ctrl+L 被控制台吞（=清控制台），地址栏导航静默失败：改为点击地址栏再输入，或用 computer-use 键盘流。
- 导航/下载气泡出现后先重新观测界面再输入。
- 登录态丢失（浏览器重启）须用户扫码/登录，代操作前先请求接管。
- **不要**起 localhost HTTP 接收服务接 outerHTML：触发 Chrome「访问本地网络」权限弹窗，且常被屏蔽。Blob 下载是唯一验证过的路线。
- 剪贴板路线不通：自动化浏览器剪贴板与 shell 不共享。

## 特殊页面

- 思考题/开放题：题块 qtContent 与 rightAnswerContent 均空；题干在页顶「作业说明」`div.borderBox > div.pcon.ans-cc`（含必做/选做/参考文献）。cx_extract 已写入 `_worknote.txt`，cx_book 渲染于册首并在空题干下注「（题干见上方作业说明）」。满分在页眉「满分: N」，题块无分数时 cx_book 自动取 `_total.txt`。
- 学生自己上传的答案照片/附件 iframe 在 stuAnswerContent 内，排除不入册。
