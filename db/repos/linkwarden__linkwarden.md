# linkwarden/linkwarden

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/linkwarden/linkwarden |
| 读取时间 | 2026-11-30（UTC） |
| 当前版本 / Commit | [`v2.17.0`](https://github.com/linkwarden/linkwarden/releases/tag/v2.17.0)（2026-11-10） · [`24adcc146ba3`](https://github.com/linkwarden/linkwarden/commit/24adcc146ba356632859a1e8adb4bffae2874d11)（`main`，2026-11-10） |
| Stars / Forks | 20,574 / 903 |
| 仓库形态 | `code_runtime` |
| RepoScore | **35.7**（code 51.5 · builder 0 · demand 51.7 · momentum 49.6 · penalty 0） |
| 标准化标签 | `browser-automation` · `document-parsing` · `local-memory` |
| 数据口径 | GitHub API：截至 2026-11-30 13:50 UTC 往前 30 天，默认分支 29 提交、非 Bot 可识别作者 1、非 Bot 新开 Issue 25 / PR 15。Git tree 954 文件，非文档 98.8%、源码扩展名 82.9%。OpenDigger 2026-10 技术 Fork 37。OpenDigger 2026-10 新 Star 425，按模型折算 14 天 198。 |

> 通用巡检路由 `skipped`。保留为协作收件与按产物修复的定向参考，单维护者窗口反映在原分。

## 1. 一句话定位

自托管协作收藏夹与网页归档运行时，围绕 Link、Collection 和标签管理来源，用浏览器 worker 生成可读正文、截图、PDF 和离线页面。

## 2. 反向需求拆解

- [Issue 1900](https://github.com/linkwarden/linkwarden/issues/1900)（3 条评论）报告大批量留存期间索引连接超时。未合入的 [PR 1902](https://github.com/linkwarden/linkwarden/pull/1902) 提议为索引客户端隔离 HTTP dispatcher。批量采集和素材可检索需要各自的并发上限与故障记录。
- [Issue 1909](https://github.com/linkwarden/linkwarden/issues/1909)（1 条评论）记录切换留存格式未减少历史磁盘占用。现有档案的保留策略要独立于新抓取配置。已合入 [PR 1893](https://github.com/linkwarden/linkwarden/pull/1893) 对应本次核对的稳定版本。

## 3. 关键架构 / 可复用做法

- [Worker 归档入口](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/worker/lib/archiveHandler.ts#L113-L199)用浏览器取得 DOM，按图像、原 PDF 或网页走不同处理分支，已有产物字段阻止对应格式重复生成。[可读正文处理](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/worker/lib/preservationScheme/handleReadability.ts#L14-L60)先净化 HTML，以源 URL 创建 DOM，再调用 Readability，将 JSON 和正文索引字段分别存储。
- [按失败格式修复](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/web/pages/api/v1/worker/preservation.tsx#L128-L159)把需要重做且为 `unavailable` 的产物字段及 `lastPreserved` 重置，保留成功格式。[Worker 收尾](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/worker/lib/archiveHandler.ts#L202-L227)在 `finally` 更新 `lastPreserved`，异常也会写入这个时间，因此外部工作流消费时应另查具体产物状态。
- [Prisma Link 模型](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/packages/prisma/schema.prisma#L170-L200)用一行记录多个留存格式的位置，便于协作阅览。这个状态适合作呈现层，做审计时还需独立保存输入版本、每次尝试及产物哈希。

## 4. 趋势信号判定

协作收藏夹开始承担异步网页留存和正文检索，浏览器采集、产物存储与索引需要各自的运行和容量水位。标签为 `browser-automation`、`document-parsing`、`local-memory`。

## 5. 局限与适用边界

可作为小团队收件、整理、阅览和按缺失格式补跑的产品参考。核心记录采用可变字段，时间戳无法证明成功。需要精确回放、跨设备幂等收件、逐次审计时，以外部不可变 manifest 和格式级尝试账本为准。项目采用 AGPL-3.0，拟直接集成源码时需单独评估部署和分发方式。

[本次固定版本的 README](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/README.md)
