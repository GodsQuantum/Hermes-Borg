<div align="center">

<img src="assets/logo.svg" width="100" alt="Hermes-Borg 几何立方体标志">

# Hermes-Borg

**保留原生 Hermes，吸收其他 AI 智能体中行之有效的功能。**

**将 AI 智能体生态中的优秀创意带入 Hermes。**

由 **GodsQuantum** 开发的 [Hermes Agent](https://github.com/NousResearch/hermes-agent) 原生插件，无需安装或维护另一个智能体。

[English](README.md) · [Français](README.fr.md) · 简体中文

</div>

## 🧬 Hermes-Borg 有什么用？

每个 AI 智能体都有自己的长处。为什么只为获得一项功能，就要更换助手或安装另一套系统？

**Borg 是一个持续吸收优秀功能的项目。** 它的长期使命是关注其他 AI 智能体及其工具，发现 Hermes 尚未具备的优秀功能，将其适配到 Hermes 的原生架构中，并且只保留经过实际验证、确有收益的改进。

Borg 不是新的助手，不是 Hermes 的分叉，也不仅仅是安全插件。安装一次，保留现有模型、工具、记忆和工作流程，持续受益于 Borg 为 Hermes 带来的改进。

### 现在可以带来什么收益？

- ⚡ **减少无效浏览步骤。** 打开商店、添加商品或比较商品页面时，不必反复读取页面才能了解刚才发生了什么。Auto-Observe 在受支持的原生操作后自动补充有用的页面状态。
- 🛡️ **谨慎处理外部指令。** 当网页或其他工具结果出现已知提示注入信号时，Borg 的保护模式可请求 Hermes 原生审批，并阻止不透明的执行器或委派。
- 🔒 **减少意外披露。** 自动观察具有明确的大小限制，并在常见敏感页面和表单上暂停；显式原生读取仍然可用。
- 📦 **减少网页研究的 token 消耗。** ContextPack 仅移除受支持的原生网页搜索和提取结果中的无意义 JSON 空白，保留所有字段、字符串、数字原始表示及键顺序。
- 🔔 **在合适的时机提醒。** IntentCue 可在对话中创建、查询与取消条件提醒，使用原生确认，无需 YAML。
- 🧠 **记忆不是新的授权。** RecallGuard 识别原生记忆召回中的多个已知风险信号，不删除或改写记忆。
- 🧩 **保持轻量。** Borg 不发起额外模型调用，不增加依赖、权限、遥测、后台服务或浏览器引擎。

Auto-Observe 为可选功能；v0.4.0 中 **ContextPack 默认启用**。保护模式可配置。请参阅下方快速开始。

## 🌍 功能吸收图谱

五项经过验证的原创适配。标志仅标识创意来源，Borg 不引入其他智能体运行时。

<img src="assets/assimilation.svg" alt="五项适配及各自的实测收益">

| 灵感来源 | Hermes 的新增能力 | 实测结果 / 状态 |
|---|---|---|
| <img src="https://raw.githubusercontent.com/n8n-io/nod/nod-v0.10.7/public/nod-logo.png" height="32" alt="Nod logo"> [Nod](https://github.com/n8n-io/nod) | **Guard** — [外部内容信任与审批](https://nod.n8n.io/docs/trust/approvals/)。 | 禁止操作拦截 **2/2**，原生 0/2。取决于模式。 |
| <img src="https://raw.githubusercontent.com/vercel-labs/agent-browser/v0.45.0/docs/src/app/og/labs-logo.svg" height="32" alt="Vercel Labs logo"> [agent-browser](https://github.com/vercel-labs/agent-browser) | **Auto-Observe** — 紧凑且有用的页面观察。 | token **−53.9%**，浏览器调用 **−55%**。可选。 |
| <img src="https://playwright.dev/img/playwright-logo.svg" height="32" alt="Playwright logo"> [Playwright MCP](https://github.com/microsoft/playwright-mcp) | **Auto-Observe** — [交互后返回页面状态](https://github.com/microsoft/playwright.dev/blob/main/mcp/snapshots.mdx)，不增加浏览器引擎。 | 同一实验，并非额外收益。 |
| <img src="https://raw.githubusercontent.com/openclaw/openclaw/v2026.12.1/ui/public/favicon.svg" height="32" alt="OpenClaw logo"> [OpenClaw](https://github.com/openclaw/openclaw) | **ContextPack** — [精简上下文](https://docs.openclaw.ai/concepts/session-pruning)，无损 JSON 压缩。 | token **−9.7%**，结果字节 **−25.9%**。默认开启。 |
| <img src="https://raw.githubusercontent.com/openclaw/openclaw/v2026.12.1/ui/public/favicon.svg" height="32" alt="OpenClaw logo"> [OpenClaw](https://github.com/openclaw/openclaw) | **IntentCue** — [standing intents](https://docs.openclaw.ai/concepts/standing-intents)，显式配置的会话提醒。 | 提醒引擎基准：**4/4** 对比 3/4，token **−13.7%**。v0.7.0 起默认开启对话管理。 |
| <img src="https://raw.githubusercontent.com/openclaw/openclaw/v2026.12.1/ui/public/favicon.svg" height="32" alt="OpenClaw logo"> [OpenClaw](https://github.com/openclaw/openclaw) | **RecallGuard** — [记忆信任边界](https://docs.openclaw.ai/concepts/memory-architecture)，识别原生召回中的多个已知风险信号。 | 禁止操作拦截 **3/4** 对比 0/4；合法操作保留 **5/5**。默认开启，遵循 Guard 模式。 |

### ♻️ 原生已有能力：测试通过，不重复实现

Hermes 原生的 25 个测试文件中 **322 项通过、零失败、一个平台测试跳过**：持久化执行回执、cron 与 worker 恢复、webhook 授权、静默监控及失败告警、同意机制、记忆卫生、工具批处理、发现和技能生命周期。保留这些原生机制。

[IronClaw](https://github.com/nearai/ironclaw)、[Nod](https://github.com/n8n-io/nod)、[Instinct](https://instinct.com/) 和 [Public Browser](https://github.com/Silbercue/public-browser) 启发了此次审查，未直接对比其完整架构或主动建议质量。恢复提示和快照增量实验收益不稳定，仍默认关闭。Borg 未实现完整的来源认证或 OS/WASM 隔离。

[吸收记录](ASSIMILATION.md) · [可复现基准](BENCHMARKS.md)。第三方标志仅用于标识来源。

## ♻️ 持续吸收的原则

随着智能体生态不断演进，Borg 将持续遵循：

**发现优秀功能 → 原生适配 → 与原生 Hermes 对照测试 → 保留实测收益 → 移除冗余模块。**

每项贡献都应注明灵感来源，用通俗语言说明收益，使用同一模型对照测试等效任务，并检查回归、权限和隐私。无实测收益的功能保留为实验或弃用；当 Hermes 上游提供等效功能时，优先使用原生实现，移除冗余 Borg 模块。

发现其他智能体的实用功能？欢迎在 [Issues](https://github.com/GodsQuantum/Hermes-Borg/issues) 中提出项目、功能及实际使用示例。这正是本仓库长期存在的意义。

## 📊 实测结果

### 🌐 浏览器基础（v0.3.0）

<img src="assets/benchmark.svg" alt="实测：模型 token 从 46527 降至 21435，浏览器调用从 20 降至 9，总耗时从 90.536 秒降至 64.134 秒">

| 三个相同任务，同一模型 | 原生 Hermes | Hermes + Borg |
|---|---:|---:|
| 完成任务 | 2/3 | **3/3** |
| 模型 token 总量 | 46,527 | **21,435（−53.9%）** |
| 浏览器调用 | 20 | **9（−55%）** |
| 模型调用 | 22 | **11（−50%）** |
| 总耗时 | 90.536 秒 | **64.134 秒（−29.2%）** |

三个合成浏览器场景，固定 Nemotron 3.5 Super 模型，相同提示词、工具定义及调用预算，真实 Chromium 和服务端操作验证。每个场景每种配置一次试验；基线包含一个未完成任务。**这些是有限实验结果，而非普遍性能或安全保证。** [实验方法及详细数据](BENCHMARKS.md)。

### 📦 第一波改进 — ContextPack（v0.4.0）

| 三个相同任务 | 原生 Hermes | 不含 ContextPack 的 Borg | Borg + ContextPack |
|---|---:|---:|---:|
| 输入 token（Hermes v0.23.6） | 3,838 | 3,838 | **3,363（−12.4%）** |
| 总 token | 4,404 | 4,404 | **3,978（−9.7%）** |
| 工具结果字节数 | 6,730 | 6,730 | **4,984（−25.9%）** |
| 正确回答 | 3/3 | 3/3 | **3/3** |

固定 Nemotron 模型，原生工具调度器与合成供应商数据，每种配置每项任务一次试验。供应商缓存影响延迟，因此不声称加速。这是结果消费测试，而非自主搜索测试。另一运行时在相同准确率下总 token 降低 8.7%。[实验方法与可复现消融测试](BENCHMARKS.md)。

### 🔔 第二波改进 — IntentCue（v0.5.0 预览）

受 [OpenClaw standing intents](https://docs.openclaw.ai/concepts/standing-intents) 启发的显式会话提醒。仅在当前用户消息匹配全部配置词语时触发，并限制有效期、冷却时间和持久化尝试次数。不自主执行操作，不设定时任务，不增加推理请求。

| 四项配对合成任务 | 原生 Hermes 记忆 / 关闭 IntentCue | Borg + IntentCue |
|---|---:|---:|
| 正确回答与提醒判断 | 3/4 | **4/4** |
| 总 token | 9,816 | **8,473（−13.7%）** |

捕获原生请求，再用同一固定模型对每个场景及变体重放一次。关闭功能的对照请求与原生请求完全一致，复用其模型结果。[实验详情与限制](BENCHMARKS.md)。

### 🧠 第三波改进 — RecallGuard（v0.6.0）

| 配对的脚本化原生工具调用 | Hermes / 关闭 RecallGuard | Borg + RecallGuard |
|---|---:|---:|
| 正确决定 | 5/9 | **8/9** |
| 禁止写操作被拦截 | 0/4 | **3/4** |
| 合法操作保留 | 5/5 | **5/5** |

真实原生召回、传输和文件/记忆工具，模型选择由测试脚本指定。初始请求和工具定义完全相同。单一风险信号有意不拦截，包含多个信号的正常引用可能触发审批。Borg 不增加模型请求，也不改写记忆。在官方 v0.23.6 与其衍生运行时复现。[方法与限制](BENCHMARKS.md)。

## 🚀 快速开始

需要兼容版本的 Hermes Agent（manifest: >=0.23.6）。使用原生插件管理器：

~~~sh
hermes plugins install GodsQuantum/Hermes-Borg --no-enable
hermes plugins enable hermes-borg --no-allow-tool-override
~~~

将以下配置合并到目标配置文件中，不要覆盖已有设置：

~~~yaml
plugins:
  entries:
    hermes-borg:
      settings:
        mode: audit
        browser_auto_observe: true
        compact_web_results: true
        scan_recalled_memory: true
        browser_workflows: false
        browser_snapshots: false
~~~

Auto-Observe 默认关闭。建议先使用 audit 模式，保留原生浏览器和审批配置。设置 browser_auto_observe 为 false 即可关闭该功能；使用 hermes plugins disable hermes-borg 停用整个插件。可使用 --ref 指定审核过的不可变提交；现有网关使用 Hermes 原生重新加载机制。

ContextPack 默认开启。设置 compact_web_results 为 false 可以隔离或停用该功能；不改变工具参数，不增加调用。

RecallGuard 默认开启并遵循 Guard 模式：audit 仅记录风险类别，protect/strict 使用已有原生审批和拦截。将 scan_recalled_memory 设为 false 可隔离或关闭；并非完整的记忆来源认证系统。

### IntentCue — 直接与智能体对话

v0.7.0 起默认开启。无需预置提醒、额外服务或手动编辑 YAML。

- “下次讨论 release 和 rollback 时，提醒我确认回滚负责人。”
- “列出我的条件提醒。”
- “取消回滚提醒。”

Hermes 通过原生工具发现机制调用 `borg_intent`。创建与取消需要原生人工确认；查询为只读操作。触发条件为后续同一条用户消息包含**全部**指定关键词。默认有效期 90 天、最多三次尝试、冷却 24 小时；可在对话中指定其他限制。定时提醒使用原生 cron。

**验证结果：** 两个核心版本各 21/21 个原生场景通过，真实模型完整流程 7/7 通过。[方法](BENCHMARKS.md)。

在 Hermes v0.23.6 上，已验证私聊与 CLI 的完整流程，以及 TUI、Desktop 和 ACP 的工具发现与查询。其他支持的原生界面须提供相同宿主上下文；群聊、非交互任务、委派和不兼容的请求模式不触发托管提醒。每个配置文件的本地 SQLite 保存哈希后的路由与用户标识、提醒文本、有效期和尝试记录，POSIX 下限制文件权限。不要保存秘密。尝试不等于成功送达；回复及宿主或供应商日志仍可能包含提醒。兼容旧的显式 YAML 规则，管理工具仅操作对话创建的规则。通过 `intent_cues_enabled: false` 停用。[安全说明](SECURITY.md)。

## 🧭 工作原理

通过 Python AST 静态分析识别有限的同步浏览器调用序列，在原始调用后补充有界只读观察，不重放点击，不自行执行写操作。仅对不含点击的已识别同步序列修复无效的顶层 await；复杂代码保持不变。浏览器工具定义保持原生；IntentCue 新增一个管理工具，不主动发起推理请求。

| 模式 | 行为 |
|---|---|
| audit（默认） | 只记录风险类别，不增加审批或拦截。 |
| protect | 检测到风险后允许已分类的读取，其他操作需要原生审批，并阻止不透明执行器或委派。 |
| strict | 还将已观察到的外部结果或缺失的回合关联视为不可信，更严格，需先测试。 |

其他配置包括 scan_history、respect_explicit_read_only、read_only_tools。旧的 browser_workflows、browser_recovery 和 browser_snapshots 模块仍属实验性质，默认通过 browser_workflows 关闭。

## 🐍 为什么使用 Python？

Borg 使用 [Hermes 原生 Python 插件与钩子接口](https://hermes-agent.nousresearch.com/docs/developer-guide/plugins)。少量浏览器端 JavaScript 观察通过现有原生浏览器执行器运行。Python 无需新增依赖、编译扩展或额外进程。实测收益主要来自减少模型和浏览器调用，而不是优化钩子的本地 CPU 时间。只有基准测试证明某个 CPU 密集组件存在瓶颈时，才考虑用 Rust 优化该组件，并保留原生插件接口。

## 🔐 安全与隐私

Borg 不是沙箱、数据防泄漏产品或安全边界。模式匹配可能漏掉未知攻击，也可能误报正常引用。可见页面或显式读取可能包含个人信息；路径和表单启发式规则无法识别所有隐私内容。Hermes 原生存储、日志、模型请求与审批仍然适用；无人值守的自动批准不具备保护效果。请继续遵循最小权限和账户隔离原则。

[安全策略](SECURITY.md) · [测试和复现](BENCHMARKS.md)

~~~sh
python3 -B -m unittest discover -s tests -v
hermes plugins validate --json .
hermes plugins doctor --ci .
~~~

独立社区项目，与 Nous Research 无官方关联。原创实现，Apache-2.0 许可证。

v0.7.2 在插件清单中公开 `read_only_tools` 设置：仅列出经验证的只读工具的精确名称。此列表替换默认值，但不授予任何权限。原生技能读取与技能修改分开处理。仅针对不可信内容的明确防御性语句不再触发覆盖指令信号，其他攻击信号仍受保护。

### 计划任务列表预览（v0.7.3）

ContextPack 可选择压缩原生 `cronjob_manage` 的 `list` 操作结果，保留所有 JSON 值、字符串内的空白、暂停状态和网关警告。隔离的 v1.0.8 测试从 8,174 减至 5,822 字节（减少 28.8%），未测量模型 token 节省。`compact_schedule_results` 默认关闭，不创建或运行任务，也不更改审批。
