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
- 🧩 **保持轻量。** Borg 不发起额外模型调用，不增加依赖、权限、遥测、后台服务或浏览器引擎。

v0.3.0 的 Auto-Observe 为可选功能，保护模式可配置。请参阅下方快速开始。

## 🌍 已经吸收了哪些功能？

我们标明每项创意的来源，区分已实现功能和实验方向。这些是**适配 Hermes 原生机制的原创实现，并非复制其他项目的引擎或源代码**。

| 灵感来源 | 原项目的长处 | Hermes-Borg v0.3.0 的适配 |
|---|---|---|
| [n8n Labs 的 Nod](https://github.com/n8n-io/nod) | [将外部内容视为数据，并根据用户授权审查操作](https://nod.n8n.io/docs/trust/approvals/) | 支持 JSON 工具结果的轻量注入信号检测；protect/strict 模式使用原生审批，并可阻止不透明执行器或委派。Borg **没有**复制 Nod 的独立语义信任检查模型。 |
| [Vercel agent-browser](https://github.com/vercel-labs/agent-browser) | 紧凑页面观察与交互元素引用 | Auto-Observe：有界可见文本、标签、选择器和链接，减少重复页面读取。尚未实现与快照绑定的稳定元素引用。 |
| [Microsoft Playwright MCP](https://github.com/microsoft/playwright-mcp) | [交互后返回有用的页面状态](https://github.com/microsoft/playwright.dev/blob/main/mcp/snapshots.mdx) | 在受支持的原生导航和点击序列后补充观察，并恢复原本被丢弃的输出。不自动重放操作，不增加推理请求或 Playwright 后端。 |

### 🔬 研究方向，而非已交付功能

受 Nod 启发的不确定操作恢复和快照增量已进行原型实验，但收益不稳定，因此相关旧模块仍属实验性质，默认关闭。其他研究来源包括 [Public Browser](https://github.com/Silbercue/public-browser) 的批量执行、[OpenClaw](https://github.com/openclaw/openclaw) 的记忆与工作流程，以及 [IronClaw](https://github.com/nearai/ironclaw) 的权限和隔离架构。Instinct 风格的主动协助及成功工作流程复用也是研究方向，不属于 v0.3.0 已交付功能。

## ♻️ 持续吸收的原则

随着智能体生态不断演进，Borg 将持续遵循：

**发现优秀功能 → 原生适配 → 与原生 Hermes 对照测试 → 保留实测收益 → 移除冗余模块。**

每项贡献都应注明灵感来源，用通俗语言说明收益，使用同一模型对照测试等效任务，并检查回归、权限和隐私。无实测收益的功能保留为实验或弃用；当 Hermes 上游提供等效功能时，优先使用原生实现，移除冗余 Borg 模块。

发现其他智能体的实用功能？欢迎在 [Issues](https://github.com/GodsQuantum/Hermes-Borg/issues) 中提出项目、功能及实际使用示例。这正是本仓库长期存在的意义。

## 📊 实测结果

<img src="assets/benchmark.svg" alt="实测：模型 token 从 46527 降至 21435，浏览器调用从 20 降至 9，总耗时从 90.536 秒降至 64.134 秒">

| 三个相同任务，同一模型 | 原生 Hermes | Hermes + Borg |
|---|---:|---:|
| 完成任务 | 2/3 | **3/3** |
| 模型 token 总量 | 46,527 | **21,435（−53.9%）** |
| 浏览器调用 | 20 | **9（−55%）** |
| 模型调用 | 22 | **11（−50%）** |
| 总耗时 | 90.536 秒 | **64.134 秒（−29.2%）** |

三个合成浏览器场景，固定 Nemotron 3.5 Super 模型，相同提示词、工具定义及调用预算，真实 Chromium 和服务端操作验证。每个场景每种配置一次试验；基线包含一个未完成任务。**这些是有限实验结果，而非普遍性能或安全保证。** [实验方法及详细数据](BENCHMARKS.md)。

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
        browser_workflows: false
        browser_snapshots: false
~~~

Auto-Observe 默认关闭。建议先使用 audit 模式，保留原生浏览器和审批配置。设置 browser_auto_observe 为 false 即可关闭该功能；使用 hermes plugins disable hermes-borg 停用整个插件。可使用 --ref 指定审核过的不可变提交；现有网关使用 Hermes 原生重新加载机制。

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
