# 安全问题报告 · Security Policy

## 报告什么

- 凭证泄露：脚本、日志、示例里出现 cookie 或 token
- 路径穿越、任意文件写入、命令注入
- 会把本地文件意外上传或提交的逻辑

**不报告**：学习通平台自身的问题、账号被封、课程权限（这些不归本项目管）。

## 怎么报告

用 GitHub 的私密渠道，不要开公开 issue：

仓库页 → `Security` 标签 → `Report a vulnerability`（Security Advisories）。

公开 issue 里请只写"疑似凭证处理有问题"，具体链路和样本走私密渠道。

## 请不要

- 在 issue 里贴 cookie、token、作业页 HTML 或题目原文
- 在 issue 里贴完整本地路径（含用户名）

## 支持范围

只维护 `main` 分支的最新提交。旧提交不复现、不打补丁。
