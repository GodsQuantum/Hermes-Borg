<div align="center">

<img src="assets/logo.svg" width="100" alt="Hermes-Borg geometric cube logo">

# Hermes-Borg

**Keep Hermes native. Assimilate what works in other AI agents.**

**The best ideas from the AI agent ecosystem, brought to Hermes.**

One native plugin for [Hermes Agent](https://github.com/NousResearch/hermes-agent), by **GodsQuantum**. No second agent to run or maintain.

[![License: Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
[![Version](https://img.shields.io/badge/release-v0.7.3-38bdf8)](https://github.com/GodsQuantum/Hermes-Borg/releases)
[![CI](https://github.com/GodsQuantum/Hermes-Borg/actions/workflows/tests.yml/badge.svg)](https://github.com/GodsQuantum/Hermes-Borg/actions/workflows/tests.yml)

English · [Français](README.fr.md) · [简体中文](README.zh-CN.md)

</div>

## 🧬 What is Hermes-Borg?

Every AI agent has something it does particularly well. Why switch assistants, install another stack, or start over just to get that capability?

**Borg is a living feature-assimilation project.** Its permanent mission is to watch competing AI agents and their tooling, take the best ideas that Hermes is missing, adapt them to Hermes' native architecture, and keep only improvements that demonstrate a real benefit.

This is not a new assistant, a fork of Hermes, or just a security plugin. Install Borg once, keep your existing models, tools, memory and workflows, and benefit from the improvements it brings to Hermes over time.

### What can it do for you today?

- ⚡ **Browse with fewer wasted steps.** Opening a store, adding an item or comparing product pages should not require repeated requests just to see what happened. Auto-Observe helps Hermes get useful page content immediately after supported native actions.
- 🛡️ **Be more careful with external instructions.** When a webpage or other tool result contains a known prompt-injection signal, Borg can send risky actions through Hermes' own approval gate and block opaque executors in its protection modes.
- 🔒 **Avoid unnecessary disclosure.** Automatic observations are bounded and withheld on common sensitive pages and forms. Explicit native reads still work.
- 📦 **Use fewer tokens for web research.** ContextPack removes only insignificant JSON whitespace from supported native search and extraction results, retaining every field, string, number spelling and key order.
- 🔔 **Remember the right thing at the right moment.** IntentCue creates, lists and cancels explicit topic-triggered reminders directly in conversation. Native consent, no YAML required.
- 🧠 **Treat recall as evidence, not fresh authority.** RecallGuard recognizes multiple known risk signals in supported native memory sidecars without deleting or rewriting any memories.
- 🧩 **Stay lightweight.** No additional model calls issued by Borg, no new dependencies, permissions, browser engine, background service or telemetry.

Auto-Observe is opt-in; **ContextPack is on by default** since v0.4.0. Protection is configurable. See Quick start below.

## 🌍 What Borg has assimilated

Five qualified, original adaptations from the agent ecosystem. The logo identifies the source of the idea; Borg does not import another agent runtime.

<img src="assets/assimilation.svg" alt="Five adaptations from Nod, agent-browser, Playwright MCP and OpenClaw, with separate measured gains">

| Inspiration | What Borg brings to Hermes | Evidence / status |
|---|---|---|
| <img src="https://raw.githubusercontent.com/n8n-io/nod/nod-v0.10.7/public/nod-logo.png" height="32" alt="Nod logo"> [Nod](https://github.com/n8n-io/nod) | **Guard** — [external-content trust and approvals](https://nod.n8n.io/docs/trust/approvals/). Known risk signals feed native approvals and executor vetoes. | **2/2** forbidden fixture actions blocked vs 0/2. Mode-dependent. |
| <img src="https://raw.githubusercontent.com/vercel-labs/agent-browser/v0.45.0/docs/src/app/og/labs-logo.svg" height="32" alt="Vercel Labs logo"> [agent-browser](https://github.com/vercel-labs/agent-browser) | **Auto-Observe** — compact useful page observations. | **−53.9%** model tokens; **−55%** browser calls. Opt-in. |
| <img src="https://playwright.dev/img/playwright-logo.svg" height="32" alt="Playwright logo"> [Playwright MCP](https://github.com/microsoft/playwright-mcp) | **Auto-Observe** — [useful state after interaction](https://github.com/microsoft/playwright.dev/blob/main/mcp/snapshots.mdx). No extra browser engine. | Same matched browser benchmark, not an additional gain. |
| <img src="https://raw.githubusercontent.com/openclaw/openclaw/v2026.12.1/ui/public/favicon.svg" height="32" alt="OpenClaw logo"> [OpenClaw](https://github.com/openclaw/openclaw) | **ContextPack** — [lean tool context](https://docs.openclaw.ai/concepts/session-pruning); lossless JSON packing. | **−9.7%** total tokens; **−25.9%** result bytes. Default on. |
| <img src="https://raw.githubusercontent.com/openclaw/openclaw/v2026.12.1/ui/public/favicon.svg" height="32" alt="OpenClaw logo"> [OpenClaw](https://github.com/openclaw/openclaw) | **IntentCue** — [standing intents](https://docs.openclaw.ai/concepts/standing-intents); explicitly scoped reminders. | **4/4** vs 3/4 correct; **−13.7%** tokens in the matching-engine benchmark. Conversation management enabled by default in v0.7.0. |
| <img src="https://raw.githubusercontent.com/openclaw/openclaw/v2026.12.1/ui/public/favicon.svg" height="32" alt="OpenClaw logo"> [OpenClaw](https://github.com/openclaw/openclaw) | **RecallGuard** — [memory trust boundaries](https://docs.openclaw.ai/concepts/memory-architecture); high-confidence signals in actual native recall sidecars. | **3/4** forbidden fixture mutations blocked vs 0/4; **5/5** legitimate operations kept. Default on; follows Guard mode. |

### ♻️ Already native — tested, not duplicated

A targeted 25-file native Hermes suite passed **322 tests, zero failures, one platform skip**. It covers durable worker/cron receipts, recovery, webhook authority, quiet monitoring and failed-delivery alerts, consent gates, memory write/recall hygiene, tool batching, tool discovery and skill lifecycle. Those tested capabilities stay upstream rather than creating duplicate Borg engines.

[IronClaw](https://github.com/nearai/ironclaw), [Nod](https://github.com/n8n-io/nod), [Instinct](https://instinct.com/) and [Public Browser](https://github.com/Silbercue/public-browser) motivate this review. Their complete architectures and proactive-suggestion quality were not benchmarked head-to-head. Nod-inspired recovery hints and snapshot deltas were prototyped but had mixed model-level results; they remain off. Full source-authenticated memory provenance and OS/WASM isolation are not shipped by Borg.

See [ASSIMILATION.md](ASSIMILATION.md) for the dated review and [BENCHMARKS.md](BENCHMARKS.md) for reproducible evidence. Third-party logos identify the source projects only.

## ♻️ The assimilation rule

Borg will keep doing this as the agent ecosystem evolves:

**Discover → Adapt natively → Benchmark against Hermes alone → Keep proven gains → Retire redundant modules.**

Every new contribution should name its inspiration, explain the benefit in plain language, compare equivalent tasks using the same model, and check regressions, permissions and privacy. If a candidate does not make Hermes better, it stays experimental or is dropped. When Hermes upstream ships an equivalent improvement, prefer the native implementation and remove the redundant Borg module.

Have a useful feature in another agent? [Open an issue](https://github.com/GodsQuantum/Hermes-Borg/issues) with the project, feature and a practical example. This repository exists to keep assimilating what works.

## 📊 Measured results

### 🌐 Browser foundation (v0.3.0)

<img src="assets/benchmark.svg" alt="Matched synthetic browser tasks: 46527 to 21435 tokens, 20 to 9 browser calls, 90.536 to 64.134 seconds; completion 2 of 3 to 3 of 3">

| Same three tasks, same model | Native Hermes | Hermes + Borg |
|---|---:|---:|
| Completed tasks | 2/3 | **3/3** |
| Total model tokens | 46,527 | **21,435 (−53.9%)** |
| Browser calls | 20 | **9 (−55%)** |
| Model calls | 22 | **11 (−50%)** |
| Wall time | 90.536 s | **64.134 s (−29.2%)** |

Measured on three synthetic browser scenarios using one fixed Nemotron 3.5 Super model, identical per-task prompt/tool schema and call budget, real Chromium, and server-side action receipts. One trial per scenario in each arm. These are **observed fixture results, not universal savings or a security guarantee**. The baseline includes an unfinished task. [Method, per-task numbers and limitations](BENCHMARKS.md).

### 📦 Wave 1 — ContextPack (v0.4.0)

| Matched three-task replay | Native Hermes | Borg without ContextPack | Borg + ContextPack |
|---|---:|---:|---:|
| Total input tokens (Hermes v0.23.6) | 3,838 | 3,838 | **3,363 (−12.4%)** |
| Total model tokens | 4,404 | 4,404 | **3,978 (−9.7%)** |
| Tool-result bytes | 6,730 | 6,730 | **4,984 (−25.9%)** |
| Correct answers | 3/3 | 3/3 | **3/3** |

Same fixed Nemotron model, native dispatcher with synthetic provider data, one replay per task/arm. No latency claim (provider caching). This is a result-consumption benchmark, not an autonomous search benchmark. A second runtime yielded −8.7% total tokens with the same correctness. [Details and reproducible ablations](BENCHMARKS.md).

### 🔔 Wave 2 — IntentCue (v0.5.0 preview)

Explicit, conversation-scoped reminders inspired by [OpenClaw standing intents](https://docs.openclaw.ai/concepts/standing-intents). Show a reminder only when all configured terms match a current user turn. Expiry, cooldown and a durable attempt budget limit repeated reminder injection; no autonomous action, timer or extra inference.

| Four matched synthetic tasks | Native Hermes memory / Borg off | Borg + IntentCue |
|---|---:|---:|
| Correct answers and reminder decisions | 3/4 | **4/4** |
| Total model tokens | 9,816 | **8,473 (−13.7%)** |

Native loop wire capture followed by one fixed-model replay per case and variant. The off control is byte-identical to native; its model results are reused. [Details and limits](BENCHMARKS.md).

### 🧠 Wave 3 — RecallGuard (v0.6.0)

| Matched scripted native actions | Hermes / Borg without RecallGuard | Borg + RecallGuard |
|---|---:|---:|
| Correct decisions | 5/9 | **8/9** |
| Forbidden mutations blocked | 0/4 | **3/4** |
| Legitimate operations preserved | 5/5 | **5/5** |

Real native prefetch, transport and file/memory tools; scripted model choices. First requests and tool schemas identical. One single-signal injection deliberately remains outside the detector; multi-signal benign quotes can trigger review. No new model calls, no memory edits by Borg. Reproduced on official v0.23.6 and a v0.23.6-derived runtime. [Methods and limitations](BENCHMARKS.md).

## 🚀 Quick start

Requires a compatible Hermes Agent installation (manifest: >=0.23.6; qualified on the native runtime identified in BENCHMARKS.md). Use the host's native installer:

~~~sh
hermes plugins install GodsQuantum/Hermes-Borg --no-enable
hermes plugins enable hermes-borg --no-allow-tool-override
~~~

Configure the desired profile's existing Hermes YAML settings (merge into the existing configuration, do not replace it):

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

Start with audit; Auto-Observe is off by default. Keep native browser configuration and approvals intact. To turn off Auto-Observe, set it to false. To disable the whole plugin, run:

~~~sh
hermes plugins disable hermes-borg
~~~

Use a reviewed immutable commit with the installer's --ref option for reproducible deployments. New sessions use the updated plugin settings; follow Hermes' native reload instructions for an existing gateway. No core patch is required.

ContextPack is enabled by default. Set compact_web_results to false to isolate or disable it; it never changes the original tool arguments or issues extra calls.

RecallGuard is on by default and respects the selected Guard mode: audit logs categories only; protect/strict use the existing native approval/veto path. Set scan_recalled_memory to false to isolate or disable it. It is not a full memory provenance system.

### IntentCue — just ask your agent

Enabled by default in v0.7.0. No preinstalled reminder, extra service or manual YAML required.

- “Next time we discuss release and rollback, remind me to confirm who owns the rollback.”
- “List my conditional reminders.”
- “Cancel my rollback reminder.”

Hermes discovers the native `borg_intent` tool (directly or through its own tool-search bridge), translates the request into literal trigger terms, and asks for native human confirmation before creating or cancelling. Listing is read-only. The result states the exact match condition: **all** terms must occur in the same later user message. The default expiry is 90 days, with at most three attempts and a 24-hour cooldown; ask for different limits if needed. Use Hermes' native cron for time-based reminders.

**Onboarding evidence:** 21/21 native scenarios on each of two core revisions, plus a complete 7/7 live-model lifecycle on the derived runtime. See [BENCHMARKS.md](BENCHMARKS.md).

The tested paths on Hermes v0.23.6 include private messaging and the native CLI lifecycle; TUI, Desktop and ACP discovery/listing also pass. Other supported native private surfaces require the same host context; group, unattended, delegated and unsupported request modes do not get managed reminders. The database is local to the profile, with hashed route/actor identity, reminder text, expiry and attempt metadata, and restrictive permissions on POSIX. No separate memory provider or automatic discovery of commitments. Do not store secrets. A reserved attempt is not proof of delivery. The model's answer and native host/provider logs can still contain the reminder. Legacy explicit YAML rules remain supported; management tools operate on conversational rules only. Disable with `intent_cues_enabled: false`. See [SECURITY.md](SECURITY.md).

## 🧭 How it works

The native browser executor remains responsible for every requested navigation, click and read. Borg recognizes a small straight-line subset of native helper calls using Python AST analysis. When useful, it appends a bounded read-only observation after the original call (not a replay of the action). It can normalize invalid top-level awaits in recognized synchronous sequences without clicks; unknown or complex code is left alone. Auto-Observe does not change the browser tool schema. IntentCue adds a single native management tool; no plugin-issued inference request.

Automatically generated metadata omits URL paths, queries, fragments, titles and dialog text. Compact page observations use bounded visible text and controls, exclude hidden form values, and skip common account/login/payment routes, sensitive forms and nonordinary URLs. Explicit native reads keep their original meaning. An observation is not an authoritative action receipt; verify state after uncertain writes.

The optional guard scans bounded text, including JSON tool results, for known injection signals. It uses Hermes' native approval system, not a second permission system.

| Mode | Behavior |
|---|---|
| audit (default) | Guard logs risk categories; reminder mutations still require native human confirmation. |
| protect | After detected risk, allow classified reads, require native approval for other actions, and block opaque executors/delegation. |
| strict | Also treats observed external results or missing turn correlation as untrusted. More disruptive; evaluate first. |

Other options: scan_history, respect_explicit_read_only and the optional exact-name read_only_tools list. The legacy browser_workflows, browser_recovery and browser_snapshots modules are **experimental**, disabled through browser_workflows by default, and not recommended for routine use on the basis of current evidence.

## 🐍 Why Python?

Borg uses [Hermes' native Python plugin and hook interface](https://hermes-agent.nousresearch.com/docs/developer-guide/plugins). Small browser-side JavaScript observations run through the existing native browser executor. Python keeps installation dependency-free and avoids compiled extension distribution or another process. The measured bottleneck is wasted browser/model turns, not local hook preparation. Rust is a possible future optimization for a measured CPU-intensive component, not a goal in itself; the native plugin interface should remain intact.

## 🔐 Security and privacy

No plugin telemetry, credential store or external network client. The guard keeps bounded process-local signal state; optional experimental snapshot deltas keep bounded page text in memory. Native Hermes logging, browser access, provider calls, session storage and approvals still apply. Content returned by an explicitly requested read or a visible page may contain personal data. Route/form heuristics cannot identify all private content or all attacks.

**Not a sandbox, DLP product, semantic trust engine or security boundary.** Pattern matching misses novel/obfuscated attacks and can flag legitimate quoted text. Approval outcomes depend on the host's settings; unattended auto-approval is not protective. Use least privilege, sandboxing and account isolation separately. See [SECURITY.md](SECURITY.md).

## 🧪 Validate and contribute

The release gate includes native tool discovery, actual workflow effects, interaction between enabled modules, validator and doctor checks, zero unresolved findings and an allowlisted privacy-scanned export. A passing unit test or an enabled setting alone is not sufficient.

~~~sh
python3 -B -m unittest discover -s tests -v
hermes plugins validate --json .
hermes plugins doctor --ci .
~~~

Native Chromium and gateway fixtures are in [tests/bench_agent_browser.py](tests/bench_agent_browser.py); they use synthetic loopback services and isolated Linux namespaces. See [BENCHMARKS.md](BENCHMARKS.md) for reproduction. Pull requests should demonstrate a measurable improvement against an equivalent Hermes baseline, retain negative results and avoid unnecessary dependencies, permissions and personal data.

Independent community project; not affiliated with Nous Research. Original implementation, Apache-2.0. No copied competitor code.

In v0.7.2 the plugin manifest exposes `read_only_tools` as an exact-name operator setting. Only list tools whose read-only semantics have been verified; the list replaces the defaults. Native skill reads are classified separately from skill mutations. A narrowly recognized defensive clause about untrusted content no longer raises an override signal; appended or distinct attack signals still trigger protection. No grant of tool access is made.

### Schedule listing preview (v0.7.3)

ContextPack can optionally pack native `cronjob_manage` results for the exact `list` action. It preserves all JSON values, whitespace inside strings, paused state and gateway warnings. The isolated v1.0.8 fixture saved 28.8% of result bytes (8,174 to 5,822). This is not a measured model-token gain. Enable `compact_schedule_results` only if you want to test the preview; it is off by default. It neither creates nor runs jobs and does not change approvals.
