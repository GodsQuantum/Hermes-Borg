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
- 🔔 **在合适的时机提醒。** IntentCue 是可选的显式会话提醒预览，不增加推理请求或定时操作。
- 🧩 **保持轻量。** Borg 不发起额外模型调用，不增加依赖、权限、遥测、后台服务或浏览器引擎。

Auto-Observe 为可选功能；v0.4.0 中 **ContextPack 默认启用**。保护模式可配置。请参阅下方快速开始。

## 🌍 已经吸收了哪些功能？

我们标明每项创意的来源，区分已实现功能和实验方向。这些是**适配 Hermes 原生机制的原创实现，并非复制其他项目的引擎或源代码**。

| 灵感来源 | 原项目的长处 | Hermes-Borg v0.5.0 的适配 |
|---|---|---|
| <img src="https://raw.githubusercontent.com/n8n-io/nod/nod-v0.10.7/public/nod-logo.png" height="24" alt="Nod logo"> [n8n Labs 的 Nod](https://github.com/n8n-io/nod) | [将外部内容视为数据，并根据用户授权审查操作](https://nod.n8n.io/docs/trust/approvals/) | 支持 JSON 工具结果的轻量注入信号检测；protect/strict 模式使用原生审批，并可阻止不透明执行器或委派。Borg **没有**复制 Nod 的独立语义信任检查模型。 |
| <img src="https://raw.githubusercontent.com/vercel-labs/agent-browser/v0.45.0/docs/src/app/og/labs-logo.svg" height="24" alt="Vercel Labs logo"> [Vercel agent-browser](https://github.com/vercel-labs/agent-browser) | 紧凑页面观察与交互元素引用 | Auto-Observe：有界可见文本、标签、选择器和链接，减少重复页面读取。尚未实现与快照绑定的稳定元素引用。 |
| <img src="https://playwright.dev/img/playwright-logo.svg" height="24" alt="Playwright logo"> [Microsoft Playwright MCP](https://github.com/microsoft/playwright-mcp) | [交互后返回有用的页面状态](https://github.com/microsoft/playwright.dev/blob/main/mcp/snapshots.mdx) | 在受支持的原生导航和点击序列后补充观察，并恢复原本被丢弃的输出。不自动重放操作，不增加推理请求或 Playwright 后端。 |
| <img src="https://raw.githubusercontent.com/openclaw/openclaw/v2026.12.1/ui/public/favicon.svg" height="24" alt="OpenClaw logo"> [OpenClaw](https://github.com/openclaw/openclaw) | [精简工具结果上下文](https://docs.openclaw.ai/concepts/session-pruning) | ContextPack：无损压缩原生网页读取结果的 JSON。借鉴精简上下文理念的原创适配，并非移植 OpenClaw 的裁剪引擎。 |
| [OpenClaw](https://github.com/openclaw/openclaw) | [Standing intents](https://docs.openclaw.ai/concepts/standing-intents) | IntentCue 预览：利用原生请求中间件实现字面匹配、精确范围和持久化尝试限制，不新增自主调度器。 |

### 🔬 研究方向，而非已交付功能

受 Nod 启发的不确定操作恢复和快照增量已进行原型实验，但收益不稳定，因此相关旧模块仍属实验性质，默认关闭。其他研究来源包括 [Public Browser](https://github.com/Silbercue/public-browser) 的批量执行、[OpenClaw](https://github.com/openclaw/openclaw) 的记忆与工作流程，以及 [IronClaw](https://github.com/nearai/ironclaw) 的权限和隔离架构。Instinct 风格的主动协助及成功工作流程复用也是研究方向，不属于 v0.5.0 已交付功能。

[ASSIMILATION.md](ASSIMILATION.md) 记录带日期的上游调研、已验证功能、排除的重复能力与尚在实验的方向。各项目标志仅用于标识，不代表官方认可或隶属关系。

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

## 🚀 快速开始

需要兼容版本的 Hermes Agent（manifest: >=0.23.5, <1.0）。使用原生插件管理器：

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
        browser_workflows: false
        browser_snapshots: false
~~~

Auto-Observe 默认关闭。建议先使用 audit 模式，保留原生浏览器和审批配置。设置 browser_auto_observe 为 false 即可关闭该功能；使用 hermes plugins disable hermes-borg 停用整个插件。可使用 --ref 指定审核过的不可变提交；现有网关使用 Hermes 原生重新加载机制。

ContextPack 默认开启。设置 compact_web_results 为 false 可以隔离或停用该功能；不改变工具参数，不增加调用。

### IntentCue 可选配置（预览）

默认关闭，不预置规则。在 Hermes v0.23.6 中，将显式规则合并到目标配置的插件设置，然后使用原生重新加载机制。[完整 YAML 示例](README.md#intentcue-setup-optional-preview)。填写宿主提供的准确会话与发送者 ID、字面关键词、未来过期时间、冷却时间及尝试次数。

不自动发现提醒，不安排定时发送。仅支持身份完整、范围匹配的纯文本用户消息和 chat-completions 请求；跳过委派回合。不要配置秘密，群聊提醒需考虑回复的可见对象。模型收到的是建议性提醒，不是授权。Borg 不将注入的提醒保存到会话历史，但模型回复及宿主或供应商日志仍可能包含内容。SQLite 在各配置文件的插件数据目录中仅保存有界的哈希尝试标识与时间戳；尝试不等于成功送达。重复使用规则 ID 会保留预算。取消时删除规则或关闭功能并重新加载。不自动转换已有记忆。关闭预览时，原生验证器可能提示已声明的中间件未注册，这是有意设计。

## 🧭 工作原理

通过 Python AST 静态分析识别有限的同步浏览器调用序列，在原始调用后补充有界只读观察，不重放点击，不自行执行写操作。仅对不含点击的已识别同步序列修复无效的顶层 await；复杂代码保持不变。不新增模型工具定义，不发起额外推理请求。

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
