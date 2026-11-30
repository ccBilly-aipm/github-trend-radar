# ArchiveBox/ArchiveBox

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/ArchiveBox/ArchiveBox |
| 读取时间 | 2026-11-30（UTC） |
| 当前版本 / Commit | [`v0.9.77`](https://github.com/ArchiveBox/ArchiveBox/releases/tag/v0.9.77)（2026-10-27） · [`3396d164ca50`](https://github.com/ArchiveBox/ArchiveBox/commit/3396d164ca5013547d5470b81eee72f76d05128b)（`dev`，2026-11-30） |
| Stars / Forks | 29,129 / 1,639 |
| 仓库形态 | `code_runtime` |
| RepoScore | **39.0**（code 67.2 · builder 0 · demand 52 · momentum 46.1 · penalty 0） |
| 标准化标签 | `browser-automation` · `local-memory` · `cli-workflow` |
| 数据口径 | GitHub API：截至 2026-11-30 13:48 UTC 往前 30 天，默认分支 1915 提交、非 Bot 可识别作者 3、非 Bot 新开 Issue 12 / PR 45。Git tree 1668 文件，非文档 78.0%、源码扩展名 53.4%。OpenDigger 2026-10 技术 Fork 24。OpenDigger 2026-10 新 Star 292，按模型折算 14 天 136。 |

> 通用巡检路由 `skipped`。定向深读纳入方案参考库，保留按公式计算的原分。

## 1. 一句话定位

自托管网页归档运行时。Crawl 消费 URL，Snapshot 保存源地址和多格式留存物，ArchiveResult 记录各插件的输出和状态。命令行与浏览器抓取使用同一归档模型，本地可以查看和导出留存物。

## 2. 反向需求拆解

- [Issue 1935](https://github.com/ArchiveBox/ArchiveBox/issues/1935)（4 条评论）记录升级后条目显示封存但界面缺少产物。迁移验收需要核对 manifest 与实际文件，状态和行数只覆盖一部分。
- [Issue 1961](https://github.com/ArchiveBox/ArchiveBox/issues/1961)（3 条评论）定位到 Chrome 扩展触发的 CrawlSetup hook 失败，说明浏览器依赖的失败要能归属阶段和插件。最新主线的 [PR 1996](https://github.com/ArchiveBox/ArchiveBox/pull/1996) 合入封存后产物去重，[PR 1999](https://github.com/ArchiveBox/ArchiveBox/pull/1999) 把缓存候选查找收回 Snapshot。

## 3. 关键架构 / 可复用做法

- CLI 先解析、校验输入 URL。Crawl 按 URL 去重并支持按配置复访，Snapshot 唯一键区分相同 URL 的新捕获与同一 crawl 中的重复输入。插件执行网页抓取，结果保存在本地可导出的快照目录。 [CLI 收件](https://github.com/ArchiveBox/ArchiveBox/blob/3396d164ca5013547d5470b81eee72f76d05128b/archivebox/cli/archivebox_add.py#L29-L52)、[Crawl](https://github.com/ArchiveBox/ArchiveBox/blob/3396d164ca5013547d5470b81eee72f76d05128b/archivebox/crawls/models.py#L987)、[Snapshot 唯一键](https://github.com/ArchiveBox/ArchiveBox/blob/3396d164ca5013547d5470b81eee72f76d05128b/archivebox/core/models.py#L1449-L1455)
- [ArchiveResult 唯一键](https://github.com/ArchiveBox/ArchiveBox/blob/3396d164ca5013547d5470b81eee72f76d05128b/archivebox/core/models.py#L5365-L5369)为 `snapshot + plugin + hook_name`，[重试入口](https://github.com/ArchiveBox/ArchiveBox/blob/3396d164ca5013547d5470b81eee72f76d05128b/archivebox/core/models.py#L4409-L4421)只选择有失败记录的插件并重新排队，[队列领取](https://github.com/ArchiveBox/ArchiveBox/blob/3396d164ca5013547d5470b81eee72f76d05128b/archivebox/workers/models.py#L195-L209)用旧 `retry_at` 条件更新避免两条领取同时成功。插件重跑是已验证的粒度，单个 hook 唯一键本身不提供单 hook 重放。
- [封存后产物去重](https://github.com/ArchiveBox/ArchiveBox/blob/3396d164ca5013547d5470b81eee72f76d05128b/archivebox/core/collection_dedupe.py#L204-L235)以成功的哈希清单为前提，在同一 owner、persona、可见性范围查找同字节产物并复核哈希和大小。可直接借鉴范围限制、快照身份独立、成功和失败产物分开。

## 4. 趋势信号判定

多格式归档演进到了可独立追踪的抓取尝试、插件结果和可验证的文件复用。标签为 `browser-automation`、`local-memory`、`cli-workflow`。

## 5. 局限与适用边界

适合参考采集和封存状态机，尤其是局部重跑与静态导出。稳定发布和主线存在差距，封存后去重代码按本次主线锚点核对。在外部工作流中还需要独立收件事件 ID、源与产物哈希、不可变尝试历史、租约防重复副作用以及迁移验收。浏览器、媒体插件和存储要单独配置。URL 或字节级去重均不足以判定所有来源的内容语义相同。

[本次固定版本的 README](https://github.com/ArchiveBox/ArchiveBox/blob/3396d164ca5013547d5470b81eee72f76d05128b/README.md)
