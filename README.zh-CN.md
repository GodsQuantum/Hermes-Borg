<div align="center">

<img src="assets/logo.svg" width="100" alt="Hermes-Borg 几何立方体标志">

# Hermes-Borg

**保留原生 Hermes，吸收经过验证的改进。**

由 **GodsQuantum** 开发的 [Hermes Agent](https://github.com/NousResearch/hermes-agent) 轻量模块化插件。

[English](README.md) · [Français](README.fr.md) · 简体中文

</div>

## 为什么使用 Borg？

Hermes 已具备浏览器、工具、记忆和原生审批机制。Borg 不是新的智能体或浏览器服务，而是吸收智能体生态中经过测试的小型改进；当上游具备等效能力时，移除冗余模块。

- ⚡ **减少无效浏览器调用**：可选的 Auto-Observe 为有限的原生导航和点击序列补充有用的观察结果，无需额外的模型调用。
- 🛡️ **纵深防御**：识别工具结果中的已知提示注入信号，可选择请求原生审批或阻止不透明的执行器。
- 🔒 **减少意外披露**：限制自动生成的元数据和可见内容，避开常见敏感路径和表单。
- 🧩 **不增加依赖、权限、后台服务或遥测。**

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

## 🔐 安全与隐私

Borg 不是沙箱、数据防泄漏产品或安全边界。模式匹配可能漏掉未知攻击，也可能误报正常引用。可见页面或显式读取可能包含个人信息；路径和表单启发式规则无法识别所有隐私内容。Hermes 原生存储、日志、模型请求与审批仍然适用；无人值守的自动批准不具备保护效果。请继续遵循最小权限和账户隔离原则。

[安全策略](SECURITY.md) · [测试和复现](BENCHMARKS.md)

~~~sh
python3 -B -m unittest discover -s tests -v
hermes plugins validate --json .
hermes plugins doctor --ci .
~~~

独立社区项目，与 Nous Research 无官方关联。原创实现，Apache-2.0 许可证。
