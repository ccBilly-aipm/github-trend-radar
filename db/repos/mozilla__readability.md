# mozilla/readability

| 字段 | 值 |
|---|---|
| 项目链接 | https://github.com/mozilla/readability |
| 读取时间 | 2026-11-30（UTC） |
| 当前版本 / Commit | Git tag `0.6.0`（无 GitHub Release） · [`ab4027a8b376`](https://github.com/mozilla/readability/commit/ab4027a8b37669745016869a37a504727992b2ba)（`main`，2026-07-09） |
| Stars / Forks | 11,568 / 743 |
| 仓库形态 | `code_runtime`（low_recent_activity, no_releases） |
| RepoScore | **0.0**（code 39.4 · builder 0 · demand 21.4 · momentum 30.9 · penalty 40） |
| 标准化标签 | `document-parsing` · `context-compaction` |
| 数据口径 | GitHub API：截至 2026-11-30 13:51 UTC 往前 30 天，默认分支 0 提交、非 Bot 可识别作者 0、非 Bot 新开 Issue 1 / PR 3。Git tree 417 文件，非文档 98.6%、源码扩展名 3.1%。OpenDigger 2026-10 技术 Fork 8。OpenDigger 2026-10 新 Star 56，按模型折算 14 天 26。 |

> 通用巡检路由 `skipped`。通用分 0.0 的原因包括 30 天主线无提交及夹具导致的代码占比扣分。作为可运行的定向正文解析基线保留检索卡。

## 1. 一句话定位

Firefox Reader View 使用的 JavaScript DOM 正文提取库。接收已有快照的 DOM，返回正文 HTML、纯文本、标题、作者、站点和发布日期等字段。

## 2. 反向需求拆解

- [Issue 1043](https://github.com/mozilla/readability/issues/1043)（0 条评论）报告单站页面不能维持阅读模式。未合入的 [PR 1042](https://github.com/mozilla/readability/pull/1042) 和 [PR 1041](https://github.com/mozilla/readability/pull/1041) 分别处理隐藏溢出容器内容和无文本段落的视频。近 30 天讨论样本有限，能说明 heuristics 在特殊页面上的边界。
- 默认分支窗口为 0 次提交与 0 个合并 PR。版本记录见[项目变更日志](https://github.com/mozilla/readability/blob/ab4027a8b37669745016869a37a504727992b2ba/CHANGELOG.md)，同一输入的提取结果可能随版本调整。快照和测试样本需要绑定提取器版本。

## 3. 关键架构 / 可复用做法

- [`Readability.parse()`](https://github.com/mozilla/readability/blob/ab4027a8b37669745016869a37a504727992b2ba/Readability.js#L2747-L2804)在解析前可按 DOM 元素数拒绝超大输入，先提取 JSON-LD 再移除脚本。正文选择和 URL 归一化见[正文选择](https://github.com/mozilla/readability/blob/ab4027a8b37669745016869a37a504727992b2ba/Readability.js#L1041)和[相对链接修复](https://github.com/mozilla/readability/blob/ab4027a8b37669745016869a37a504727992b2ba/Readability.js#L457)。取原始 HTML 的字节哈希和请求 URL 应在调用前独立记录。
- [`isProbablyReaderable`](https://github.com/mozilla/readability/blob/ab4027a8b37669745016869a37a504727992b2ba/Readability-readerable.js#L52-L66)用候选节点长度和可见性做快速判断，可用来分配正文候选计算成本。输出纯文本和窄化后的 HTML 适合减少下游输入体量，但不保留完整页面内容。
- 固定版本以 Node 和仓库 [JSDOMParser](https://github.com/mozilla/readability/blob/ab4027a8b37669745016869a37a504727992b2ba/JSDOMParser.js#L1305)运行合成 HTML，断言标题和正文返回，并验证 `maxElemsToParse` 超限报错。该样例覆盖接口与上限，结果质量仍需用不同站点的留存样本验收。

## 4. 趋势信号判定

同一份原始 DOM 可以长期留存，多次用不同解析器生成轻量正文视图。标签为 `document-parsing`、`context-compaction`。

## 5. 局限与适用边界

适合已有 DOM、要求快速抽正文并保留可读 HTML 的路径。调用会改动 DOM，需先保存原始快照或使用副本。它不负责取网页、保留附件、净化供展示的 HTML，也不判断来源真实性。页面脚本、远程资源和输出净化由调用端管理，元数据中的 URL 和作者仍需与采集记录区分。

[本次固定版本的 README](https://github.com/mozilla/readability/blob/ab4027a8b37669745016869a37a504727992b2ba/README.md)
