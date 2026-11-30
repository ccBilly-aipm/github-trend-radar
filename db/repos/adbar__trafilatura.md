# adbar/trafilatura

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/adbar/trafilatura |
| 读取时间 | 2026-11-30（UTC） |
| 当前版本 / Commit | [`v2.4.0`](https://github.com/adbar/trafilatura/releases/tag/v2.4.0)（2026-11-23） · [`f2345ea79039`](https://github.com/adbar/trafilatura/commit/f2345ea79039820140c667c5e842856544f9b011)（`master`，2026-11-27） |
| Stars / Forks | 7,266 / 526 |
| 仓库形态 | `code_runtime` |
| RepoScore | **10.7**（code 100 · builder 0 · demand 70.9 · momentum 40.1 · penalty 40） |
| 标准化标签 | `document-parsing` · `cli-workflow` · `context-compaction` |
| 数据口径 | GitHub API：截至 2026-11-30 13:52 UTC 往前 30 天，默认分支 72 提交、非 Bot 可识别作者 37、非 Bot 新开 Issue 40 / PR 70。Git tree 1181 文件，非文档 94.9%、源码扩展名 4.0%。OpenDigger 2026-10 技术 Fork 46。OpenDigger 2026-10 新 Star 153，按模型折算 14 天 71。 |

> 通用巡检路由 `skipped`。保留为定向提取器参考。按全树文件比例扣 40 分的口径含 1,087 个 tests/ 文件，原分照录。

## 1. 一句话定位

Python 网页正文和元数据提取工具，有 CLI 和可直接接收归档 HTML 的库入口，支持 JSON、Markdown、文本等结构化输出。

## 2. 反向需求拆解

- [Issue 1141](https://github.com/adbar/trafilatura/issues/1141)（2 条评论）跟踪去重缓存的多线程行为和说明，[Issue 1160](https://github.com/adbar/trafilatura/issues/1160)（1 条评论）记录再次读同一网页无输出。批量文本去重和可重放提取应该各有状态边界。
- [PR 1185](https://github.com/adbar/trafilatura/pull/1185)（4 条评论，已合入）把页面标记作为语言字段的回退，[PR 1179](https://github.com/adbar/trafilatura/pull/1179)（7 条评论，已合入）补齐懒加载图像等表现形式。正文之外的元数据要保留取值来源和空值。

## 3. 关键架构 / 可复用做法

- [提取级联](https://github.com/adbar/trafilatura/blob/f2345ea79039820140c667c5e842856544f9b011/trafilatura/core.py#L151-L187)先走主提取器，按设置比较外部提取结果，覆盖不足时回到原始 DOM 作基线救援，并可升级到召回策略。[CLI 参数](https://github.com/adbar/trafilatura/blob/f2345ea79039820140c667c5e842856544f9b011/trafilatura/cli.py#L149-L164)把精度、召回、元数据与去重分开控制。
- [元数据提取](https://github.com/adbar/trafilatura/blob/f2345ea79039820140c667c5e842856544f9b011/trafilatura/metadata.py#L556-L673)组合页面标记、OG 和 JSON-LD 等候选，[URL 解析](https://github.com/adbar/trafilatura/blob/f2345ea79039820140c667c5e842856544f9b011/trafilatura/metadata.py#L463-L490)检查 canonical 声明并可回退输入 URL。归档器仍需分别存请求 URL、实际响应 URL 和页面声明，不可用候选地址覆盖采集凭据。
- 去重实现可传入自己的 LRU，也能使用进程共享缓存。同一归档重放时可关闭此类过滤或注入隔离状态，跨任务去重由持久层以确定性标识完成。 [去重实现](https://github.com/adbar/trafilatura/blob/f2345ea79039820140c667c5e842856544f9b011/trafilatura/deduplication.py#L148-L219)

## 4. 趋势信号判定

网页正文提取已从单一启发式扩展至多级救援和可选结构化来源信息，适合为保留原文的系统生成不同粒度的派生文本。标签为 `document-parsing`、`cli-workflow`、`context-compaction`。

## 5. 局限与适用边界

适合归档后的 Python 批处理和正文、来源候选双路产出，优先传入已落盘的 HTML。库有第三方解析依赖，项目可通过外置进程或独立服务封装。动态页面和附件需要独立采集，链接声明仍是页面数据，历史重试需固定提取器版本和配置。

[本次固定版本的 README](https://github.com/adbar/trafilatura/blob/f2345ea79039820140c667c5e842856544f9b011/README.md)
