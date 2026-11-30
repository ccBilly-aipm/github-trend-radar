window.RADAR_DATA = {
  "generated_at": "2026-11-30 16:02 UTC",
  "seeds": {
    "version": "1.0.0",
    "updated_at": "2026-11-27",
    "seed_repos": [
      {
        "full_name": "anthropics/skills",
        "url": "https://github.com/anthropics/skills",
        "category": "protocol_and_shell",
        "repo_type": "spec_and_skills",
        "tier": "S",
        "focus": "Agent Skills 官方规范与示例，追踪模块化任务封装标准演进"
      },
      {
        "full_name": "anthropics/claude-code",
        "url": "https://github.com/anthropics/claude-code/releases",
        "category": "protocol_and_shell",
        "repo_type": "release_hub",
        "tier": "S",
        "focus": "终端 Coding Agent 标杆，追踪 Release 与高频 Issues 中的真实工程痛点"
      },
      {
        "full_name": "openai/codex",
        "url": "https://github.com/openai/codex",
        "category": "protocol_and_shell",
        "tier": "S",
        "focus": "OpenAI 开源终端 Agent，对齐本地 Codex 生态"
      },
      {
        "full_name": "google-gemini/gemini-cli",
        "url": "https://github.com/google-gemini/gemini-cli",
        "category": "protocol_and_shell",
        "tier": "A",
        "focus": "Google 开源终端 Agent，观察 MCP 扩展与长上下文任务调度"
      },
      {
        "full_name": "deepseek-ai/deepseek-harness",
        "url": "https://github.com/deepseek-ai/deepseek-harness",
        "category": "protocol_and_shell",
        "tier": "S",
        "focus": "DeepSeek 插件化 Agent Harness，直接对应本地工具链"
      },
      {
        "full_name": "deepseek-ai/dsh-superagent-prototype",
        "url": "https://github.com/deepseek-ai/dsh-superagent-prototype",
        "category": "protocol_and_shell",
        "tier": "A",
        "focus": "DeepSeek 自主 Agent 原型实验仓"
      },
      {
        "full_name": "modelcontextprotocol/servers",
        "url": "https://github.com/modelcontextprotocol/servers",
        "category": "protocol_and_shell",
        "tier": "A",
        "focus": "MCP 官方参考 Server 集合，观察外部系统接入标准"
      },
      {
        "full_name": "PrefectHQ/fastmcp",
        "url": "https://github.com/prefecthq/fastmcp",
        "category": "protocol_and_shell",
        "tier": "A",
        "focus": "Python MCP 框架，观察从单机工具向权限治理与网关演进"
      },
      {
        "full_name": "openclaw/openclaw",
        "url": "https://github.com/openclaw/openclaw",
        "category": "personal_and_multimodal",
        "tier": "S",
        "focus": "现象级开源 Personal Agent，挖掘全天候个人代理的真实刚需"
      },
      {
        "full_name": "browser-use/browser-use",
        "url": "https://github.com/browser-use/browser-use",
        "category": "personal_and_multimodal",
        "tier": "A",
        "focus": "AI 浏览器自动化标杆，解决无 API 网站的执行闭环"
      },
      {
        "full_name": "bytedance/deer-flow",
        "url": "https://github.com/bytedance/deer-flow",
        "category": "china_big_tech",
        "tier": "S",
        "focus": "字节长程多 Agent 系统（记忆/Skills/子代理/消息网关）"
      },
      {
        "full_name": "bytedance/ui-tars-desktop",
        "url": "https://github.com/bytedance/ui-tars-desktop",
        "category": "china_big_tech",
        "tier": "A",
        "focus": "字节多模态 GUI Agent 栈"
      },
      {
        "full_name": "coze-dev/coze-loop",
        "url": "https://github.com/coze-dev/coze-loop",
        "category": "china_big_tech",
        "tier": "A",
        "focus": "字节 Coze 体系的 Agent 观测、评测与调优平台"
      },
      {
        "full_name": "Tencent/SelfEvolvingAgent",
        "url": "https://github.com/Tencent/SelfEvolvingAgent",
        "category": "china_big_tech",
        "tier": "A",
        "focus": "腾讯 AI Lab 自进化 Agent 研究仓"
      },
      {
        "full_name": "tencent/weknora",
        "url": "https://github.com/tencent/weknora",
        "category": "china_big_tech",
        "tier": "A",
        "focus": "腾讯开源 LLM 知识库平台，观察文档解析与知识检索工程"
      },
      {
        "full_name": "ggml-org/llama.cpp",
        "url": "https://github.com/ggml-org/llama.cpp",
        "category": "local_inference",
        "tier": "S",
        "focus": "本地/端侧推理第一风向标，通过 PR 速度判断新模型架构关注度"
      }
    ],
    "seed_builders": [
      {
        "login": "karpathy",
        "name": "Andrej Karpathy",
        "url": "https://github.com/karpathy",
        "tier": "S",
        "manual_lock": true,
        "weight_multiplier": 3.0,
        "signal_note": "范式级风向标（如 llm-wiki.md 知识库模式），新开原型或 Gist 往往预示半年后的主流方向"
      },
      {
        "login": "simonw",
        "name": "Simon Willison",
        "url": "https://github.com/simonw",
        "tier": "S",
        "manual_lock": true,
        "weight_multiplier": 3.0,
        "signal_note": "AI 工程与 CLI 工具链活体雷达（LLM / tools / coding agent），高频沉淀实战小工具"
      },
      {
        "login": "steipete",
        "name": "Peter Steinberger",
        "url": "https://github.com/steipete",
        "tier": "S",
        "manual_lock": true,
        "weight_multiplier": 3.0,
        "signal_note": "OpenClaw 创始人，代表 Personal Agent 一线实战与 Skill 自动化前沿"
      },
      {
        "login": "jlowin",
        "name": "Jeremiah Lowin",
        "url": "https://github.com/jlowin",
        "tier": "S",
        "manual_lock": true,
        "weight_multiplier": 3.0,
        "signal_note": "FastMCP 作者，观察 MCP 协议与 Agent 工作流编排演进"
      },
      {
        "login": "ggerganov",
        "name": "Georgi Gerganov",
        "url": "https://github.com/ggerganov",
        "tier": "S",
        "manual_lock": true,
        "weight_multiplier": 3.0,
        "signal_note": "llama.cpp 创始人，端侧推理与新开源模型生态定调人"
      }
    ]
  },
  "repos_index": {
    "_schema": {
      "description": "项目总索引，用于查重、版本快照、跨大版本重读判定及前端看板渲染",
      "item_fields": {
        "full_name": "owner/repo",
        "url": "https://github.com/owner/repo",
        "status": "indexed | hidden_gem_queue | skipped | archived",
        "repo_type": "code_runtime | spec_and_skills | release_hub",
        "data_flags": [
          "issues_disabled | closed_source_core | bot_heavy_commits | no_releases"
        ],
        "repo_score": "0-100",
        "score_breakdown": {
          "code": 0,
          "builder": 0,
          "demand": 0,
          "momentum": 0,
          "penalty": 0
        },
        "tags": [
          "能力标签，严格取自 db/taxonomy.json 的 canonical_tags（2~4 个）"
        ],
        "one_liner": "一句话定位与解决的核心需求",
        "card_path": "db/repos/owner__repo.md",
        "snapshot": {
          "stars": 0,
          "last_tag": "",
          "last_sha": "",
          "last_tree_hash": "",
          "last_checked_at": "YYYY-MM-DD",
          "last_read_at": "YYYY-MM-DD"
        },
        "associated_builders": [
          "github_login"
        ],
        "force_deep_read": false
      }
    },
    "updated_at": "2026-11-30",
    "items": {
      "anthropics/skills": {
        "full_name": "anthropics/skills",
        "url": "https://github.com/anthropics/skills",
        "status": "indexed",
        "repo_type": "spec_and_skills",
        "data_flags": [
          "no_releases"
        ],
        "repo_score": 80.9,
        "score_breakdown": {
          "code": 47.5,
          "builder": 80.0,
          "demand": 100.0,
          "momentum": 100.0,
          "penalty": 0.0
        },
        "tags": [
          "agent-skills",
          "tool-calling",
          "document-parsing"
        ],
        "one_liner": "Anthropic 官方 Agent Skills 规范与示例库：用 SKILL.md + scripts/references 把可复用工作流封装成按需加载的技能包。",
        "card_path": "db/repos/anthropics__skills.md",
        "snapshot": {
          "stars": 202656,
          "last_tag": "",
          "last_sha": "e4bb5d960d87126ff3b3a8af1a104b7db67560ba",
          "last_tree_hash": "ab70eace09fa",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "cj-ant",
          "ericharmeling",
          "klazuka",
          "peterlai-ant",
          "rlancemartin"
        ],
        "force_deep_read": false
      },
      "anthropics/claude-code": {
        "full_name": "anthropics/claude-code",
        "url": "https://github.com/anthropics/claude-code",
        "status": "indexed",
        "repo_type": "release_hub",
        "data_flags": [
          "closed_source_core",
          "bot_heavy_commits"
        ],
        "repo_score": 89.1,
        "score_breakdown": {
          "code": 63.7,
          "builder": 94.0,
          "demand": 100.0,
          "momentum": 100.0,
          "penalty": 0.0
        },
        "tags": [
          "coding-agent",
          "cli-workflow",
          "agent-skills",
          "mcp-server"
        ],
        "one_liner": "终端/IDE/桌面的 Coding Agent 发行与插件枢纽：用 hooks、skills、MCP 与遥测把编码代理做成可治理的工作流。",
        "card_path": "db/repos/anthropics__claude-code.md",
        "snapshot": {
          "stars": 157602,
          "last_tag": "v2.1.332",
          "last_sha": "102fafb0953d90cff472b438e443485e7d131d36",
          "last_tree_hash": "afd826d50cb0",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "ant-kurt",
          "ashwin-ant",
          "bcherny",
          "bogini",
          "poteat"
        ],
        "force_deep_read": false
      },
      "openai/codex": {
        "full_name": "openai/codex",
        "url": "https://github.com/openai/codex",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 100.0,
        "score_breakdown": {
          "code": 100.0,
          "builder": 100.0,
          "demand": 100.0,
          "momentum": 100.0,
          "penalty": 0.0
        },
        "tags": [
          "coding-agent",
          "cli-workflow",
          "agent-sandbox"
        ],
        "one_liner": "OpenAI 开源本地 Coding Agent（Rust 核心 + CLI/IDE/桌面），以沙箱、审批与多端协同把代码代理落到真实工程。",
        "card_path": "db/repos/openai__codex.md",
        "snapshot": {
          "stars": 136882,
          "last_tag": "rust-v0.172.0",
          "last_sha": "8cae463a69aced7705440acaaa9c9cba2d36e056",
          "last_tree_hash": "98df6e9869d6",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "aibrahim-oai",
          "bolinfest",
          "etraut-openai",
          "jif-oai",
          "pakrym-oai"
        ],
        "force_deep_read": false
      },
      "deepseek-ai/deepseek-harness": {
        "full_name": "deepseek-ai/deepseek-harness",
        "url": "https://github.com/deepseek-ai/deepseek-harness",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [
          "issues_disabled",
          "prerelease_only"
        ],
        "repo_score": 85.7,
        "score_breakdown": {
          "code": 100.0,
          "builder": 80.0,
          "demand": 75.8,
          "momentum": 88.5,
          "penalty": 0.0
        },
        "tags": [
          "agent-harness",
          "tool-calling",
          "agent-sandbox"
        ],
        "one_liner": "DeepSeek 的『一切皆插件』Agent Harness：用 Cordis 插件树与可回滚副作用，让模型、工具、会话与 Agent Loop 全部可替换。",
        "card_path": "db/repos/deepseek-ai__deepseek-harness.md",
        "snapshot": {
          "stars": 289173,
          "last_tag": "dsh-v0.2.3-alpha.2",
          "last_sha": "4b399c39a6d1479cd84ca591b4d7c88e24d38a96",
          "last_tree_hash": "16b826b1e4f7",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "CreatixChu",
          "LegGasai",
          "imccyu",
          "tianyicui",
          "turtle1999"
        ],
        "force_deep_read": false
      },
      "openclaw/openclaw": {
        "full_name": "openclaw/openclaw",
        "url": "https://github.com/openclaw/openclaw",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [
          "calver_tags"
        ],
        "repo_score": 98.1,
        "score_breakdown": {
          "code": 100.0,
          "builder": 100.0,
          "demand": 100.0,
          "momentum": 90.4,
          "penalty": 0.0
        },
        "tags": [
          "personal-agent",
          "agent-skills",
          "agent-sandbox"
        ],
        "one_liner": "跑在自己设备上的个人助理网关：Gateway + 20 多个聊天渠道 + 设备节点，把 Personal Agent 变成常驻本地基础设施。",
        "card_path": "db/repos/openclaw__openclaw.md",
        "snapshot": {
          "stars": 395464,
          "last_tag": "v2026.11.10",
          "last_sha": "f75bd912f3fd947a9ded4176fd19238e97a06529",
          "last_tree_hash": "cdc648ca359b",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "RomneyDa",
          "obviyus",
          "shakkernerd",
          "steipete",
          "vincentkoc"
        ],
        "force_deep_read": false
      },
      "google-gemini/gemini-cli": {
        "full_name": "google-gemini/gemini-cli",
        "url": "https://github.com/google-gemini/gemini-cli",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 81.8,
        "score_breakdown": {
          "code": 100.0,
          "builder": 94.0,
          "demand": 63.5,
          "momentum": 63.8,
          "penalty": 0.0
        },
        "tags": [
          "coding-agent",
          "cli-workflow",
          "agent-harness",
          "agent-skills"
        ],
        "one_liner": "Google 的终端 Coding Agent：TypeScript monorepo + MCP/Extensions/hooks/skills，面向 Gemini Code Assist 企业版做可治理的本地编码工作流。",
        "card_path": "db/repos/google-gemini__gemini-cli.md",
        "snapshot": {
          "stars": 109426,
          "last_tag": "v0.71.1",
          "last_sha": "60f8082b14ffa7f10b608270232f3f57b5abbec8",
          "last_tree_hash": "74e6f9be1143",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "NTaylorMullen",
          "SandyTao520",
          "abhipatel12",
          "jacob314",
          "scidomino"
        ],
        "force_deep_read": false
      },
      "modelcontextprotocol/servers": {
        "full_name": "modelcontextprotocol/servers",
        "url": "https://github.com/modelcontextprotocol/servers",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 78.0,
        "score_breakdown": {
          "code": 100.0,
          "builder": 80.0,
          "demand": 69.1,
          "momentum": 58.4,
          "penalty": 0.0
        },
        "tags": [
          "mcp-server",
          "tool-calling",
          "local-memory"
        ],
        "one_liner": "MCP 官方参考 Server 集合：7 个活跃示范 server + 每周安全修复，是协议契约与工具参数安全的事实基准。",
        "card_path": "db/repos/modelcontextprotocol__servers.md",
        "snapshot": {
          "stars": 92375,
          "last_tag": "v2.6.0",
          "last_sha": "b502fd9fc711de7285977396db3b8a732d1c9f64",
          "last_tree_hash": "f52410a2cb3c",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "cliffhall",
          "dsp-ant",
          "jspahrsummers",
          "olaservo",
          "tadasant"
        ],
        "force_deep_read": false
      },
      "PrefectHQ/fastmcp": {
        "full_name": "PrefectHQ/fastmcp",
        "url": "https://github.com/PrefectHQ/fastmcp",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 83.9,
        "score_breakdown": {
          "code": 100.0,
          "builder": 100.0,
          "demand": 77.5,
          "momentum": 47.7,
          "penalty": 0.0
        },
        "tags": [
          "mcp-server",
          "tool-calling",
          "agent-skills"
        ],
        "one_liner": "Python 版 MCP 框架：内置 OAuth、schema 校验、订阅、后台任务与 Skills 代理，把 MCP 从 demo 推到生产应用层。",
        "card_path": "db/repos/PrefectHQ__fastmcp.md",
        "snapshot": {
          "stars": 28817,
          "last_tag": "v4.2.6",
          "last_sha": "a337640e424b98cb452ed58f5af408c3cdb4bbed",
          "last_tree_hash": "df34d2beb694",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "asasemahmed",
          "chrisguidry",
          "jlowin",
          "strawgate",
          "zzstoatzz"
        ],
        "force_deep_read": false
      },
      "browser-use/browser-use": {
        "full_name": "browser-use/browser-use",
        "url": "https://github.com/browser-use/browser-use",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 75.8,
        "score_breakdown": {
          "code": 100.0,
          "builder": 80.0,
          "demand": 52.4,
          "momentum": 68.6,
          "penalty": 0.0
        },
        "tags": [
          "browser-automation",
          "computer-use",
          "mcp-server"
        ],
        "one_liner": "浏览器 Agent 的库+CLI+云三件套：用 bu-4.0 与 stealth 云浏览器把无 API 网站的执行闭环产品化。",
        "card_path": "db/repos/browser-use__browser-use.md",
        "snapshot": {
          "stars": 122401,
          "last_tag": "1.0.9",
          "last_sha": "456ff150afb8fd09fc32db1a0d4d64bd85c505cd",
          "last_tree_hash": "d0f3c606be58",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "MagMueller",
          "gregpr07",
          "mertunsall",
          "pirate",
          "sauravpanda"
        ],
        "force_deep_read": false
      },
      "bytedance/deer-flow": {
        "full_name": "bytedance/deer-flow",
        "url": "https://github.com/bytedance/deer-flow",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 85.0,
        "score_breakdown": {
          "code": 100.0,
          "builder": 94.0,
          "demand": 77.5,
          "momentum": 62.3,
          "penalty": 0.0
        },
        "tags": [
          "long-horizon-agent",
          "multi-agent",
          "agent-skills",
          "agent-sandbox"
        ],
        "one_liner": "字节 long-horizon SuperAgent harness：子代理/记忆/沙箱/Skills/消息网关，v2.2 转向多实例与可信委派的部署级平台。",
        "card_path": "db/repos/bytedance__deer-flow.md",
        "snapshot": {
          "stars": 85997,
          "last_tag": "v2.2.0",
          "last_sha": "712feb5ae840a37530e33f004bc111579cb07862",
          "last_tree_hash": "87868a5eb637",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "MagicCube",
          "WillemJiang",
          "henry-byted",
          "hetaoBackend",
          "hyeonsang010716"
        ],
        "force_deep_read": false
      },
      "coze-dev/coze-loop": {
        "full_name": "coze-dev/coze-loop",
        "url": "https://github.com/coze-dev/coze-loop",
        "status": "skipped",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 57.3,
        "score_breakdown": {
          "code": 100.0,
          "builder": 80.0,
          "demand": 10.0,
          "momentum": 29.0,
          "penalty": 0.0
        },
        "tags": [
          "agent-eval",
          "observability",
          "prompt-optimization"
        ],
        "one_liner": "字节 Coze 的开源 Agent 优化平台：Prompt 开发、评测实验、Trace 观测三段闭环，Go DDD + React；Release 节奏与代码活跃脱节。",
        "card_path": "db/repos/coze-dev__coze-loop.md",
        "snapshot": {
          "stars": 5803,
          "last_tag": "v1.5.1",
          "last_sha": "36b9796878604bc87e0fadd047dc27e89dfe8c26",
          "last_tree_hash": "c2ff9d98d617",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "cuichen01",
          "kidkidkid",
          "lsy357",
          "mocayo",
          "tpfz"
        ],
        "force_deep_read": false
      },
      "tencent/weknora": {
        "full_name": "tencent/weknora",
        "url": "https://github.com/tencent/weknora",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 88.3,
        "score_breakdown": {
          "code": 100.0,
          "builder": 80.0,
          "demand": 100.0,
          "momentum": 71.6,
          "penalty": 0.0
        },
        "tags": [
          "enterprise-rag",
          "document-parsing",
          "llm-wiki",
          "agent-sandbox"
        ],
        "one_liner": "腾讯开源的企业知识平台：RAG + 推理 Agent + 自维护 Wiki，覆盖飞书/Confluence 等多源与 IM 分发；评分已用 GitHub API 近 30 天实测校准。",
        "card_path": "db/repos/tencent__weknora.md",
        "snapshot": {
          "stars": 38510,
          "last_tag": "v0.9.1",
          "last_sha": "c3786353b79b0541ebd5c37b40b6fbd905053ef6",
          "last_tree_hash": "ddfec49ac57b",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "Winoren",
          "Yzzz88",
          "begoniezhao",
          "lyingbug",
          "voidkey"
        ],
        "force_deep_read": false
      },
      "ggml-org/llama.cpp": {
        "full_name": "ggml-org/llama.cpp",
        "url": "https://github.com/ggml-org/llama.cpp",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 88.7,
        "score_breakdown": {
          "code": 100.0,
          "builder": 100.0,
          "demand": 79.5,
          "momentum": 69.3,
          "penalty": 0.0
        },
        "tags": [
          "local-inference",
          "quantization"
        ],
        "one_liner": "C/C++ LLM 推理引擎与 GGUF 生态核心：多后端、量化前沿、每日构建，本地/端侧推理事实标准。",
        "card_path": "db/repos/ggml-org__llama.cpp.md",
        "snapshot": {
          "stars": 136740,
          "last_tag": "v1.1.0",
          "last_sha": "8e23278c7c36f4429fb237467d50e2935a91e655",
          "last_tree_hash": "f6d3002c8965",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [
          "CISC",
          "JohannesGaessler",
          "ggerganov",
          "ngxson",
          "slaren"
        ],
        "force_deep_read": false
      },
      "BerriAI/litellm": {
        "full_name": "BerriAI/litellm",
        "url": "https://github.com/BerriAI/litellm",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [
          "license_noassertion"
        ],
        "repo_score": 61.2,
        "score_breakdown": {
          "code": 100.0,
          "builder": 0.0,
          "demand": 91.4,
          "momentum": 66.5,
          "penalty": 0.0
        },
        "tags": [
          "mcp-gateway",
          "observability",
          "tool-calling"
        ],
        "one_liner": "OpenAI/Anthropic 兼容的自托管 AI Gateway：统一 100+ LLM 的 SSE streaming 与 tool calls 代理，带成本追踪、日志与 MCP Gateway。",
        "card_path": "db/repos/BerriAI__litellm.md",
        "snapshot": {
          "stars": 64180,
          "last_tag": "v1.111.0",
          "last_sha": "8e695e5bd2e0cb1ea0e19101d0bec2aab3cc044a",
          "last_tree_hash": "7948588e91e6",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [],
        "force_deep_read": false
      },
      "conductor-oss/conductor": {
        "full_name": "conductor-oss/conductor",
        "url": "https://github.com/conductor-oss/conductor",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 45.4,
        "score_breakdown": {
          "code": 100.0,
          "builder": 0.0,
          "demand": 46.5,
          "momentum": 43.7,
          "penalty": 0.0
        },
        "tags": [
          "long-horizon-agent",
          "observability"
        ],
        "one_liner": "Netflix 出身的 durable workflow/Agent 执行引擎：idempotency key 幂等启动、pause/resume、retry 与完整 event history。",
        "card_path": "db/repos/conductor-oss__conductor.md",
        "snapshot": {
          "stars": 32529,
          "last_tag": "v3.34.5",
          "last_sha": "f7c6772ffaac5510fff6e654edae063d4239fe7b",
          "last_tree_hash": "38ba2724ad0f",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [],
        "force_deep_read": false
      },
      "dapr/dapr": {
        "full_name": "dapr/dapr",
        "url": "https://github.com/dapr/dapr",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 43.1,
        "score_breakdown": {
          "code": 100.0,
          "builder": 0.0,
          "demand": 45.2,
          "momentum": 33.9,
          "penalty": 0.0
        },
        "tags": [
          "long-horizon-agent",
          "observability",
          "security-guardrails"
        ],
        "one_liner": "Kubernetes/edge 的 durable execution runtime：Workflow + Actors + Pub/Sub，提供 pause/resume、history API、retries 与访问策略。",
        "card_path": "db/repos/dapr__dapr.md",
        "snapshot": {
          "stars": 26229,
          "last_tag": "v1.19.2",
          "last_sha": "35d4f504b1771262c34d26aa4819166c95f00779",
          "last_tree_hash": "5da0920b6803",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [],
        "force_deep_read": false
      },
      "Portkey-AI/gateway": {
        "full_name": "Portkey-AI/gateway",
        "url": "https://github.com/Portkey-AI/gateway",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [
          "stale_releases"
        ],
        "repo_score": 47.1,
        "score_breakdown": {
          "code": 100.0,
          "builder": 0.0,
          "demand": 54.3,
          "momentum": 42.7,
          "penalty": 0.0
        },
        "tags": [
          "mcp-gateway",
          "observability",
          "tool-calling"
        ],
        "one_liner": "TypeScript AI Gateway：OpenAI 兼容路由多 provider LLM，SSE streaming 与 tool calls 转换、guardrails 与请求日志，含 MCP Gateway。",
        "card_path": "db/repos/Portkey-AI__gateway.md",
        "snapshot": {
          "stars": 13465,
          "last_tag": "v1.15.2",
          "last_sha": "669825cbe89ee51569918b8f78a9db486fd69dd4",
          "last_tree_hash": "88e70f5375e3",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [],
        "force_deep_read": false
      },
      "dagucloud/dagu": {
        "full_name": "dagucloud/dagu",
        "url": "https://github.com/dagucloud/dagu",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [
          "gpl3_license"
        ],
        "repo_score": 52.5,
        "score_breakdown": {
          "code": 100.0,
          "builder": 0.0,
          "demand": 73.0,
          "momentum": 46.2,
          "penalty": 0.0
        },
        "tags": [
          "long-horizon-agent",
          "observability"
        ],
        "one_liner": "单二进制 self-hosted workflow engine：YAML DAG 调度、retry、human task 暂停/恢复与 run history，支持 coordinator/worker 分布式派单。",
        "card_path": "db/repos/dagucloud__dagu.md",
        "snapshot": {
          "stars": 4723,
          "last_tag": "v2.27.0",
          "last_sha": "6895a0b537d9a0f830ba8bfed9884ac007813484",
          "last_tree_hash": "9a284619cde1",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-28"
        },
        "associated_builders": [],
        "force_deep_read": false
      },
      "ArchiveBox/ArchiveBox": {
        "full_name": "ArchiveBox/ArchiveBox",
        "url": "https://github.com/ArchiveBox/ArchiveBox",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 39.0,
        "score_breakdown": {
          "code": 67.2,
          "builder": 0.0,
          "demand": 52.0,
          "momentum": 46.1,
          "penalty": 0.0
        },
        "tags": [
          "browser-automation",
          "local-memory",
          "cli-workflow"
        ],
        "one_liner": "自托管网页归档器，以 Crawl、Snapshot 和 ArchiveResult 组织多格式保存与失败插件重跑。",
        "card_path": "db/repos/ArchiveBox__ArchiveBox.md",
        "snapshot": {
          "stars": 29129,
          "last_tag": "v0.9.77",
          "last_sha": "3396d164ca5013547d5470b81eee72f76d05128b",
          "last_tree_hash": "1edd01a1f445",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-30"
        },
        "associated_builders": [],
        "force_deep_read": false
      },
      "linkwarden/linkwarden": {
        "full_name": "linkwarden/linkwarden",
        "url": "https://github.com/linkwarden/linkwarden",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 35.7,
        "score_breakdown": {
          "code": 51.5,
          "builder": 0.0,
          "demand": 51.7,
          "momentum": 49.6,
          "penalty": 0.0
        },
        "tags": [
          "browser-automation",
          "document-parsing",
          "local-memory"
        ],
        "one_liner": "面向团队的自托管收藏与网页留存工具，通过浏览器 worker 生成可读正文、图像、PDF 与离线页面。",
        "card_path": "db/repos/linkwarden__linkwarden.md",
        "snapshot": {
          "stars": 20574,
          "last_tag": "v2.17.0",
          "last_sha": "24adcc146ba356632859a1e8adb4bffae2874d11",
          "last_tree_hash": "92115a4956b8",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-30"
        },
        "associated_builders": [],
        "force_deep_read": false
      },
      "mozilla/readability": {
        "full_name": "mozilla/readability",
        "url": "https://github.com/mozilla/readability",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [
          "low_recent_activity",
          "no_releases"
        ],
        "repo_score": 0.0,
        "score_breakdown": {
          "code": 39.4,
          "builder": 0.0,
          "demand": 21.4,
          "momentum": 30.9,
          "penalty": 40.0
        },
        "tags": [
          "document-parsing",
          "context-compaction"
        ],
        "one_liner": "Firefox Reader View 使用的 DOM 正文提取库，输出正文、作者与站点等元数据。",
        "card_path": "db/repos/mozilla__readability.md",
        "snapshot": {
          "stars": 11568,
          "last_tag": "0.6.0",
          "last_sha": "ab4027a8b37669745016869a37a504727992b2ba",
          "last_tree_hash": "9366b0abb582",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-30"
        },
        "associated_builders": [],
        "force_deep_read": false
      },
      "adbar/trafilatura": {
        "full_name": "adbar/trafilatura",
        "url": "https://github.com/adbar/trafilatura",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 10.7,
        "score_breakdown": {
          "code": 100.0,
          "builder": 0.0,
          "demand": 70.9,
          "momentum": 40.1,
          "penalty": 40.0
        },
        "tags": [
          "document-parsing",
          "cli-workflow",
          "context-compaction"
        ],
        "one_liner": "Python 网页正文与元数据提取器，支持精度/召回级联、来源候选与离线结构化输出。",
        "card_path": "db/repos/adbar__trafilatura.md",
        "snapshot": {
          "stars": 7267,
          "last_tag": "v2.4.0",
          "last_sha": "f2345ea79039820140c667c5e842856544f9b011",
          "last_tree_hash": "86ec9d08454f",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-30"
        },
        "associated_builders": [],
        "force_deep_read": false
      },
      "maximhq/bifrost": {
        "full_name": "maximhq/bifrost",
        "url": "https://github.com/maximhq/bifrost",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [],
        "repo_score": 61.0,
        "score_breakdown": {
          "code": 100.0,
          "builder": 0.0,
          "demand": 100.0,
          "momentum": 55.1,
          "penalty": 0.0
        },
        "tags": [
          "mcp-gateway",
          "observability",
          "security-guardrails"
        ],
        "one_liner": "Go 模型与 MCP 网关，分离路由、上游失败回退、虚拟密钥政策以及尝试级用量记录。",
        "card_path": "db/repos/maximhq__bifrost.md",
        "snapshot": {
          "stars": 10123,
          "last_tag": "transports/v2.7.0",
          "last_sha": "38e217088aad3e87e8fee6b2f8ea2c666f0d037f",
          "last_tree_hash": "df36b73a5de0",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-30"
        },
        "associated_builders": [],
        "force_deep_read": false
      },
      "Helicone/helicone": {
        "full_name": "Helicone/helicone",
        "url": "https://github.com/Helicone/helicone",
        "status": "indexed",
        "repo_type": "code_runtime",
        "data_flags": [
          "stale_releases",
          "low_recent_activity"
        ],
        "repo_score": 30.2,
        "score_breakdown": {
          "code": 46.8,
          "builder": 0.0,
          "demand": 48.1,
          "momentum": 32.2,
          "penalty": 0.0
        },
        "tags": [
          "observability",
          "security-guardrails"
        ],
        "one_liner": "LLM 观测与兼容网关，显式枚举自带密钥和平台付费尝试，并在执行器中接入余额预留及指标。",
        "card_path": "db/repos/Helicone__helicone.md",
        "snapshot": {
          "stars": 6296,
          "last_tag": "v2025.08.21-1",
          "last_sha": "9254d10e5f11af76912f050e6198f274abc2f005",
          "last_tree_hash": "b16eaed03c76",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-30"
        },
        "associated_builders": [],
        "force_deep_read": false
      },
      "benchflow-ai/skillsbench": {
        "full_name": "benchflow-ai/skillsbench",
        "url": "https://github.com/benchflow-ai/skillsbench",
        "status": "indexed",
        "repo_type": "spec_and_skills",
        "data_flags": [
          "low_recent_activity"
        ],
        "repo_score": 27.8,
        "score_breakdown": {
          "code": 39.9,
          "builder": 0.0,
          "demand": 46.0,
          "momentum": 31.6,
          "penalty": 0.0
        },
        "tags": [
          "agent-skills",
          "agent-eval",
          "agent-sandbox"
        ],
        "one_liner": "Agent Skill 对照评测基准，以固定任务、容器、Oracle 和独立 verifier 比较宿主及有无 Skill 的结果。",
        "card_path": "db/repos/benchflow-ai__skillsbench.md",
        "snapshot": {
          "stars": 1940,
          "last_tag": "v1.1",
          "last_sha": "2adce5ab404c0820cb791486f27c44f09df4cfde",
          "last_tree_hash": "f3d3d432a475",
          "last_checked_at": "2026-11-30",
          "last_read_at": "2026-11-30"
        },
        "associated_builders": [],
        "force_deep_read": false
      }
    }
  },
  "builders_index": {
    "_schema": {
      "description": "核心人物权重库（Builder Graph），记录人物分数、分层及近30天动向",
      "item_fields": {
        "login": "github_login",
        "name": "Display Name",
        "url": "https://github.com/login",
        "tier": "S | A | B",
        "manual_lock": false,
        "builder_weight": "0-100",
        "weight_multiplier": "3.0 | 1.5 | 0.8",
        "openrank_12m_avg": 0,
        "core_repos": [
          "owner/repo"
        ],
        "recent_signals_30d": [
          {
            "repo": "owner/new-repo",
            "event_type": "created | active_commit | starred",
            "tags": [
              "capability-tag"
            ],
            "observed_at": "YYYY-MM-DD"
          }
        ],
        "last_checked_at": "YYYY-MM-DD"
      }
    },
    "updated_at": "2026-11-30",
    "items": {
      "karpathy": {
        "login": "karpathy",
        "name": "Andrej Karpathy",
        "url": "https://github.com/karpathy",
        "tier": "S",
        "manual_lock": true,
        "builder_weight": 95,
        "weight_multiplier": 3.0,
        "openrank_12m_avg": 2.82,
        "core_repos": [
          "karpathy/llm-council"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "simonw": {
        "login": "simonw",
        "name": "Simon Willison",
        "url": "https://github.com/simonw",
        "tier": "S",
        "manual_lock": true,
        "builder_weight": 92,
        "weight_multiplier": 3.0,
        "openrank_12m_avg": 9.63,
        "core_repos": [
          "simonw/LLM",
          "simonw/tools"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "steipete": {
        "login": "steipete",
        "name": "Peter Steinberger",
        "url": "https://github.com/steipete",
        "tier": "S",
        "manual_lock": true,
        "builder_weight": 90,
        "weight_multiplier": 3.0,
        "openrank_12m_avg": 218.73,
        "core_repos": [
          "openclaw/openclaw"
        ],
        "recent_signals_30d": [
          {
            "repo": "openclaw/openclaw",
            "event_type": "core_repo",
            "tags": [
              "personal-agent",
              "agent-skills",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "jlowin": {
        "login": "jlowin",
        "name": "Jeremiah Lowin",
        "url": "https://github.com/jlowin",
        "tier": "S",
        "manual_lock": true,
        "builder_weight": 88,
        "weight_multiplier": 3.0,
        "openrank_12m_avg": 21.81,
        "core_repos": [
          "PrefectHQ/fastmcp"
        ],
        "recent_signals_30d": [
          {
            "repo": "PrefectHQ/fastmcp",
            "event_type": "core_repo",
            "tags": [
              "mcp-server",
              "tool-calling",
              "agent-skills"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "ggerganov": {
        "login": "ggerganov",
        "name": "Georgi Gerganov",
        "url": "https://github.com/ggerganov",
        "tier": "S",
        "manual_lock": true,
        "builder_weight": 95,
        "weight_multiplier": 3.0,
        "openrank_12m_avg": 20.29,
        "core_repos": [
          "ggml-org/llama.cpp"
        ],
        "recent_signals_30d": [
          {
            "repo": "ggml-org/llama.cpp",
            "event_type": "core_repo",
            "tags": [
              "local-inference",
              "quantization"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "rlancemartin": {
        "login": "rlancemartin",
        "name": "rlancemartin",
        "url": "https://github.com/rlancemartin",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 49.6,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 5.5,
        "core_repos": [
          "anthropics/skills"
        ],
        "recent_signals_30d": [
          {
            "repo": "anthropics/skills",
            "event_type": "core_repo",
            "tags": [
              "agent-skills",
              "tool-calling",
              "document-parsing"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "klazuka": {
        "login": "klazuka",
        "name": "klazuka",
        "url": "https://github.com/klazuka",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 44.2,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 1.04,
        "core_repos": [
          "anthropics/skills"
        ],
        "recent_signals_30d": [
          {
            "repo": "anthropics/skills",
            "event_type": "core_repo",
            "tags": [
              "agent-skills",
              "tool-calling",
              "document-parsing"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "cj-ant": {
        "login": "cj-ant",
        "name": "cj-ant",
        "url": "https://github.com/cj-ant",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "anthropics/skills"
        ],
        "recent_signals_30d": [
          {
            "repo": "anthropics/skills",
            "event_type": "core_repo",
            "tags": [
              "agent-skills",
              "tool-calling",
              "document-parsing"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "peterlai-ant": {
        "login": "peterlai-ant",
        "name": "peterlai-ant",
        "url": "https://github.com/peterlai-ant",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "anthropics/skills"
        ],
        "recent_signals_30d": [
          {
            "repo": "anthropics/skills",
            "event_type": "core_repo",
            "tags": [
              "agent-skills",
              "tool-calling",
              "document-parsing"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "ericharmeling": {
        "login": "ericharmeling",
        "name": "ericharmeling",
        "url": "https://github.com/ericharmeling",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 44.3,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 1.11,
        "core_repos": [
          "anthropics/skills"
        ],
        "recent_signals_30d": [
          {
            "repo": "anthropics/skills",
            "event_type": "core_repo",
            "tags": [
              "agent-skills",
              "tool-calling",
              "document-parsing"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "poteat": {
        "login": "poteat",
        "name": "poteat",
        "url": "https://github.com/poteat",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "anthropics/claude-code"
        ],
        "recent_signals_30d": [
          {
            "repo": "anthropics/claude-code",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-skills",
              "mcp-server"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "bcherny": {
        "login": "bcherny",
        "name": "bcherny",
        "url": "https://github.com/bcherny",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 48.1,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 4.24,
        "core_repos": [
          "anthropics/claude-code"
        ],
        "recent_signals_30d": [
          {
            "repo": "anthropics/claude-code",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-skills",
              "mcp-server"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "ant-kurt": {
        "login": "ant-kurt",
        "name": "ant-kurt",
        "url": "https://github.com/ant-kurt",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 48.1,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 4.28,
        "core_repos": [
          "anthropics/claude-code"
        ],
        "recent_signals_30d": [
          {
            "repo": "anthropics/claude-code",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-skills",
              "mcp-server"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "ashwin-ant": {
        "login": "ashwin-ant",
        "name": "ashwin-ant",
        "url": "https://github.com/ashwin-ant",
        "tier": "A",
        "manual_lock": false,
        "builder_weight": 60.9,
        "weight_multiplier": 1.5,
        "openrank_12m_avg": 14.91,
        "core_repos": [
          "anthropics/claude-code"
        ],
        "recent_signals_30d": [
          {
            "repo": "anthropics/claude-code",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-skills",
              "mcp-server"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "bogini": {
        "login": "bogini",
        "name": "bogini",
        "url": "https://github.com/bogini",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 46.0,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 2.51,
        "core_repos": [
          "anthropics/claude-code"
        ],
        "recent_signals_30d": [
          {
            "repo": "anthropics/claude-code",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-skills",
              "mcp-server"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "jif-oai": {
        "login": "jif-oai",
        "name": "jif-oai",
        "url": "https://github.com/jif-oai",
        "tier": "A",
        "manual_lock": false,
        "builder_weight": 61.7,
        "weight_multiplier": 1.5,
        "openrank_12m_avg": 15.6,
        "core_repos": [
          "openai/codex"
        ],
        "recent_signals_30d": [
          {
            "repo": "openai/codex",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "etraut-openai": {
        "login": "etraut-openai",
        "name": "etraut-openai",
        "url": "https://github.com/etraut-openai",
        "tier": "A",
        "manual_lock": false,
        "builder_weight": 69.6,
        "weight_multiplier": 1.5,
        "openrank_12m_avg": 22.19,
        "core_repos": [
          "openai/codex"
        ],
        "recent_signals_30d": [
          {
            "repo": "openai/codex",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "bolinfest": {
        "login": "bolinfest",
        "name": "bolinfest",
        "url": "https://github.com/bolinfest",
        "tier": "A",
        "manual_lock": false,
        "builder_weight": 73.0,
        "weight_multiplier": 1.5,
        "openrank_12m_avg": 29.78,
        "core_repos": [
          "openai/codex"
        ],
        "recent_signals_30d": [
          {
            "repo": "openai/codex",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "pakrym-oai": {
        "login": "pakrym-oai",
        "name": "pakrym-oai",
        "url": "https://github.com/pakrym-oai",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 58.9,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 13.22,
        "core_repos": [
          "openai/codex"
        ],
        "recent_signals_30d": [
          {
            "repo": "openai/codex",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "aibrahim-oai": {
        "login": "aibrahim-oai",
        "name": "aibrahim-oai",
        "url": "https://github.com/aibrahim-oai",
        "tier": "A",
        "manual_lock": false,
        "builder_weight": 72.5,
        "weight_multiplier": 1.5,
        "openrank_12m_avg": 24.6,
        "core_repos": [
          "openai/codex"
        ],
        "recent_signals_30d": [
          {
            "repo": "openai/codex",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "scidomino": {
        "login": "scidomino",
        "name": "scidomino",
        "url": "https://github.com/scidomino",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.7,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 11.43,
        "core_repos": [
          "google-gemini/gemini-cli"
        ],
        "recent_signals_30d": [
          {
            "repo": "google-gemini/gemini-cli",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-harness",
              "agent-skills"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "NTaylorMullen": {
        "login": "NTaylorMullen",
        "name": "NTaylorMullen",
        "url": "https://github.com/NTaylorMullen",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 51.8,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 7.33,
        "core_repos": [
          "google-gemini/gemini-cli"
        ],
        "recent_signals_30d": [
          {
            "repo": "google-gemini/gemini-cli",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-harness",
              "agent-skills"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "abhipatel12": {
        "login": "abhipatel12",
        "name": "abhipatel12",
        "url": "https://github.com/abhipatel12",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 52.4,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 7.85,
        "core_repos": [
          "google-gemini/gemini-cli"
        ],
        "recent_signals_30d": [
          {
            "repo": "google-gemini/gemini-cli",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-harness",
              "agent-skills"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "jacob314": {
        "login": "jacob314",
        "name": "jacob314",
        "url": "https://github.com/jacob314",
        "tier": "A",
        "manual_lock": false,
        "builder_weight": 60.9,
        "weight_multiplier": 1.5,
        "openrank_12m_avg": 14.91,
        "core_repos": [
          "google-gemini/gemini-cli"
        ],
        "recent_signals_30d": [
          {
            "repo": "google-gemini/gemini-cli",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-harness",
              "agent-skills"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "SandyTao520": {
        "login": "SandyTao520",
        "name": "SandyTao520",
        "url": "https://github.com/SandyTao520",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 53.0,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 8.32,
        "core_repos": [
          "google-gemini/gemini-cli"
        ],
        "recent_signals_30d": [
          {
            "repo": "google-gemini/gemini-cli",
            "event_type": "core_repo",
            "tags": [
              "coding-agent",
              "cli-workflow",
              "agent-harness",
              "agent-skills"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "tianyicui": {
        "login": "tianyicui",
        "name": "tianyicui",
        "url": "https://github.com/tianyicui",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "deepseek-ai/deepseek-harness"
        ],
        "recent_signals_30d": [
          {
            "repo": "deepseek-ai/deepseek-harness",
            "event_type": "core_repo",
            "tags": [
              "agent-harness",
              "tool-calling",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "LegGasai": {
        "login": "LegGasai",
        "name": "LegGasai",
        "url": "https://github.com/LegGasai",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "deepseek-ai/deepseek-harness"
        ],
        "recent_signals_30d": [
          {
            "repo": "deepseek-ai/deepseek-harness",
            "event_type": "core_repo",
            "tags": [
              "agent-harness",
              "tool-calling",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "imccyu": {
        "login": "imccyu",
        "name": "imccyu",
        "url": "https://github.com/imccyu",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "deepseek-ai/deepseek-harness"
        ],
        "recent_signals_30d": [
          {
            "repo": "deepseek-ai/deepseek-harness",
            "event_type": "core_repo",
            "tags": [
              "agent-harness",
              "tool-calling",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "CreatixChu": {
        "login": "CreatixChu",
        "name": "CreatixChu",
        "url": "https://github.com/CreatixChu",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "deepseek-ai/deepseek-harness"
        ],
        "recent_signals_30d": [
          {
            "repo": "deepseek-ai/deepseek-harness",
            "event_type": "core_repo",
            "tags": [
              "agent-harness",
              "tool-calling",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "turtle1999": {
        "login": "turtle1999",
        "name": "turtle1999",
        "url": "https://github.com/turtle1999",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "deepseek-ai/deepseek-harness"
        ],
        "recent_signals_30d": [
          {
            "repo": "deepseek-ai/deepseek-harness",
            "event_type": "core_repo",
            "tags": [
              "agent-harness",
              "tool-calling",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "cliffhall": {
        "login": "cliffhall",
        "name": "cliffhall",
        "url": "https://github.com/cliffhall",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 52.8,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 8.13,
        "core_repos": [
          "modelcontextprotocol/servers"
        ],
        "recent_signals_30d": [
          {
            "repo": "modelcontextprotocol/servers",
            "event_type": "core_repo",
            "tags": [
              "mcp-server",
              "tool-calling",
              "local-memory"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "olaservo": {
        "login": "olaservo",
        "name": "olaservo",
        "url": "https://github.com/olaservo",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 55.0,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 9.98,
        "core_repos": [
          "modelcontextprotocol/servers"
        ],
        "recent_signals_30d": [
          {
            "repo": "modelcontextprotocol/servers",
            "event_type": "core_repo",
            "tags": [
              "mcp-server",
              "tool-calling",
              "local-memory"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "tadasant": {
        "login": "tadasant",
        "name": "tadasant",
        "url": "https://github.com/tadasant",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 49.1,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 5.08,
        "core_repos": [
          "modelcontextprotocol/servers"
        ],
        "recent_signals_30d": [
          {
            "repo": "modelcontextprotocol/servers",
            "event_type": "core_repo",
            "tags": [
              "mcp-server",
              "tool-calling",
              "local-memory"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "jspahrsummers": {
        "login": "jspahrsummers",
        "name": "jspahrsummers",
        "url": "https://github.com/jspahrsummers",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 48.6,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 4.69,
        "core_repos": [
          "modelcontextprotocol/servers"
        ],
        "recent_signals_30d": [
          {
            "repo": "modelcontextprotocol/servers",
            "event_type": "core_repo",
            "tags": [
              "mcp-server",
              "tool-calling",
              "local-memory"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "dsp-ant": {
        "login": "dsp-ant",
        "name": "dsp-ant",
        "url": "https://github.com/dsp-ant",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 49.2,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 5.13,
        "core_repos": [
          "modelcontextprotocol/servers"
        ],
        "recent_signals_30d": [
          {
            "repo": "modelcontextprotocol/servers",
            "event_type": "core_repo",
            "tags": [
              "mcp-server",
              "tool-calling",
              "local-memory"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "zzstoatzz": {
        "login": "zzstoatzz",
        "name": "zzstoatzz",
        "url": "https://github.com/zzstoatzz",
        "tier": "A",
        "manual_lock": false,
        "builder_weight": 71.6,
        "weight_multiplier": 1.5,
        "openrank_12m_avg": 23.85,
        "core_repos": [
          "PrefectHQ/fastmcp"
        ],
        "recent_signals_30d": [
          {
            "repo": "PrefectHQ/fastmcp",
            "event_type": "core_repo",
            "tags": [
              "mcp-server",
              "tool-calling",
              "agent-skills"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "strawgate": {
        "login": "strawgate",
        "name": "strawgate",
        "url": "https://github.com/strawgate",
        "tier": "A",
        "manual_lock": false,
        "builder_weight": 72.1,
        "weight_multiplier": 1.5,
        "openrank_12m_avg": 24.21,
        "core_repos": [
          "PrefectHQ/fastmcp"
        ],
        "recent_signals_30d": [
          {
            "repo": "PrefectHQ/fastmcp",
            "event_type": "core_repo",
            "tags": [
              "mcp-server",
              "tool-calling",
              "agent-skills"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "asasemahmed": {
        "login": "asasemahmed",
        "name": "asasemahmed",
        "url": "https://github.com/asasemahmed",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "PrefectHQ/fastmcp"
        ],
        "recent_signals_30d": [
          {
            "repo": "PrefectHQ/fastmcp",
            "event_type": "core_repo",
            "tags": [
              "mcp-server",
              "tool-calling",
              "agent-skills"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "chrisguidry": {
        "login": "chrisguidry",
        "name": "chrisguidry",
        "url": "https://github.com/chrisguidry",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 50.1,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 5.93,
        "core_repos": [
          "PrefectHQ/fastmcp"
        ],
        "recent_signals_30d": [
          {
            "repo": "PrefectHQ/fastmcp",
            "event_type": "core_repo",
            "tags": [
              "mcp-server",
              "tool-calling",
              "agent-skills"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "vincentkoc": {
        "login": "vincentkoc",
        "name": "vincentkoc",
        "url": "https://github.com/vincentkoc",
        "tier": "A",
        "manual_lock": false,
        "builder_weight": 73.0,
        "weight_multiplier": 1.5,
        "openrank_12m_avg": 61.3,
        "core_repos": [
          "openclaw/openclaw"
        ],
        "recent_signals_30d": [
          {
            "repo": "openclaw/openclaw",
            "event_type": "core_repo",
            "tags": [
              "personal-agent",
              "agent-skills",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "shakkernerd": {
        "login": "shakkernerd",
        "name": "shakkernerd",
        "url": "https://github.com/shakkernerd",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 52.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 7.94,
        "core_repos": [
          "openclaw/openclaw"
        ],
        "recent_signals_30d": [
          {
            "repo": "openclaw/openclaw",
            "event_type": "core_repo",
            "tags": [
              "personal-agent",
              "agent-skills",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "obviyus": {
        "login": "obviyus",
        "name": "obviyus",
        "url": "https://github.com/obviyus",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 53.4,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 8.69,
        "core_repos": [
          "openclaw/openclaw"
        ],
        "recent_signals_30d": [
          {
            "repo": "openclaw/openclaw",
            "event_type": "core_repo",
            "tags": [
              "personal-agent",
              "agent-skills",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "RomneyDa": {
        "login": "RomneyDa",
        "name": "RomneyDa",
        "url": "https://github.com/RomneyDa",
        "tier": "A",
        "manual_lock": false,
        "builder_weight": 63.8,
        "weight_multiplier": 1.5,
        "openrank_12m_avg": 17.36,
        "core_repos": [
          "openclaw/openclaw"
        ],
        "recent_signals_30d": [
          {
            "repo": "openclaw/openclaw",
            "event_type": "core_repo",
            "tags": [
              "personal-agent",
              "agent-skills",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "MagMueller": {
        "login": "MagMueller",
        "name": "MagMueller",
        "url": "https://github.com/MagMueller",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 57.6,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 12.17,
        "core_repos": [
          "browser-use/browser-use"
        ],
        "recent_signals_30d": [
          {
            "repo": "browser-use/browser-use",
            "event_type": "core_repo",
            "tags": [
              "browser-automation",
              "computer-use",
              "mcp-server"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "pirate": {
        "login": "pirate",
        "name": "pirate",
        "url": "https://github.com/pirate",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 51.6,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 7.18,
        "core_repos": [
          "browser-use/browser-use"
        ],
        "recent_signals_30d": [
          {
            "repo": "browser-use/browser-use",
            "event_type": "core_repo",
            "tags": [
              "browser-automation",
              "computer-use",
              "mcp-server"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "gregpr07": {
        "login": "gregpr07",
        "name": "gregpr07",
        "url": "https://github.com/gregpr07",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 46.0,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 2.46,
        "core_repos": [
          "browser-use/browser-use"
        ],
        "recent_signals_30d": [
          {
            "repo": "browser-use/browser-use",
            "event_type": "core_repo",
            "tags": [
              "browser-automation",
              "computer-use",
              "mcp-server"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "mertunsall": {
        "login": "mertunsall",
        "name": "mertunsall",
        "url": "https://github.com/mertunsall",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 53.0,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 8.32,
        "core_repos": [
          "browser-use/browser-use"
        ],
        "recent_signals_30d": [
          {
            "repo": "browser-use/browser-use",
            "event_type": "core_repo",
            "tags": [
              "browser-automation",
              "computer-use",
              "mcp-server"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "sauravpanda": {
        "login": "sauravpanda",
        "name": "sauravpanda",
        "url": "https://github.com/sauravpanda",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 52.8,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 8.14,
        "core_repos": [
          "browser-use/browser-use"
        ],
        "recent_signals_30d": [
          {
            "repo": "browser-use/browser-use",
            "event_type": "core_repo",
            "tags": [
              "browser-automation",
              "computer-use",
              "mcp-server"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "MagicCube": {
        "login": "MagicCube",
        "name": "MagicCube",
        "url": "https://github.com/MagicCube",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "bytedance/deer-flow"
        ],
        "recent_signals_30d": [
          {
            "repo": "bytedance/deer-flow",
            "event_type": "core_repo",
            "tags": [
              "long-horizon-agent",
              "multi-agent",
              "agent-skills",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "WillemJiang": {
        "login": "WillemJiang",
        "name": "WillemJiang",
        "url": "https://github.com/WillemJiang",
        "tier": "A",
        "manual_lock": false,
        "builder_weight": 62.4,
        "weight_multiplier": 1.5,
        "openrank_12m_avg": 16.15,
        "core_repos": [
          "bytedance/deer-flow"
        ],
        "recent_signals_30d": [
          {
            "repo": "bytedance/deer-flow",
            "event_type": "core_repo",
            "tags": [
              "long-horizon-agent",
              "multi-agent",
              "agent-skills",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "hetaoBackend": {
        "login": "hetaoBackend",
        "name": "hetaoBackend",
        "url": "https://github.com/hetaoBackend",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 49.4,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 5.34,
        "core_repos": [
          "bytedance/deer-flow"
        ],
        "recent_signals_30d": [
          {
            "repo": "bytedance/deer-flow",
            "event_type": "core_repo",
            "tags": [
              "long-horizon-agent",
              "multi-agent",
              "agent-skills",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "henry-byted": {
        "login": "henry-byted",
        "name": "henry-byted",
        "url": "https://github.com/henry-byted",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "bytedance/deer-flow"
        ],
        "recent_signals_30d": [
          {
            "repo": "bytedance/deer-flow",
            "event_type": "core_repo",
            "tags": [
              "long-horizon-agent",
              "multi-agent",
              "agent-skills",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "hyeonsang010716": {
        "login": "hyeonsang010716",
        "name": "hyeonsang010716",
        "url": "https://github.com/hyeonsang010716",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 46.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 2.9,
        "core_repos": [
          "bytedance/deer-flow"
        ],
        "recent_signals_30d": [
          {
            "repo": "bytedance/deer-flow",
            "event_type": "core_repo",
            "tags": [
              "long-horizon-agent",
              "multi-agent",
              "agent-skills",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "ulivz": {
        "login": "ulivz",
        "name": "ulivz",
        "url": "https://github.com/ulivz",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.9,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 11.58,
        "core_repos": [
          "bytedance/ui-tars-desktop"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "ycjcl868": {
        "login": "ycjcl868",
        "name": "ycjcl868",
        "url": "https://github.com/ycjcl868",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 45.6,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 2.2,
        "core_repos": [
          "bytedance/ui-tars-desktop"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "ZhaoHeh": {
        "login": "ZhaoHeh",
        "name": "ZhaoHeh",
        "url": "https://github.com/ZhaoHeh",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "bytedance/ui-tars-desktop"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "cjraft": {
        "login": "cjraft",
        "name": "cjraft",
        "url": "https://github.com/cjraft",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "bytedance/ui-tars-desktop"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "skychx": {
        "login": "skychx",
        "name": "skychx",
        "url": "https://github.com/skychx",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 46.2,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 2.65,
        "core_repos": [
          "bytedance/ui-tars-desktop"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "lsy357": {
        "login": "lsy357",
        "name": "lsy357",
        "url": "https://github.com/lsy357",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 48.1,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 4.29,
        "core_repos": [
          "coze-dev/coze-loop"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "tpfz": {
        "login": "tpfz",
        "name": "tpfz",
        "url": "https://github.com/tpfz",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 48.6,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 4.65,
        "core_repos": [
          "coze-dev/coze-loop"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "kidkidkid": {
        "login": "kidkidkid",
        "name": "kidkidkid",
        "url": "https://github.com/kidkidkid",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "coze-dev/coze-loop"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "mocayo": {
        "login": "mocayo",
        "name": "mocayo",
        "url": "https://github.com/mocayo",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "coze-dev/coze-loop"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "cuichen01": {
        "login": "cuichen01",
        "name": "cuichen01",
        "url": "https://github.com/cuichen01",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 46.0,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 2.53,
        "core_repos": [
          "coze-dev/coze-loop"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "tqfang": {
        "login": "tqfang",
        "name": "tqfang",
        "url": "https://github.com/tqfang",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "Tencent/SelfEvolvingAgent"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "zhangce01": {
        "login": "zhangce01",
        "name": "zhangce01",
        "url": "https://github.com/zhangce01",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "Tencent/SelfEvolvingAgent"
        ],
        "recent_signals_30d": [],
        "last_checked_at": "2026-11-30"
      },
      "lyingbug": {
        "login": "lyingbug",
        "name": "lyingbug",
        "url": "https://github.com/lyingbug",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 52.0,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 7.49,
        "core_repos": [
          "tencent/weknora"
        ],
        "recent_signals_30d": [
          {
            "repo": "tencent/weknora",
            "event_type": "core_repo",
            "tags": [
              "enterprise-rag",
              "document-parsing",
              "llm-wiki",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "voidkey": {
        "login": "voidkey",
        "name": "voidkey",
        "url": "https://github.com/voidkey",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "tencent/weknora"
        ],
        "recent_signals_30d": [
          {
            "repo": "tencent/weknora",
            "event_type": "core_repo",
            "tags": [
              "enterprise-rag",
              "document-parsing",
              "llm-wiki",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "begoniezhao": {
        "login": "begoniezhao",
        "name": "begoniezhao",
        "url": "https://github.com/begoniezhao",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 46.6,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 3.02,
        "core_repos": [
          "tencent/weknora"
        ],
        "recent_signals_30d": [
          {
            "repo": "tencent/weknora",
            "event_type": "core_repo",
            "tags": [
              "enterprise-rag",
              "document-parsing",
              "llm-wiki",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "Winoren": {
        "login": "Winoren",
        "name": "Winoren",
        "url": "https://github.com/Winoren",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "tencent/weknora"
        ],
        "recent_signals_30d": [
          {
            "repo": "tencent/weknora",
            "event_type": "core_repo",
            "tags": [
              "enterprise-rag",
              "document-parsing",
              "llm-wiki",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "Yzzz88": {
        "login": "Yzzz88",
        "name": "Yzzz88",
        "url": "https://github.com/Yzzz88",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 56.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": null,
        "core_repos": [
          "tencent/weknora"
        ],
        "recent_signals_30d": [
          {
            "repo": "tencent/weknora",
            "event_type": "core_repo",
            "tags": [
              "enterprise-rag",
              "document-parsing",
              "llm-wiki",
              "agent-sandbox"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "ngxson": {
        "login": "ngxson",
        "name": "ngxson",
        "url": "https://github.com/ngxson",
        "tier": "A",
        "manual_lock": false,
        "builder_weight": 62.5,
        "weight_multiplier": 1.5,
        "openrank_12m_avg": 16.26,
        "core_repos": [
          "ggml-org/llama.cpp"
        ],
        "recent_signals_30d": [
          {
            "repo": "ggml-org/llama.cpp",
            "event_type": "core_repo",
            "tags": [
              "local-inference",
              "quantization"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "JohannesGaessler": {
        "login": "JohannesGaessler",
        "name": "JohannesGaessler",
        "url": "https://github.com/JohannesGaessler",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 51.2,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 6.87,
        "core_repos": [
          "ggml-org/llama.cpp"
        ],
        "recent_signals_30d": [
          {
            "repo": "ggml-org/llama.cpp",
            "event_type": "core_repo",
            "tags": [
              "local-inference",
              "quantization"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "CISC": {
        "login": "CISC",
        "name": "CISC",
        "url": "https://github.com/CISC",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 57.5,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 12.06,
        "core_repos": [
          "ggml-org/llama.cpp"
        ],
        "recent_signals_30d": [
          {
            "repo": "ggml-org/llama.cpp",
            "event_type": "core_repo",
            "tags": [
              "local-inference",
              "quantization"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      },
      "slaren": {
        "login": "slaren",
        "name": "slaren",
        "url": "https://github.com/slaren",
        "tier": "B",
        "manual_lock": false,
        "builder_weight": 55.6,
        "weight_multiplier": 0.8,
        "openrank_12m_avg": 10.53,
        "core_repos": [
          "ggml-org/llama.cpp"
        ],
        "recent_signals_30d": [
          {
            "repo": "ggml-org/llama.cpp",
            "event_type": "core_repo",
            "tags": [
              "local-inference",
              "quantization"
            ],
            "observed_at": "2026-11-28"
          }
        ],
        "last_checked_at": "2026-11-30"
      }
    }
  },
  "taxonomy": {
    "version": "1.0.0",
    "updated_at": "2026-11-27",
    "instruction": "执行模型为项目打标签时，必须优先从 canonical_tags 中选择 2~4 个标签；若出现近义词，按 aliases 归并，禁止随意造新词，以保证趋势簇聚合准确。",
    "domains": {
      "agent_architecture": {
        "label": "Agent 架构与编排",
        "canonical_tags": [
          "personal-agent",
          "coding-agent",
          "multi-agent",
          "long-horizon-agent",
          "self-evolving-agent",
          "agent-harness"
        ]
      },
      "tooling_and_protocols": {
        "label": "协议、Skill 与工具生态",
        "canonical_tags": [
          "agent-skills",
          "mcp-server",
          "mcp-gateway",
          "tool-calling",
          "cli-workflow"
        ]
      },
      "execution_and_environment": {
        "label": "执行环境、GUI 与沙箱",
        "canonical_tags": [
          "gui-agent",
          "browser-automation",
          "agent-sandbox",
          "computer-use"
        ]
      },
      "memory_and_knowledge": {
        "label": "记忆、上下文与知识库",
        "canonical_tags": [
          "local-memory",
          "context-compaction",
          "llm-wiki",
          "enterprise-rag",
          "document-parsing"
        ]
      },
      "evaluation_and_ops": {
        "label": "评测、观测与治理",
        "canonical_tags": [
          "agent-eval",
          "observability",
          "prompt-optimization",
          "security-guardrails"
        ]
      },
      "local_and_multimodal": {
        "label": "端侧推理与多模态",
        "canonical_tags": [
          "local-inference",
          "quantization",
          "multimodal-agent",
          "voice-agent"
        ]
      }
    },
    "aliases": {
      "long-term-memory": "local-memory",
      "agent-memory": "local-memory",
      "context-management": "context-compaction",
      "skills": "agent-skills",
      "mcp": "mcp-server",
      "browser-agent": "browser-automation",
      "web-agent": "browser-automation",
      "desktop-agent": "gui-agent",
      "sandbox": "agent-sandbox",
      "rag": "enterprise-rag",
      "evals": "agent-eval",
      "benchmark": "agent-eval",
      "terminal-agent": "coding-agent",
      "autonomous-agent": "long-horizon-agent"
    }
  },
  "scoring_model": {
    "version": "1.1.0",
    "updated_at": "2026-11-28",
    "repo_scoring": {
      "weights": {
        "code_activity": 0.25,
        "builder_endorsement": 0.3,
        "demand_density": 0.25,
        "star_momentum": 0.2
      },
      "formulas": {
        "code_activity": {
          "contributor_multiplier": 12.0,
          "non_doc_ratio_multiplier": 40.0,
          "exclude_bots": true
        },
        "builder_endorsement": {
          "unit": "sum_of_unique_builder_multipliers",
          "score_per_weight_unit": 20.0,
          "org_floor_mode": "max_with_builder_sum"
        },
        "demand_density": {
          "issue_log_multiplier": 8.5,
          "tech_fork_ratio_multiplier": 150.0,
          "tech_fork_ratio_cap": 30.0,
          "issues_disabled_proxy_log_multiplier": 9.0,
          "issues_disabled_fork_star_multiplier": 250.0,
          "issues_disabled_fork_star_cap": 40.0
        },
        "star_momentum": {
          "log2_14d_multiplier": 6.5
        }
      },
      "org_tier_floors": {
        "description": "头部 AI 实验室或核心基础设施官方组织仓保底权重（与关联个人权重和取 max，避免未扩库前官方仓 builder=0，同时防止重复叠加）",
        "tier_s_floor_weight": 2.5,
        "tier_a_floor_weight": 1.5,
        "tier_s_orgs": [
          "anthropics",
          "openai",
          "google-gemini",
          "deepseek-ai",
          "ggml-org",
          "modelcontextprotocol",
          "openclaw"
        ],
        "tier_a_orgs": [
          "bytedance",
          "tencent",
          "coze-dev",
          "prefecthq",
          "browser-use",
          "langchain-ai",
          "huggingface",
          "vllm-project",
          "sgl-project",
          "vercel"
        ]
      },
      "repo_types": {
        "code_runtime": {
          "description": "标准开源代码/运行时项目",
          "exempt_low_code_penalty": false
        },
        "spec_and_skills": {
          "description": "官方协议规范、Skill 包或评测基准仓（允许文档占比高，但仍拒绝 awesome- 列表）",
          "exempt_low_code_penalty": true
        },
        "release_hub": {
          "description": "闭源或半开源产品的官方发布、插件与反馈枢纽仓（需标记 closed_source_core 并过滤发布机器人）",
          "exempt_low_code_penalty": true
        }
      },
      "penalties": {
        "awesome_or_low_code_ratio": {
          "code_file_ratio_below": 0.15,
          "deduct_points": 40
        },
        "high_star_low_activity": {
          "stars_above": 1000,
          "active_code_contributors_30d_max": 1,
          "valid_issues_prs_30d_max": 2,
          "deduct_points": 35
        }
      },
      "routing_thresholds": {
        "daily_must_read_min_score": 65,
        "hidden_gem_queue": {
          "stars_below": 1500,
          "min_builder_score_or": 60,
          "min_code_score_or": 70,
          "min_total_score": 45
        }
      }
    },
    "builder_weighting": {
      "weights": {
        "track_record": 0.4,
        "openrank": 0.3,
        "consistency_90d": 0.2,
        "manual_boost": 0.1
      },
      "tiers": {
        "S": {
          "min_score": 80,
          "multiplier": 3.0,
          "new_repo_trigger": "immediate"
        },
        "A": {
          "min_score": 60,
          "multiplier": 1.5,
          "new_repo_trigger": "active_2_weeks"
        },
        "B": {
          "min_score": 40,
          "multiplier": 0.8,
          "new_repo_trigger": "cluster_only"
        }
      },
      "trend_cluster": {
        "window_days": 30,
        "min_unique_builder_weight_sum": 6.0
      }
    },
    "reread_triggers": {
      "semver_major": true,
      "v0_to_v1": true,
      "ignore_calver_major": true,
      "min_days_since_last_read": 14,
      "min_non_doc_commits": 40,
      "require_core_tree_hash_change": true,
      "star_multiplier": 2.0,
      "min_star_delta": 1000,
      "min_new_sa_builders": 2
    }
  },
  "trend_clusters": [
    {
      "tag": "agent-skills",
      "weight_sum": 33.3,
      "builders": [
        "MagicCube",
        "NTaylorMullen",
        "RomneyDa",
        "SandyTao520",
        "WillemJiang",
        "abhipatel12",
        "ant-kurt",
        "asasemahmed",
        "ashwin-ant",
        "bcherny",
        "bogini",
        "chrisguidry",
        "cj-ant",
        "ericharmeling",
        "henry-byted",
        "hetaoBackend",
        "hyeonsang010716",
        "jacob314",
        "jlowin",
        "klazuka",
        "obviyus",
        "peterlai-ant",
        "poteat",
        "rlancemartin",
        "scidomino",
        "shakkernerd",
        "steipete",
        "strawgate",
        "vincentkoc",
        "zzstoatzz"
      ]
    },
    {
      "tag": "agent-sandbox",
      "weight_sum": 27.1,
      "builders": [
        "CreatixChu",
        "LegGasai",
        "MagicCube",
        "RomneyDa",
        "WillemJiang",
        "Winoren",
        "Yzzz88",
        "aibrahim-oai",
        "begoniezhao",
        "bolinfest",
        "etraut-openai",
        "henry-byted",
        "hetaoBackend",
        "hyeonsang010716",
        "imccyu",
        "jif-oai",
        "lyingbug",
        "obviyus",
        "pakrym-oai",
        "shakkernerd",
        "steipete",
        "tianyicui",
        "turtle1999",
        "vincentkoc",
        "voidkey"
      ]
    },
    {
      "tag": "mcp-server",
      "weight_sum": 20.3,
      "builders": [
        "MagMueller",
        "ant-kurt",
        "asasemahmed",
        "ashwin-ant",
        "bcherny",
        "bogini",
        "chrisguidry",
        "cliffhall",
        "dsp-ant",
        "gregpr07",
        "jlowin",
        "jspahrsummers",
        "mertunsall",
        "olaservo",
        "pirate",
        "poteat",
        "sauravpanda",
        "strawgate",
        "tadasant",
        "zzstoatzz"
      ]
    },
    {
      "tag": "tool-calling",
      "weight_sum": 19.6,
      "builders": [
        "CreatixChu",
        "LegGasai",
        "asasemahmed",
        "chrisguidry",
        "cj-ant",
        "cliffhall",
        "dsp-ant",
        "ericharmeling",
        "imccyu",
        "jlowin",
        "jspahrsummers",
        "klazuka",
        "olaservo",
        "peterlai-ant",
        "rlancemartin",
        "strawgate",
        "tadasant",
        "tianyicui",
        "turtle1999",
        "zzstoatzz"
      ]
    },
    {
      "tag": "coding-agent",
      "weight_sum": 16.2,
      "builders": [
        "NTaylorMullen",
        "SandyTao520",
        "abhipatel12",
        "aibrahim-oai",
        "ant-kurt",
        "ashwin-ant",
        "bcherny",
        "bogini",
        "bolinfest",
        "etraut-openai",
        "jacob314",
        "jif-oai",
        "pakrym-oai",
        "poteat",
        "scidomino"
      ]
    },
    {
      "tag": "cli-workflow",
      "weight_sum": 16.2,
      "builders": [
        "NTaylorMullen",
        "SandyTao520",
        "abhipatel12",
        "aibrahim-oai",
        "ant-kurt",
        "ashwin-ant",
        "bcherny",
        "bogini",
        "bolinfest",
        "etraut-openai",
        "jacob314",
        "jif-oai",
        "pakrym-oai",
        "poteat",
        "scidomino"
      ]
    },
    {
      "tag": "agent-harness",
      "weight_sum": 8.7,
      "builders": [
        "CreatixChu",
        "LegGasai",
        "NTaylorMullen",
        "SandyTao520",
        "abhipatel12",
        "imccyu",
        "jacob314",
        "scidomino",
        "tianyicui",
        "turtle1999"
      ]
    },
    {
      "tag": "document-parsing",
      "weight_sum": 8.0,
      "builders": [
        "Winoren",
        "Yzzz88",
        "begoniezhao",
        "cj-ant",
        "ericharmeling",
        "klazuka",
        "lyingbug",
        "peterlai-ant",
        "rlancemartin",
        "voidkey"
      ]
    },
    {
      "tag": "personal-agent",
      "weight_sum": 7.6,
      "builders": [
        "RomneyDa",
        "obviyus",
        "shakkernerd",
        "steipete",
        "vincentkoc"
      ]
    },
    {
      "tag": "local-inference",
      "weight_sum": 6.9,
      "builders": [
        "CISC",
        "JohannesGaessler",
        "ggerganov",
        "ngxson",
        "slaren"
      ]
    },
    {
      "tag": "quantization",
      "weight_sum": 6.9,
      "builders": [
        "CISC",
        "JohannesGaessler",
        "ggerganov",
        "ngxson",
        "slaren"
      ]
    }
  ],
  "run_logs": [
    {
      "timestamp": "2026-11-30T15:44:19.783385+00:00",
      "run_id": "daily-engine-20261130-154419",
      "mode": "daily_engine",
      "strict_validation": "passed",
      "patrol_status": "ok",
      "repos_checked": 0,
      "repos_deep_read": 0,
      "summary": "daily-engine 完成：严格门禁通过，巡检 ok，生命周期扫描/提示词/看板已按最终状态刷新（dashboard_rc=0）。"
    },
    {
      "run_id": "brain-mvp-20261130",
      "timestamp": "2026-11-30T14:08:48.680129+00:00",
      "mode": "brain_maintenance",
      "repos_checked": 8,
      "repos_deep_read": 0,
      "strict_validation": "passed",
      "warnings": 0,
      "quality_audit": {
        "new_repo_cards": 7,
        "source_isolation": "passed"
      },
      "repo_cards_after": 25,
      "active_repo_cards": 24,
      "idea_review": {
        "p1_synthesized": 2
      },
      "converged_branch_count": 1,
      "private_decisions_count": 2,
      "public_insight_ids": [
        "PAT-004",
        "PAT-005",
        "PAT-006",
        "ANTI-003",
        "ANTI-004",
        "SHIFT-002",
        "SHIFT-003"
      ],
      "purged_repos": [
        "j-256/stream-eval"
      ],
      "purge_blocked": 0,
      "worker_queue": 0,
      "summary": "审校定向研究，完成 2 项方案和 1 个延伸分支裁决，提纯 7 条公开工程条目。严格门禁通过。"
    },
    {
      "run_id": "worker-mvp-20261130-batch2",
      "timestamp": "2026-11-30T14:00:57.469256+00:00",
      "mode": "worker_mission_batch",
      "repos_checked": 3,
      "repos_deep_read": 2,
      "repos_skipped": 1,
      "patrol_status": "ok",
      "strict_validation": "passed",
      "warnings": 0,
      "new_trend_clusters": [],
      "mission_batch": [
        "Helicone/helicone",
        "benchflow-ai/skillsbench",
        "j-256/stream-eval"
      ],
      "skipped_results": [
        {
          "full_name": "j-256/stream-eval",
          "score": 8.7,
          "stars": 0,
          "commits_30d": 0,
          "issues_prs_30d": 0
        }
      ],
      "summary": "定向深读 2 仓并复核跳过 1 仓，严格门禁通过。覆盖平台付费尝试与技能评测样例。"
    },
    {
      "run_id": "worker-mvp-20261130-batch1",
      "timestamp": "2026-11-30T13:56:49.039447+00:00",
      "mode": "worker_mission_batch",
      "repos_checked": 5,
      "repos_deep_read": 5,
      "repos_skipped": 0,
      "patrol_status": "ok",
      "strict_validation": "passed",
      "warnings": 0,
      "new_trend_clusters": [],
      "mission_batch": [
        "ArchiveBox/ArchiveBox",
        "linkwarden/linkwarden",
        "mozilla/readability",
        "adbar/trafilatura",
        "maximhq/bifrost"
      ],
      "summary": "定向深读 5 仓并通过严格门禁。记录网页快照与产物尝试、正文解析回放、网关实际准出控制点。"
    },
    {
      "timestamp": "2026-11-30T13:45:06.645692+00:00",
      "run_id": "daily-engine-20261130-134506",
      "mode": "daily_engine",
      "strict_validation": "passed",
      "patrol_status": "skipped_no_network",
      "repos_checked": 0,
      "repos_deep_read": 0,
      "summary": "daily-engine 完成：严格门禁通过，巡检 skipped_no_network，生命周期扫描/提示词/看板已按最终状态刷新（dashboard_rc=0）。"
    },
    {
      "run_id": "brain-maintenance-20261130",
      "timestamp": "2026-11-30T21:31:39+08:00",
      "mode": "brain_maintenance",
      "summary": "提纯新增 3 条模式、2 条反模式、1 条跨仓趋势与 5 条私有决策。3 张仓卡立碑后移入 macOS 废纸篓。核对工作流暂停、重投及签收边界，完成 2 项 P0 方案和 2 项 P1 阶段评审。队列 8 条，严格门禁零告警。",
      "repos_checked": 8,
      "repos_deep_read": 0,
      "quality_audit": "抽检 5 张近期 Worker 卡，复核 3 张拟淘汰仓卡。已新增覆盖率、业务幂等与独立签收的验收证据约束。",
      "public_insight_ids": [
        "ANTI-001",
        "ANTI-002",
        "PAT-001",
        "PAT-002",
        "PAT-003",
        "SHIFT-001"
      ],
      "private_decisions_count": 5,
      "purged_repos": [
        "deepseek-ai/dsh-superagent-prototype",
        "bytedance/ui-tars-desktop",
        "Tencent/SelfEvolvingAgent"
      ],
      "purge_blocked": 0,
      "repo_cards_before": 21,
      "repo_cards_after": 18,
      "active_repo_cards": 17,
      "idea_review": {
        "p0_synthesized": 2,
        "p1_stage_reviewed": 2,
        "end_to_end_runs": 0,
        "p2_matching_coverage_before": 75.0,
        "p2_matching_coverage_after": 50.0
      },
      "worker_queue": {
        "P0_force_deep_read": 0,
        "P0_idea_gap": 6,
        "P1_extension_branch": 2,
        "P1_seed_patrol": 0,
        "P2_hidden_gem": 0
      },
      "search_queries_run": 8,
      "approved_branch_count": 1,
      "approved_branch_repo_budget": 2,
      "strict_validation": "passed",
      "warnings": 0,
      "regression_tests_passed": 92
    },
    {
      "timestamp": "2026-11-30T13:13:07.543037+00:00",
      "run_id": "daily-engine-20261130-131307",
      "mode": "daily_engine",
      "strict_validation": "passed",
      "patrol_status": "skipped_no_network",
      "repos_checked": 0,
      "repos_deep_read": 0,
      "summary": "daily-engine 完成：严格门禁通过，巡检 skipped_no_network，生命周期扫描/提示词/看板已按最终状态刷新（dashboard_rc=0）。"
    },
    {
      "run_id": "post-worker-recovery-20261128-132027",
      "timestamp": "2026-11-28T13:20:27+08:00",
      "mode": "post_worker_recovery",
      "prior_run_id": "maintenance-20261128-130749",
      "incident": "原生命周期管理入口的仓卡和旧提示词清理代码，以及总控释放锁的代码，均包含永久删除 API。命令在执行前被预检拦截。",
      "resolution": "预检保持启用，独立扫描入口和兼容命令均通过，系统文件锁随进程释放。正式 post-worker 已执行至看板刷新。",
      "document": "docs/post_worker_lifecycle_recovery.md",
      "repos_deep_read": 0,
      "cycle_number": 2,
      "strict_validation": "passed",
      "warnings": 0,
      "post_worker_exit_code": 0,
      "queue_total": 0,
      "queue_counts": {
        "P0_force_deep_read": 0,
        "P0_idea_gap": 0,
        "P1_extension_branch": 0,
        "P1_seed_patrol": 0,
        "P2_hidden_gem": 0
      },
      "circuit_breaker": {
        "open": false,
        "consecutive_strict_failures": 0,
        "reason": ""
      },
      "daily_worker_reads": 0,
      "scan": {
        "checked_file_count": 69,
        "changed_files": [
          "memory/lifecycle_report.json"
        ],
        "active_repos": 17,
        "cards_on_disk": 21,
        "distill_pending": 3,
        "purge_approved": 0,
        "cards_removed": 0
      },
      "summary": "补齐上一轮 Worker 收尾。严格门禁 warnings=0，派单队列为空，生命周期报告、下轮提示词和看板均已刷新。"
    },
    {
      "run_id": "maintenance-20261128-130749",
      "timestamp": "2026-11-28T13:07:49+08:00",
      "mode": "maintenance_and_gem_discovery",
      "summary": "全库巡检成功，未触发重读。按 GitHub 完整分页及 OpenDigger 官方仓名月报将 WeKnora 校准为 88.3 分。冷门候选和派单队列均为 0。",
      "repos_checked": 21,
      "repos_deep_read": 0,
      "repos_skipped": 21,
      "patrol_status": "ok",
      "patrol_errors": 0,
      "misreread_cleared": {
        "openai/codex": true,
        "openclaw/openclaw": true,
        "pending_tasks": 0
      },
      "gem_discovery": {
        "scanned_builders": 17,
        "error_count": 0,
        "new_repos_by_sa_builders": 0,
        "co_starred_by_multiple_builders": 0,
        "top5": []
      },
      "weknora_calibration": {
        "before": {
          "status": "indexed",
          "repo_score": 71.4,
          "score_breakdown": {
            "code": 100.0,
            "builder": 80.0,
            "demand": 89.5,
            "momentum": 0.0,
            "penalty": 0.0
          },
          "data_flags": [
            "opendigger_missing"
          ]
        },
        "after": {
          "repo_score": 88.3,
          "score_breakdown": {
            "code": 100.0,
            "builder": 80.0,
            "demand": 100.0,
            "momentum": 71.6,
            "penalty": 0.0
          },
          "status": "indexed"
        },
        "window_utc": {
          "start": "2026-10-29T05:06:33Z",
          "end": "2026-11-28T05:06:33Z"
        },
        "repo": {
          "default_branch": "main",
          "forks_count": 5400,
          "full_name": "Tencent/WeKnora",
          "has_issues": true,
          "stargazers_count": 38387
        },
        "commits": {
          "commits": 659,
          "unique_nonbot_authors": 125,
          "bot_commits": 1,
          "unlinked_commits": 2
        },
        "issues_prs": {
          "updated": 1474,
          "human_issues": 405,
          "human_prs": 1068,
          "bot_issues": 0,
          "bot_prs": 1,
          "unlinked_issues": 0,
          "unlinked_prs": 0
        },
        "opendigger": {
          "canonical": "Tencent/WeKnora",
          "month": "2026-10",
          "stars": 4414,
          "technical_forks": 680
        },
        "associated_builders": [
          "Winoren",
          "Yzzz88",
          "begoniezhao",
          "lyingbug",
          "voidkey"
        ],
        "metrics": {
          "full_name": "tencent/weknora",
          "active_contributors_30d": 125,
          "non_doc_ratio": 0.7,
          "builder_weight_sum": 4.0,
          "valid_issues_prs_30d": 1473,
          "star_delta_14d": 2060,
          "technical_fork_ratio": 0.1259259259259259,
          "stars": 38387,
          "forks": 5400,
          "opendigger_missing": false,
          "issues_disabled": false,
          "repo_type": "code_runtime"
        },
        "scoring_version": "1.1.0",
        "score": {
          "total": 88.3,
          "route": "daily_must_read",
          "effective_builder_weight": 4.0,
          "breakdown": {
            "code": 100.0,
            "builder": 80.0,
            "demand": 100.0,
            "momentum": 71.6,
            "penalty": 0.0
          }
        }
      },
      "mission_queue": {
        "total": 0,
        "P0_force_deep_read": 0,
        "P0_idea_gap": 0,
        "P1_extension_branch": 0,
        "P1_seed_patrol": 0,
        "P2_hidden_gem": 0
      },
      "strict_validation": "passed",
      "warnings": 0,
      "public_export": {
        "projects": 17,
        "builders": 17,
        "trend_clusters": 11
      },
      "post_worker": {
        "orchestrator": "blocked_by_local_hook",
        "lifecycle_scan": "blocked_by_local_hook",
        "reason": "脚本包含永久删除 API，自动审批在执行前拦截。"
      }
    },
    {
      "run_id": "maintenance-006",
      "timestamp": "2026-11-28T13:01:46+08:00",
      "mode": "maintenance_and_gem_discovery",
      "summary": "完成巡检快照刷新、S/A 级大牛冷门仓发现与 weknora 真实评分校准。patrol 21/21 成功（首次 deer-flow 连接重置，重跑后 0 失败），codex/openclaw 误重读已自然清空；--discover-gems 扫描 17 位 S/A 人物，新增原创仓 0、共同 Star 仓 0；weknora 用 GitHub API 近 30 天真实活动重算为 71.4（code 100 / builder 80 / demand 89.5 / momentum 0 / penalty 0），状态 skipped→indexed；idea_radar 5 想法 × 17 仓，3 个想法覆盖率 100%，25 个缺口候选均属已收敛想法被自动过滤，派单队列归零；--validate --strict 通过（21 项目，warnings=0）；公开版已导出（17 项目 / 17 人物 / 11 趋势簇）。",
      "repos_checked": 21,
      "repos_deep_read": 1,
      "repos_skipped": 20,
      "patrol_status": "ok",
      "patrol_retry_note": "首次巡检 bytedance/deer-flow 出现 Errno 54 连接重置，第二次重跑 21/21 成功、0 失败。",
      "misreread_cleared": {
        "openai/codex": true,
        "openclaw/openclaw": true,
        "pending_tasks": 0
      },
      "gem_discovery": {
        "scanned_builders": 17,
        "new_repos_by_sa_builders": 0,
        "co_starred_by_multiple_builders": 0,
        "top5": [],
        "note": "本轮无新候选；扫描结果已写入 memory/discovered_candidates.json"
      },
      "weknora_calibration": {
        "before": {
          "repo_score": 0.0,
          "status": "skipped",
          "breakdown": {
            "code": 28.0,
            "builder": 80.0,
            "demand": 0.0,
            "momentum": 0.0,
            "penalty": 35.0
          },
          "flags": [
            "metrics_proxy_missing"
          ]
        },
        "after": {
          "repo_score": 71.4,
          "status": "indexed",
          "breakdown": {
            "code": 100.0,
            "builder": 80.0,
            "demand": 89.5,
            "momentum": 0.0,
            "penalty": 0.0
          },
          "flags": [
            "opendigger_missing"
          ]
        },
        "window": "2026-10-29 → 2026-11-28",
        "commits": 659,
        "unique_nonbot_authors": 125,
        "bot_commits": 1,
        "unlinked_commits": 1,
        "issues_prs_updated": 1474,
        "sample": {
          "fetched": 1000,
          "human_issues": 250,
          "human_prs": 750,
          "bots": 0
        },
        "formula": "code=min(100,125×12+0.7×40)=100; builder=max(4.0, tencent保底1.5)×20=80; demand=log2(1475)×8.5=89.5; momentum=0（无14天Star增量）; penalty=0（opendigger_missing 豁免）"
      },
      "idea_status": {
        "ideas": 5,
        "indexed_repos_scanned": 17,
        "coverage_100": [
          "gateway-contracts",
          "remote-task-receipts",
          "budget-routing"
        ],
        "partial": [
          "content-inbox 62.5%",
          "skill-regression 75.0%"
        ],
        "uncovered_must_modules": 3
      },
      "mission_queue": {
        "total": 0,
        "P0_force_deep_read": 0,
        "P0_idea_gap": 0,
        "P1_extension_branch": 0,
        "P1_seed_patrol": 0,
        "P2_hidden_gem": 0,
        "gap_candidates_carried": 25,
        "filtered_reason": "全部候选属于已收敛想法（coverage≥85% 且 top_matches≥2 且无未覆盖模块），被 lifecycle v2.0 冗余过滤"
      },
      "new_trend_clusters": [
        {
          "tag": "agent-skills",
          "weight_sum": 33.3
        },
        {
          "tag": "agent-sandbox",
          "weight_sum": 27.1
        },
        {
          "tag": "mcp-server",
          "weight_sum": 20.3
        },
        {
          "tag": "tool-calling",
          "weight_sum": 19.6
        },
        {
          "tag": "coding-agent",
          "weight_sum": 16.2
        },
        {
          "tag": "cli-workflow",
          "weight_sum": 16.2
        },
        {
          "tag": "agent-harness",
          "weight_sum": 8.7
        },
        {
          "tag": "document-parsing",
          "weight_sum": 8.0
        },
        {
          "tag": "personal-agent",
          "weight_sum": 7.6
        },
        {
          "tag": "local-inference",
          "weight_sum": 6.9
        },
        {
          "tag": "quantization",
          "weight_sum": 6.9
        }
      ],
      "strict_validation": "passed",
      "warnings": 0,
      "public_export": {
        "projects": 17,
        "builders": 17,
        "trend_clusters": 11,
        "files": [
          "llms.txt",
          "public_trends.json"
        ]
      },
      "next_action": "运行 python3 scripts/idea_radar.py --search-gaps --build-missions 为剩余 3 个 must 模块（content-inbox 2、skill-regression 1）补搜候选仓。"
    },
    {
      "run_id": "worker-005",
      "timestamp": "2026-11-28T12:50:43+08:00",
      "mode": "worker_mission_batch",
      "summary": "按 worker_01 消费 P0_idea_gap 前 5 仓：BerriAI/litellm、conductor-oss/conductor、dapr/dapr、Portkey-AI/gateway、dagucloud/dagu。逐仓独立采集 README/目录树/Top Issue/合并 PR/Release 并建卡入库；idea_radar 复算后 gateway-contracts 与 remote-task-receipts 两个 P0 想法覆盖率均达 100%，未覆盖 must 模块由 8 个降至 3 个；patrol --validate --strict 通过（21 个 indexed，0 warnings，无 FAIL）。",
      "repos_checked": 5,
      "repos_deep_read": 5,
      "repos_skipped": 0,
      "mission_batch": {
        "queue_before_refresh": 32,
        "queue_after_batch": 25,
        "consumed": [
          {
            "full_name": "BerriAI/litellm",
            "score": 61.2,
            "idea": "gateway-contracts",
            "module": "流式响应与工具调用的契约回放"
          },
          {
            "full_name": "conductor-oss/conductor",
            "score": 45.4,
            "idea": "remote-task-receipts",
            "module": "任务事件与交付回执关联"
          },
          {
            "full_name": "dapr/dapr",
            "score": 43.1,
            "idea": "remote-task-receipts",
            "module": "任务事件与交付回执关联"
          },
          {
            "full_name": "Portkey-AI/gateway",
            "score": 47.1,
            "idea": "gateway-contracts",
            "module": "流式响应与工具调用的契约回放"
          },
          {
            "full_name": "dagucloud/dagu",
            "score": 52.5,
            "idea": "remote-task-receipts",
            "module": "任务事件与交付回执关联"
          }
        ],
        "next_p0": [
          "openlit/openlit",
          "Ali-hey-0/ai-runtime-lab",
          "dali-benothmen/woml",
          "dbos-inc/dbos-transact-py",
          "seanbabalala/SiftGate"
        ]
      },
      "idea_coverage": [
        {
          "idea_id": "idea-20261128-gateway-contracts",
          "coverage_pct": 100.0,
          "top": [
            "BerriAI/litellm(83.6)",
            "Portkey-AI/gateway(81.5)"
          ]
        },
        {
          "idea_id": "idea-20261128-remote-task-receipts",
          "coverage_pct": 100.0,
          "top": [
            "dapr/dapr(92.7)",
            "conductor-oss/conductor(80.2)",
            "dagucloud/dagu(72.9)"
          ]
        }
      ],
      "uncovered_must_modules_remaining": 3,
      "new_trend_clusters": [
        {
          "tag": "agent-skills",
          "weight_sum": 33.3
        },
        {
          "tag": "agent-sandbox",
          "weight_sum": 23.1
        },
        {
          "tag": "mcp-server",
          "weight_sum": 20.3
        },
        {
          "tag": "tool-calling",
          "weight_sum": 19.6
        },
        {
          "tag": "local-inference",
          "weight_sum": 6.9
        }
      ],
      "patrol_status": "ok",
      "notes": "1) 按 SOP 先刷新队列，openlit 因新候选 prelim_score 更高而后移至第 18 位，故本轮按刷新后的前 5 个 P0 执行。2) 5 仓 RepoScore 均 <65（builder=0，未命中人物库且组织不在 org_tier_floors），按 P0_idea_gap 任务性质纳入 indexed 供 idea_radar 复算，已在各卡头部标注口径。3) 所有卡片 Issue/PR 编号均可在对应仓采集证据中回溯，跨卡零重复。4) 本轮新增证据：litellm 的 VCR/录制回放设施、conductor 的 idempotencyKey/correlationId/pause/resume、dapr 的 Workflow History/Pause/Resume/RaiseEvent、dagu 的 coordinator 持久化 worker 上报、portkey 的 SSE buffer/provider transformer。5) pending_tasks 已由后续巡检刷新为 0 待读、16 skipped，P1_seed_patrol 归零。",
      "hard_gate": "passed",
      "warnings": 0
    },
    {
      "run_id": "brain-intake-20261128-124447",
      "timestamp": "2026-11-28T12:44:47+08:00",
      "mode": "brain_intake_and_decompose",
      "summary": "完成私有需求导入、本地匹配、缺口扩搜和工作队列重建。巡检快照已刷新。",
      "ideas_count": 5,
      "module_count": 13,
      "repos_checked": 16,
      "repos_deep_read": 0,
      "repos_skipped": 16,
      "locally_matched_repo_pool": 11,
      "search_queries_run": 18,
      "search_status": "ok",
      "missions": {
        "P0_force_deep_read": 0,
        "P0_idea_gap": 30,
        "P1_seed_patrol": 0,
        "P2_hidden_gem": 0
      },
      "strict_validation": "passed",
      "new_trend_clusters": []
    },
    {
      "run_id": "batch2-004",
      "timestamp": "2026-11-28T12:40:16+08:00",
      "mode": "batch2_seed_indexing",
      "summary": "第二批：以仓找人新增 69 位非 Bot 核心贡献者（A 12 / B 57），16 仓巡检 0 失败；完成剩余 11 个种子仓建卡与入库（6 indexed / 4 skipped / 1 archived），硬门禁 --strict 通过（17 条 WARN 均来自 skipped/archived 仓人物信号按设计不同步），趋势簇出现 10 个标签权重和 ≥ 6.0。",
      "repos_checked": 16,
      "repos_deep_read": 11,
      "repos_skipped": 3,
      "repos_index_status": {
        "indexed": 6,
        "skipped": 4,
        "archived": 1
      },
      "new_builders": {
        "total": 69,
        "S": 0,
        "A": 12,
        "B": 57,
        "library_total": 74
      },
      "new_repo_scores": [
        {
          "full_name": "ggml-org/llama.cpp",
          "score": 88.7,
          "route": "daily_must_read"
        },
        {
          "full_name": "bytedance/deer-flow",
          "score": 85.0,
          "route": "daily_must_read"
        },
        {
          "full_name": "PrefectHQ/fastmcp",
          "score": 83.9,
          "route": "daily_must_read"
        },
        {
          "full_name": "google-gemini/gemini-cli",
          "score": 81.8,
          "route": "daily_must_read"
        },
        {
          "full_name": "modelcontextprotocol/servers",
          "score": 77.9,
          "route": "daily_must_read"
        },
        {
          "full_name": "browser-use/browser-use",
          "score": 75.8,
          "route": "daily_must_read"
        },
        {
          "full_name": "coze-dev/coze-loop",
          "score": 57.3,
          "route": "skipped"
        },
        {
          "full_name": "Tencent/SelfEvolvingAgent",
          "score": 36.5,
          "route": "skipped"
        },
        {
          "full_name": "deepseek-ai/dsh-superagent-prototype",
          "score": 29.9,
          "route": "skipped"
        },
        {
          "full_name": "tencent/weknora",
          "score": 0.0,
          "route": "skipped",
          "note": "OpenDigger 缺 2026-10 数据 + high_star_low_activity 惩罚，0 分为口径伪影"
        },
        {
          "full_name": "bytedance/ui-tars-desktop",
          "score": 0.0,
          "route": "archived",
          "note": "上游 2026-10-09 归档 + OpenDigger 缺数据"
        }
      ],
      "new_trend_clusters": [
        {
          "tag": "agent-skills",
          "weight_sum": 33.3
        },
        {
          "tag": "agent-sandbox",
          "weight_sum": 23.1
        },
        {
          "tag": "mcp-server",
          "weight_sum": 20.3
        },
        {
          "tag": "tool-calling",
          "weight_sum": 19.6
        },
        {
          "tag": "coding-agent",
          "weight_sum": 16.2
        },
        {
          "tag": "cli-workflow",
          "weight_sum": 16.2
        },
        {
          "tag": "agent-harness",
          "weight_sum": 8.7
        },
        {
          "tag": "personal-agent",
          "weight_sum": 7.6
        },
        {
          "tag": "local-inference",
          "weight_sum": 6.9
        },
        {
          "tag": "quantization",
          "weight_sum": 6.9
        }
      ],
      "patrol_status": "ok",
      "seed_repos_in_scope": 16,
      "notes": "1) 11 仓逐个独立采集 README/目录树/Top Issue/合并 PR/Release，所有卡片 Issue/PR 编号均可在对应仓采集数据中回溯，跨卡零重复。2) ui-tars-desktop 上游 archived=true，状态记 archived；weknora 与 ui-tars 因 OpenDigger 404 触发 0 分与 -35 惩罚，已在卡片数据口径中显式标注，待规划层复核。3) 规划层于 12:34 更新 patrol_gatekeeper.py（--sync-signals 改为双向回填），旧 5 仓 associated_builders 已回填但 repo_score 未重算，属已知口径差异，本轮未改动。4) pending_tasks.json 保留第二步巡检快照：11 项 initial_read 已全部落地；codex/openclaw 两项 reread 的触发原因（新增 S/A 人物）已被回填消除，下轮巡检自然清空。5) 趋势簇基于 bots 过滤后的关联人物权重和（30 天窗口）计算。",
      "warnings": 17,
      "hard_gate": "passed"
    },
    {
      "run_id": "arch-004",
      "timestamp": "2026-11-28T12:35:20+08:00",
      "mode": "brain_worker_framework",
      "summary": "搭建三层协同框架（Codex 高阶大脑 ↔ 确定性脚本引擎 ↔ Flash 便宜执行层）：新增 docs/brain_worker_architecture.md、skills/01(升级)+05、db/ideas/_schema.json、prompts/brain_01+brain_02+worker_01、scripts/idea_radar.py（校验/0-Token匹配/缺口搜索/统一派单/全景状态）；修复 patrol_gatekeeper.py 的 OpenDigger 缺失误扣 35 分问题并实现人物信号双向回填（点亮 6 个新兴趋势簇）；升级 dashboard/index.html 增加想法锚点与派单调度台并实现 data.js 与 private_data.js 公私文件级隔离；首次导出 llms.txt 与 public_trends.json。",
      "repos_checked": 5,
      "repos_deep_read": 0,
      "repos_skipped": 0,
      "new_trend_clusters": [
        "agent-sandbox",
        "agent-skills",
        "coding-agent",
        "cli-workflow",
        "tool-calling",
        "personal-agent"
      ]
    },
    {
      "run_id": "auth-003",
      "timestamp": "2026-11-28T12:20:19+08:00",
      "mode": "patrol",
      "summary": "修复精简 PATH 下的 GitHub CLI 登录复用。使用 macOS 钥匙串的 GitHub 登录完成 16 个种子仓巡检，0 失败、0 限流，生成 11 项深读任务。",
      "repos_checked": 16,
      "repos_deep_read": 0,
      "repos_skipped": 5,
      "new_trend_clusters": [],
      "patrol_status": "ok",
      "seed_repos_in_scope": 16,
      "notes": "验证了认证 ETag 304、真实贡献者和公开动态请求、模拟 401/403/429 中止以及短暂 TLS 断连后的有限重试。"
    },
    {
      "run_id": "audit-002",
      "timestamp": "2026-11-28T12:08:30+08:00",
      "mode": "brain_audit_and_hardening",
      "summary": "规划层审校首轮 5 仓产出并落地 v1.1.0 校准与硬门禁：升级 scoring_model.json（新增 repo_type / org_tier_floors / issues_disabled 代理计分 / momentum 6.5 平滑）；修复 patrol_gatekeeper.py 重读闸门（真实 tree SHA / compare 非文档提交 / CalVer 与 prerelease 兼容 / .env+gh 鉴权 / --sync-signals / --validate --strict 硬门禁含跨仓 Issue 串扰检测）；补全 harvest_builders.py 精准 Bot 过滤（含 actions-user 等）；修正 openai__codex.md 串扰的 #13568 与 openclaw__openclaw.md 无证据标签 voice-agent；新增 prompts/03_batch2_harvest_and_remaining_seeds.md。",
      "repos_checked": 5,
      "repos_deep_read": 0,
      "repos_skipped": 0,
      "new_trend_clusters": []
    },
    {
      "run_id": "init-001",
      "timestamp": "2026-11-28T11:55:49+08:00",
      "mode": "initial_deep_read",
      "summary": "首轮初始化：按兜底策略深读 5 个 S 级种子仓并建卡（skills / claude-code / codex / deepseek-harness / openclaw）。GitHub 未认证核心额度被出口 IP 占满（403），改用 search API + raw README + Releases/Issues HTML + OpenDigger 月度指标完成采集；未命中 db/ideas 锚点；无趋势簇达到权重和 6.0（最高为 steipete→openclaw = 3.0）。",
      "repos_checked": 5,
      "repos_deep_read": 5,
      "repos_skipped": 0,
      "new_trend_clusters": [],
      "patrol_status": "degraded_rate_limited",
      "seed_repos_in_scope": 16,
      "notes": "patrol_gatekeeper.py --patrol 两次均因未认证 60/hr 额度被占满而失败（403 + 连接重置），pending_tasks.json 维持 0 任务；本轮按提示词兜底处理 seeds 前 5 个 S 级仓。评分指标口径：OpenDigger 2026-10 月度 stars/issues/technical_fork 作代理；活跃贡献者取近 30 天 100 条 commit 样本；代码占比取 git tree 快照；builder 分按 builders_index 权重归一化（weight/100×multiplier）。已知偏差：官方仓 builder 分为 0；deepseek-harness 关闭 Issue Tracker 导致 demand 分仅 5.5；star momentum 全部饱和到 100。"
    },
    {
      "run_id": "init-000",
      "timestamp": "2026-11-27T19:35:00-08:00",
      "mode": "scaffold_init",
      "summary": "Initialized github-trend-radar workspace, scoring_model.json, 16 seed repos, 5 S-tier seed builders, and 4 core skills.",
      "repos_checked": 0,
      "repos_deep_read": 0,
      "repos_skipped": 0,
      "new_trend_clusters": []
    }
  ],
  "insights": {
    "patterns": [
      {
        "id": "PAT-001",
        "title": "同事务登记投递意图与发件回执",
        "tags": [
          "long-horizon-agent",
          "observability"
        ],
        "dates": "2026-11-30 / 2026-11-30",
        "sources": "`deepseek-ai/dsh-superagent-prototype` 的 `Engine` 单写者和 `Outbox.send` / `deliver`。[Engine 源码](https://github.com/deepseek-ai/dsh-superagent-prototype/blob/8c32a9dc5d72/src/core/engine.ts) · [Outbox 源码](https://github.com/deepseek-ai/dsh-superagent-prototype/blob/8c32a9dc5d72/src/app/outbox.ts#L22-L56)",
        "summary": "为每次业务交付分配稳定消息 ID，把 `pending` 发件回执和异步投递任务写入同一事务。提交后由独立执行器取件发送。原型按消息 ID 去重，对同一工作项和会话控制投递顺序，并区分已发、目标消失与暂时不可投递。",
        "body_markdown": "- **标签**：`long-horizon-agent` · `observability`\n- **首次提炼 / 最近验证**：2026-11-30 / 2026-11-30\n- **证据来源**：`deepseek-ai/dsh-superagent-prototype` 的 `Engine` 单写者和 `Outbox.send` / `deliver`。[Engine 源码](https://github.com/deepseek-ai/dsh-superagent-prototype/blob/8c32a9dc5d72/src/core/engine.ts) · [Outbox 源码](https://github.com/deepseek-ai/dsh-superagent-prototype/blob/8c32a9dc5d72/src/app/outbox.ts#L22-L56)\n- **核心机制**：为每次业务交付分配稳定消息 ID，把 `pending` 发件回执和异步投递任务写入同一事务。提交后由独立执行器取件发送。原型按消息 ID 去重，对同一工作项和会话控制投递顺序，并区分已发、目标消失与暂时不可投递。\n- **适用场景**：工作流经聊天、Webhook 或其他跨进程通道回传产物，且需要在进程中断后续投。\n- **工程代价与边界**：外部发送成功到本地标记 `sent` 之间仍有中断窗口。通道支持幂等时沿用同一 key，否则将未知结果保留为待核对。收件端签收单独建模，且需要为待重试记录设置保留期。",
        "file": "db/insights/patterns.md",
        "anchor": "db/insights/patterns.md#PAT-001"
      },
      {
        "id": "PAT-002",
        "title": "本地 Agent HTTP 服务分层约束访问",
        "tags": [
          "computer-use",
          "security-guardrails"
        ],
        "dates": "2026-11-30 / 2026-11-30",
        "sources": "`bytedance/UI-TARS-desktop` 的 Agent Server 硬化。[绑定地址与令牌 #2026](https://github.com/bytedance/UI-TARS-desktop/pull/2026) · [Host 校验 #1975](https://github.com/bytedance/UI-TARS-desktop/pull/1975) · [Origin 拒绝语义 #2044](https://github.com/bytedance/UI-TARS-desktop/pull/2044)",
        "summary": "默认绑定 loopback。允许非 loopback 绑定前要求配置访问令牌。服务端分别校验允许的 `Host` 和浏览器 `Origin`，并对不允许的来源返回稳定的 403。限制条件应在有副作用的路由执行前生效。",
        "body_markdown": "- **标签**：`computer-use` · `security-guardrails`\n- **首次提炼 / 最近验证**：2026-11-30 / 2026-11-30\n- **证据来源**：`bytedance/UI-TARS-desktop` 的 Agent Server 硬化。[绑定地址与令牌 #2026](https://github.com/bytedance/UI-TARS-desktop/pull/2026) · [Host 校验 #1975](https://github.com/bytedance/UI-TARS-desktop/pull/1975) · [Origin 拒绝语义 #2044](https://github.com/bytedance/UI-TARS-desktop/pull/2044)\n- **核心机制**：默认绑定 loopback。允许非 loopback 绑定前要求配置访问令牌。服务端分别校验允许的 `Host` 和浏览器 `Origin`，并对不允许的来源返回稳定的 403。限制条件应在有副作用的路由执行前生效。\n- **适用场景**：CLI 或桌面 Agent 暴露本机 HTTP 控制面，并允许在显式配置后交给可信设备访问。\n- **工程代价与边界**：反向代理需要显式配置可信转发头和外部域名。令牌、主机名校验和来源校验各自承担一层保护。按设备和操作缩小访问权限仍由应用负责。",
        "file": "db/insights/patterns.md",
        "anchor": "db/insights/patterns.md#PAT-002"
      },
      {
        "id": "PAT-003",
        "title": "用合成上游流回放各客户端协议契约",
        "tags": [
          "tool-calling",
          "agent-eval",
          "observability"
        ],
        "dates": "2026-11-30 / 2026-11-30",
        "sources": "`BerriAI/litellm` 的 provider 测试回放和断流后的用量处理，`Portkey-AI/gateway` 的流分块解析。[VCR 说明](https://github.com/BerriAI/litellm/blob/8e695e5/tests/VCR_TESTING.md) · [客户端离开后的上游 drain #54612](https://github.com/BerriAI/litellm/pull/54612) · [Portkey 的流处理](https://github.com/Portkey-AI/gateway/blob/669825c/src/handlers/streamHandler.ts)",
        "summary": "固定合成上游应答、网络分块和终止位置。在每个客户端协议上分别断言文本、按工具调用索引拼装的参数、终止类型和错误分类。将下游断开、上游截断、上游正常结束建成独立样例，按请求关联原始事件与归一化结果。",
        "body_markdown": "- **标签**：`tool-calling` · `agent-eval` · `observability`\n- **首次提炼 / 最近验证**：2026-11-30 / 2026-11-30\n- **证据来源**：`BerriAI/litellm` 的 provider 测试回放和断流后的用量处理，`Portkey-AI/gateway` 的流分块解析。[VCR 说明](https://github.com/BerriAI/litellm/blob/8e695e5/tests/VCR_TESTING.md) · [客户端离开后的上游 drain #54612](https://github.com/BerriAI/litellm/pull/54612) · [Portkey 的流处理](https://github.com/Portkey-AI/gateway/blob/669825c/src/handlers/streamHandler.ts)\n- **核心机制**：固定合成上游应答、网络分块和终止位置。在每个客户端协议上分别断言文本、按工具调用索引拼装的参数、终止类型和错误分类。将下游断开、上游截断、上游正常结束建成独立样例，按请求关联原始事件与归一化结果。\n- **适用场景**：同一网关服务多个协议或 SDK，且升级需要比对流生命周期。\n- **工程代价与边界**：默认录制可随 TTL 刷新。发布门禁用版本化合成样例和隔离的 mock 上游，真实录制需脱敏，且单独核对上游取消和计量语义。",
        "file": "db/insights/patterns.md",
        "anchor": "db/insights/patterns.md#PAT-003"
      },
      {
        "id": "PAT-004",
        "title": "分开记录原始快照、产物与步骤尝试",
        "tags": [
          "document-parsing",
          "local-memory",
          "observability"
        ],
        "dates": "2026-11-30 / 2026-11-30",
        "sources": "ArchiveBox 按插件重跑，Linkwarden 保留成功格式并重置失败格式。 [插件重跑](https://github.com/ArchiveBox/ArchiveBox/blob/3396d164ca5013547d5470b81eee72f76d05128b/archivebox/core/models.py#L4409-L4421)、[格式修复](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/web/pages/api/v1/worker/preservation.tsx#L128-L159)",
        "summary": "为原始输入保存来源、访问域与字节摘要，为产物保存版本、生成器和输出摘要，为每个处理步骤追加尝试记录。收件事件去重和内容合并分别做，同一份归档可保留多个来源。只重跑失败步骤，成功产物由同一归档 ID 和摘要引用。",
        "body_markdown": "- **标签**：`document-parsing` · `local-memory` · `observability`\n- **首次提炼 / 最近验证**：2026-11-30 / 2026-11-30\n- **证据来源**：ArchiveBox 按插件重跑，Linkwarden 保留成功格式并重置失败格式。 [插件重跑](https://github.com/ArchiveBox/ArchiveBox/blob/3396d164ca5013547d5470b81eee72f76d05128b/archivebox/core/models.py#L4409-L4421)、[格式修复](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/web/pages/api/v1/worker/preservation.tsx#L128-L159)\n- **核心机制**：为原始输入保存来源、访问域与字节摘要，为产物保存版本、生成器和输出摘要，为每个处理步骤追加尝试记录。收件事件去重和内容合并分别做，同一份归档可保留多个来源。只重跑失败步骤，成功产物由同一归档 ID 和摘要引用。\n- **适用场景**：正文和附件分开生成，同一原始输入会多次派生或从不同入口重投。\n- **工程代价与边界**：解析和同步需要有各自的幂等键。请求地址、实际响应地址与页面 canonical 声明分别记录。允许从已有快照换提取器回放，解析器版本和跨任务去重缓存都要纳入可复现性检查。 [Readability 输出](https://github.com/mozilla/readability/blob/ab4027a8b37669745016869a37a504727992b2ba/Readability.js#L2747-L2804)、[Trafilatura 元数据](https://github.com/adbar/trafilatura/blob/f2345ea79039820140c667c5e842856544f9b011/trafilatura/metadata.py#L463-L490)",
        "file": "db/insights/patterns.md",
        "anchor": "db/insights/patterns.md#PAT-004"
      },
      {
        "id": "PAT-005",
        "title": "在每次实际准出前授权并预留",
        "tags": [
          "security-guardrails",
          "observability"
        ],
        "dates": "2026-11-30 / 2026-11-30",
        "sources": "Bifrost 按回退和重试序号归集用量，Helicone 表达授权方式并提供事务预留。 [Bifrost 尝试记账](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/plugins/governance/main.go#L1237-L1261)、[Helicone 候选对象](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/ai-gateway/types.ts)、[钱包预留](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/durable-objects/Wallet.ts#L455-L532)",
        "summary": "在物理发送点绑定逻辑请求 ID、尝试 ID、授权域、额度池、凭据 ID、路由和价格版本。每次重试和回退重新检查实际候选。付费路径须有单独授权和原子预留回执，收到使用量后按尝试键幂等结算。",
        "body_markdown": "- **标签**：`security-guardrails` · `observability`\n- **首次提炼 / 最近验证**：2026-11-30 / 2026-11-30\n- **证据来源**：Bifrost 按回退和重试序号归集用量，Helicone 表达授权方式并提供事务预留。 [Bifrost 尝试记账](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/plugins/governance/main.go#L1237-L1261)、[Helicone 候选对象](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/ai-gateway/types.ts)、[钱包预留](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/durable-objects/Wallet.ts#L455-L532)\n- **核心机制**：在物理发送点绑定逻辑请求 ID、尝试 ID、授权域、额度池、凭据 ID、路由和价格版本。每次重试和回退重新检查实际候选。付费路径须有单独授权和原子预留回执，收到使用量后按尝试键幂等结算。\n- **适用场景**：同一个模型别名可指向多个计费域，且请求链可以更换凭据或上游。\n- **工程代价与边界**：冻结金额使用明确单位和上限。已知可撤销才释放预留，断流、超时或用量未知时保留待核状态。合成测试测量实际发送次数，用显式付费样例校验计数器。",
        "file": "db/insights/patterns.md",
        "anchor": "db/insights/patterns.md#PAT-005"
      },
      {
        "id": "PAT-006",
        "title": "固定样例并独立采集触发与产物证据",
        "tags": [
          "agent-skills",
          "agent-eval",
          "agent-sandbox"
        ],
        "dates": "2026-11-30 / 2026-11-30",
        "sources": "SkillsBench 分开版本化任务和执行器，并用宿主专属轨迹解释触发。 [版本合约](https://github.com/benchflow-ai/skillsbench/blob/2adce5ab404c0820cb791486f27c44f09df4cfde/docs/dataset-versioning.md#L9-L62)、[宿主证据](https://github.com/benchflow-ai/skillsbench/blob/2adce5ab404c0820cb791486f27c44f09df4cfde/docs/harnesses/skill-invocation-surfaces.md#L71-L131)",
        "summary": "固定输入、技能内容摘要、宿主和运行配置。用已知正确解先检查容器和 verifier，再用独立适配器记录每个宿主的触发证据，使用同一组断言检查产物。有 Skill 与无 Skill 分别统计。",
        "body_markdown": "- **标签**：`agent-skills` · `agent-eval` · `agent-sandbox`\n- **首次提炼 / 最近验证**：2026-11-30 / 2026-11-30\n- **证据来源**：SkillsBench 分开版本化任务和执行器，并用宿主专属轨迹解释触发。 [版本合约](https://github.com/benchflow-ai/skillsbench/blob/2adce5ab404c0820cb791486f27c44f09df4cfde/docs/dataset-versioning.md#L9-L62)、[宿主证据](https://github.com/benchflow-ai/skillsbench/blob/2adce5ab404c0820cb791486f27c44f09df4cfde/docs/harnesses/skill-invocation-surfaces.md#L71-L131)\n- **核心机制**：固定输入、技能内容摘要、宿主和运行配置。用已知正确解先检查容器和 verifier，再用独立适配器记录每个宿主的触发证据，使用同一组断言检查产物。有 Skill 与无 Skill 分别统计。\n- **适用场景**：同一技能在多个宿主复用，且需要识别安装、触发、执行与产物差异。\n- **工程代价与边界**：验收基准需与被测端输出分隔。较弱的轨迹信号记录为推断或未知，对真实触发的结论绑定受测版本。",
        "file": "db/insights/patterns.md",
        "anchor": "db/insights/patterns.md#PAT-006"
      }
    ],
    "anti_patterns": [
      {
        "id": "ANTI-001",
        "title": "将实验代码的模型适配视为稳定接口",
        "tags": [
          "multimodal-agent",
          "agent-eval"
        ],
        "dates": "2026-11-30 / 2026-11-30",
        "sources": "`Tencent/SelfEvolvingAgent` 的 VScan 复现报告。[生成方法缺失 #1](https://github.com/Tencent/SelfEvolvingAgent/issues/1) · [模型类与检查点不匹配 #12](https://github.com/Tencent/SelfEvolvingAgent/issues/12) · [剪枝路径参数丢失 #15](https://github.com/Tencent/SelfEvolvingAgent/issues/15) · [张量分支跳过剪枝 #18](https://github.com/Tencent/SelfEvolvingAgent/issues/18)",
        "summary": "报告包含 `generate` 方法缺失、`inputs_embeds` 到达前向函数时为空，以及输入形状触发另一分支、剪枝被跳过却仍返回有效输出。",
        "body_markdown": "- **标签**：`multimodal-agent` · `agent-eval`\n- **首次记录 / 最近验证**：2026-11-30 / 2026-11-30\n- **证据来源**：`Tencent/SelfEvolvingAgent` 的 VScan 复现报告。[生成方法缺失 #1](https://github.com/Tencent/SelfEvolvingAgent/issues/1) · [模型类与检查点不匹配 #12](https://github.com/Tencent/SelfEvolvingAgent/issues/12) · [剪枝路径参数丢失 #15](https://github.com/Tencent/SelfEvolvingAgent/issues/15) · [张量分支跳过剪枝 #18](https://github.com/Tencent/SelfEvolvingAgent/issues/18)\n- **常见错误假设**：默认示例跑通后，替换为相邻模型家族、检查点或张量形状也会走同一生成和剪枝路径。\n- **真实失效表现**：报告包含 `generate` 方法缺失、`inputs_embeds` 到达前向函数时为空，以及输入形状触发另一分支、剪枝被跳过却仍返回有效输出。\n- **正确规避做法**：锁定代码、依赖和模型检查点，发布精简的组合清单。以固定输入分别跑默认和开启剪枝两条路径，并断言输出、剪枝前后 token 数和未支持组合的失败原因。接口与依赖持续维护时再考虑运行时接入。",
        "file": "db/insights/anti_patterns.md",
        "anchor": "db/insights/anti_patterns.md#ANTI-001"
      },
      {
        "id": "ANTI-002",
        "title": "把队列租约和实例去重当作业务副作用去重",
        "tags": [
          "long-horizon-agent",
          "observability"
        ],
        "dates": "2026-11-30 / 2026-11-30",
        "sources": "`conductor-oss/conductor` 修正过早重投和 SQL 队列超时语义，`dapr/dapr` 文档说明 Activity 的投递保证。[领取时起算租约 #1772](https://github.com/conductor-oss/conductor/pull/1772) · [SQL 队列超时 #1884](https://github.com/conductor-oss/conductor/pull/1884) · [Dapr Activity 文档](https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-features-concepts/#workflow-activities)",
        "summary": "旧的 Conductor 队列可在第一执行端确认前过早投给第二端。Dapr Activity 明确采用至少一次，并可在重启或重试后再次调用工作方法。",
        "body_markdown": "- **标签**：`long-horizon-agent` · `observability`\n- **首次记录 / 最近验证**：2026-11-30 / 2026-11-30\n- **证据来源**：`conductor-oss/conductor` 修正过早重投和 SQL 队列超时语义，`dapr/dapr` 文档说明 Activity 的投递保证。[领取时起算租约 #1772](https://github.com/conductor-oss/conductor/pull/1772) · [SQL 队列超时 #1884](https://github.com/conductor-oss/conductor/pull/1884) · [Dapr Activity 文档](https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-features-concepts/#workflow-activities)\n- **常见错误假设**：启动命令带幂等键、引擎有租约，外部写入就只有一次。\n- **真实失效表现**：旧的 Conductor 队列可在第一执行端确认前过早投给第二端。Dapr Activity 明确采用至少一次，并可在重启或重试后再次调用工作方法。\n- **正确规避做法**：把稳定的业务幂等键带到副作用提交端，重复尝试返回原结果，并记录尝试 ID。回归同时覆盖外部写入后、本地提交前的断线，以及暂停时仍在途的领取。",
        "file": "db/insights/anti_patterns.md",
        "anchor": "db/insights/anti_patterns.md#ANTI-002"
      },
      {
        "id": "ANTI-003",
        "title": "用归档时间戳判断每个产物可用",
        "tags": [
          "local-memory",
          "observability"
        ],
        "dates": "2026-11-30 / 2026-11-30",
        "sources": "ArchiveBox 曾有迁移后封存条目缺产物的报告，Linkwarden 的 worker 会在异常后的收尾更新留存时间。 [迁移 Issue 1935](https://github.com/ArchiveBox/ArchiveBox/issues/1935)、[处理收尾](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/worker/lib/archiveHandler.ts#L202-L227)",
        "summary": "条目可打开但指定产物缺失，后续调度跳过了还需要补跑的步骤。",
        "body_markdown": "- **标签**：`local-memory` · `observability`\n- **首次记录 / 最近验证**：2026-11-30 / 2026-11-30\n- **证据来源**：ArchiveBox 曾有迁移后封存条目缺产物的报告，Linkwarden 的 worker 会在异常后的收尾更新留存时间。 [迁移 Issue 1935](https://github.com/ArchiveBox/ArchiveBox/issues/1935)、[处理收尾](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/worker/lib/archiveHandler.ts#L202-L227)\n- **常见错误假设**：作业有完成时间，即可认为正文和附件都能回读。\n- **真实失效表现**：条目可打开但指定产物缺失，后续调度跳过了还需要补跑的步骤。\n- **正确规避做法**：以产物清单核对成功状态、文件可读性和摘要。补跑时只选择失败步骤，重试和迁移都要抽验产物。对队列租约和副作用幂等分别应用 ANTI-002。",
        "file": "db/insights/anti_patterns.md",
        "anchor": "db/insights/anti_patterns.md#ANTI-003"
      },
      {
        "id": "ANTI-004",
        "title": "把候选优先级或历史余额当作准出授权",
        "tags": [
          "security-guardrails",
          "observability"
        ],
        "dates": "2026-11-30 / 2026-11-30",
        "sources": "Bifrost 将拒绝是否继续回退作为独立条件，Helicone 区分 BYOK/PTB 并支持乐观余额检查。 [回退条件](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/core/bifrost.go#L5871-L5903)、[尝试执行器](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/ai-gateway/AttemptExecutor.ts)",
        "summary": "可用性策略可在更换提供方或同提供方换凭据时进入新的计费域。仅凭最后一次响应和异步账本难以确认前面的准出。",
        "body_markdown": "- **标签**：`security-guardrails` · `observability`\n- **首次记录 / 最近验证**：2026-11-30 / 2026-11-30\n- **证据来源**：Bifrost 将拒绝是否继续回退作为独立条件，Helicone 区分 BYOK/PTB 并支持乐观余额检查。 [回退条件](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/core/bifrost.go#L5871-L5903)、[尝试执行器](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/ai-gateway/AttemptExecutor.ts)\n- **常见错误假设**：把免费候选排在首位，就不会在故障后使用收费凭据。\n- **真实失效表现**：可用性策略可在更换提供方或同提供方换凭据时进入新的计费域。仅凭最后一次响应和异步账本难以确认前面的准出。\n- **正确规避做法**：每次发送前核对目标计费域，未知状态封闭失败。付费必须拿到明确许可和预留结果，验收要求拒绝时付费发送桩的调用数为零。",
        "file": "db/insights/anti_patterns.md",
        "anchor": "db/insights/anti_patterns.md#ANTI-004"
      }
    ],
    "trend_shifts": [
      {
        "id": "SHIFT-001",
        "title": "工作流运行历史补齐关联标签与重试事件（2026-11）",
        "tags": [
          "long-horizon-agent",
          "observability"
        ],
        "dates": "2026-11",
        "sources": "`dapr/dapr` 与 `dagucloud/dagu`。[Dapr #11261](https://github.com/dapr/dapr/pull/11261) · [Dagu #4308](https://github.com/dagucloud/dagu/pull/4308)",
        "summary": "两个独立引擎在同一周增强运行期证据。Dapr 在保存后把启动事件标签交给 event sink，使索引运行实例时可以直接使用这些标签。Dagu 在每次内联重试开始前持久化计数和 `retriedAt`，把原先要等终态才出现的信息提前给到运行界面。",
        "body_markdown": "- **涉及标签**：`long-horizon-agent` · `observability`\n- **印证项目 / 人物**：`dapr/dapr` 与 `dagucloud/dagu`。[Dapr #11261](https://github.com/dapr/dapr/pull/11261) · [Dagu #4308](https://github.com/dagucloud/dagu/pull/4308)\n- **拐点观察**：两个独立引擎在同一周增强运行期证据。Dapr 在保存后把启动事件标签交给 event sink，使索引运行实例时可以直接使用这些标签。Dagu 在每次内联重试开始前持久化计数和 `retriedAt`，把原先要等终态才出现的信息提前给到运行界面。\n- **FDE 行动含义**：选型时核对事件级关联标识、时间戳和落盘时机，再决定能否支撑尝试级对账。模型业务结果与独立收件端签收依旧需要应用定义契约。\n- **证据边界**：两条主线合入记录支持上述工程方向，采用前仍要检查目标 release 和 SDK 是否包含对应实现。",
        "file": "db/insights/trend_shifts.md",
        "anchor": "db/insights/trend_shifts.md#SHIFT-001"
      },
      {
        "id": "SHIFT-002",
        "title": "网页留存增加按产物去重与局部补跑（2026-11）",
        "tags": [
          "local-memory",
          "document-parsing",
          "observability"
        ],
        "dates": "2026-11",
        "sources": "ArchiveBox 主线合入限定范围的封存产物去重。Linkwarden 稳定版本有按失败格式重置并继续保留成功格式的处理。 [ArchiveBox PR 1996](https://github.com/ArchiveBox/ArchiveBox/pull/1996)、[Linkwarden 格式重置](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/web/pages/api/v1/worker/preservation.tsx#L128-L159)",
        "summary": "网页条目有多个独立生命周期的文件和正文派生物。归档记录的更新开始围绕产物和阶段展开，可单独评估复用与补跑。",
        "body_markdown": "- **涉及标签**：`local-memory` · `document-parsing` · `observability`\n- **印证项目 / 人物**：ArchiveBox 主线合入限定范围的封存产物去重。Linkwarden 稳定版本有按失败格式重置并继续保留成功格式的处理。 [ArchiveBox PR 1996](https://github.com/ArchiveBox/ArchiveBox/pull/1996)、[Linkwarden 格式重置](https://github.com/linkwarden/linkwarden/blob/24adcc146ba356632859a1e8adb4bffae2874d11/apps/web/pages/api/v1/worker/preservation.tsx#L128-L159)\n- **拐点观察**：网页条目有多个独立生命周期的文件和正文派生物。归档记录的更新开始围绕产物和阶段展开，可单独评估复用与补跑。\n- **FDE 行动含义**：把查看和收集界面与产物履历分开验收。需要依赖代码新功能时固定到目标版本，先测局部失败、重复收件和迁移回读。\n- **证据边界**：封存文件去重、格式重置和业务级幂等分别成立，部署前需要以同一输入和接受端回执串联验证。",
        "file": "db/insights/trend_shifts.md",
        "anchor": "db/insights/trend_shifts.md#SHIFT-002"
      },
      {
        "id": "SHIFT-003",
        "title": "网关开始按上游尝试归属授权与成本（2026-11）",
        "tags": [
          "security-guardrails",
          "observability"
        ],
        "dates": "2026-11",
        "sources": "Bifrost 的主线用回退和重试序号分隔记账。Helicone 的开源网关以授权方式描述候选，再接入预留和转发。 [Bifrost 归属](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/plugins/governance/main.go#L1237-L1261)、[Helicone 架构](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/ai-gateway/ARCHITECTURE.md)",
        "summary": "两个代码样本都把一次逻辑调用拆成可观察的上游尝试。提供方健康、凭据访问能力和支出许可各自影响同一尝试。",
        "body_markdown": "- **涉及标签**：`security-guardrails` · `observability`\n- **印证项目 / 人物**：Bifrost 的主线用回退和重试序号分隔记账。Helicone 的开源网关以授权方式描述候选，再接入预留和转发。 [Bifrost 归属](https://github.com/maximhq/bifrost/blob/38e217088aad3e87e8fee6b2f8ea2c666f0d037f/plugins/governance/main.go#L1237-L1261)、[Helicone 架构](https://github.com/Helicone/helicone/blob/9254d10e5f11af76912f050e6198f274abc2f005/worker/src/lib/ai-gateway/ARCHITECTURE.md)\n- **拐点观察**：两个代码样本都把一次逻辑调用拆成可观察的上游尝试。提供方健康、凭据访问能力和支出许可各自影响同一尝试。\n- **FDE 行动含义**：选型时分别查看路由、实际发送、预留和结算。以多凭据和流式中断的固定用例验证策略，现成遥测用于解释实际发生的调用。\n- **证据边界**：这两个实现提供尝试级部件。拒绝后的实际调用数、同步预留和目标版本必须按本地策略验收。",
        "file": "db/insights/trend_shifts.md",
        "anchor": "db/insights/trend_shifts.md#SHIFT-003"
      }
    ]
  },
  "tombstones": {
    "_schema": {
      "version": "1.0.0",
      "description": "永久防复读墓碑账本（Public-safe）：记录已物理删除/淘汰的 GitHub 仓库原因、提纯去向与复活条件，所有巡检/扩搜/发现脚本源头 0-Token 拦截冷却期内条目。",
      "item_fields": {
        "full_name": "owner/repo",
        "purged_at": "YYYY-MM-DD",
        "reason": "upstream_archived | low_score_skipped | brain_kill_list | superseded | stale_evicted | capacity_evicted | research_only_demo",
        "superseded_by": "可选：更优上位替代仓库 owner/repo",
        "distilled_to": [
          "提纯去向锚点，如 db/insights/patterns.md#PAT-001（本机私有决策账本锚点仅存于本地，不随公开导出）"
        ],
        "no_distillable_value": "boolean；若确认无任何可迁移知识可提纯，必须由 Brain 显式签字为 true",
        "summary_one_line": "一句话记住为什么淘汰（不含私人敏感细节）",
        "reopen_if": [
          "翻盘复活条件，如 unarchived / major_v2_rewrite / active_contributors_30d_gt_10"
        ],
        "cooldown_until": "YYYY-MM-DD（常规淘汰默认 180 天，上游归档默认 2099-12-31）"
      }
    },
    "updated_at": "2026-11-30",
    "items": {
      "deepseek-ai/dsh-superagent-prototype": {
        "full_name": "deepseek-ai/dsh-superagent-prototype",
        "purged_at": "2026-11-30",
        "reason": "low_score_skipped",
        "summary_one_line": "单次导入的 Harness 研究原型，缺少独立发布与持续反馈渠道，保留可迁移的事务出站设计。",
        "distilled_to": [
          "db/insights/patterns.md#PAT-001"
        ],
        "reopen_if": [
          "stable_installable_release",
          "documented_upgrade_path_and_delivery_regression_tests"
        ],
        "cooldown_until": "2027-05-29"
      },
      "bytedance/ui-tars-desktop": {
        "full_name": "bytedance/ui-tars-desktop",
        "purged_at": "2026-11-30",
        "reason": "upstream_archived",
        "summary_one_line": "上游已归档，留存本地 Agent Server 的 loopback、令牌和 Host/Origin 安全约束。",
        "distilled_to": [
          "db/insights/patterns.md#PAT-002"
        ],
        "reopen_if": [
          "unarchived_with_resumed_security_maintenance",
          "maintained_successor_with_verified_migration"
        ],
        "cooldown_until": "2099-12-31"
      },
      "Tencent/SelfEvolvingAgent": {
        "full_name": "Tencent/SelfEvolvingAgent",
        "purged_at": "2026-11-30",
        "reason": "low_score_skipped",
        "summary_one_line": "论文复现代码缺少面向应用的稳定运行时，保存模型依赖与张量分支的复现边界。",
        "distilled_to": [
          "db/insights/anti_patterns.md#ANTI-001"
        ],
        "reopen_if": [
          "installable_maintained_runtime_release",
          "versioned_model_interfaces_and_reproducibility_ci"
        ],
        "cooldown_until": "2027-05-29"
      },
      "j-256/stream-eval": {
        "full_name": "j-256/stream-eval",
        "purged_at": "2026-11-30",
        "reason": "low_score_skipped",
        "summary_one_line": "保留过往实现证据，GitHub 近 30 天无提交、Issue 或 PR。现有技能评测基准已覆盖其通用结构。",
        "no_distillable_value": true,
        "distilled_to": [],
        "reopen_if": [
          "recent_release_with_active_maintenance",
          "distinct_cross_host_acceptance_with_reproducible_fixtures"
        ],
        "cooldown_until": "2027-05-29"
      }
    }
  },
  "lifecycle_policy_version": "2.0.0"
};
