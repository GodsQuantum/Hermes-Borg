<div align="center">

<img src="assets/logo.svg" width="100" alt="Hermes-Borg geometric cube logo">

# Hermes-Borg

**Keep Hermes native. Assimilate what works.**

A lightweight, modular plugin for [Hermes Agent](https://github.com/NousResearch/hermes-agent) by **GodsQuantum**.

[![License: Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
[![Version](https://img.shields.io/badge/release-v0.3.0-38bdf8)](https://github.com/GodsQuantum/Hermes-Borg/releases)
[![CI](https://github.com/GodsQuantum/Hermes-Borg/actions/workflows/tests.yml/badge.svg)](https://github.com/GodsQuantum/Hermes-Borg/actions/workflows/tests.yml)

English · [Français](README.fr.md) · [简体中文](README.zh-CN.md)

</div>

## Why Borg?

Hermes already has a browser, tools, memory and native approvals. Borg is not another agent or browser service. It absorbs small, independently tested improvements from the agent ecosystem, and retires them when upstream catches up.

- ⚡ **Fewer wasted browser turns:** optional Auto-Observe makes narrowly recognized native navigation and click results useful without another model call.
- 🛡️ **Extra defense in depth:** detect known prompt-injection signals in tool results and optionally request a native approval or block opaque executors.
- 🔒 **Less accidental disclosure:** limit automatically generated metadata and visible observations; skip common sensitive routes and forms.
- 🧩 **No new dependencies, permissions, background service or telemetry.** Borg uses native Hermes hooks and leaves existing credentials and tools in place.

## 📊 Measured results

<img src="assets/benchmark.svg" alt="Matched synthetic browser tasks: 46527 to 21435 tokens, 20 to 9 browser calls, 90.536 to 64.134 seconds; completion 2 of 3 to 3 of 3">

| Same three tasks, same model | Native Hermes | Hermes + Borg |
|---|---:|---:|
| Completed tasks | 2/3 | **3/3** |
| Total model tokens | 46,527 | **21,435 (−53.9%)** |
| Browser calls | 20 | **9 (−55%)** |
| Model calls | 22 | **11 (−50%)** |
| Wall time | 90.536 s | **64.134 s (−29.2%)** |

Measured on three synthetic browser scenarios using one fixed Nemotron 3.5 Super model, identical per-task prompt/tool schema and call budget, real Chromium, and server-side action receipts. One trial per scenario in each arm. These are **observed fixture results, not universal savings or a security guarantee**. The baseline includes an unfinished task. [Method, per-task numbers and limitations](BENCHMARKS.md).

## 🚀 Quick start

Requires a compatible Hermes Agent installation (manifest: >=0.23.5, <1.0; qualified on the native runtime identified in BENCHMARKS.md). Use the host's native installer:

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
        browser_workflows: false
        browser_snapshots: false
~~~

Start with audit; Auto-Observe is off by default. Keep native browser configuration and approvals intact. To turn off Auto-Observe, set it to false. To disable the whole plugin, run:

~~~sh
hermes plugins disable hermes-borg
~~~

Use a reviewed immutable commit with the installer's --ref option for reproducible deployments. New sessions use the updated plugin settings; follow Hermes' native reload instructions for an existing gateway. No core patch is required.

## 🧭 How it works

The native browser executor remains responsible for every requested navigation, click and read. Borg recognizes a small straight-line subset of native helper calls using Python AST analysis. When useful, it appends a bounded read-only observation after the original call (not a replay of the action). It can normalize invalid top-level awaits in recognized synchronous sequences without clicks; unknown or complex code is left alone. There is no model-facing tool-schema change and no plugin-issued inference request.

Automatically generated metadata omits URL paths, queries, fragments, titles and dialog text. Compact page observations use bounded visible text and controls, exclude hidden form values, and skip common account/login/payment routes, sensitive forms and nonordinary URLs. Explicit native reads keep their original meaning. An observation is not an authoritative action receipt; verify state after uncertain writes.

The optional guard scans bounded text, including JSON tool results, for known injection signals. It uses Hermes' native approval system, not a second permission system.

| Mode | Behavior |
|---|---|
| audit (default) | Log signal categories; no additional vetoes or approvals. |
| protect | After detected risk, allow classified reads, require native approval for other actions, and block opaque executors/delegation. |
| strict | Also treats observed external results or missing turn correlation as untrusted. More disruptive; evaluate first. |

Other options: scan_history, respect_explicit_read_only and the optional exact-name read_only_tools list. The legacy browser_workflows, browser_recovery and browser_snapshots modules are **experimental**, disabled through browser_workflows by default, and not recommended for routine use on the basis of current evidence.

## 🔐 Security and privacy

No plugin telemetry, credential store or external network client. The guard keeps bounded process-local signal state; optional experimental snapshot deltas keep bounded page text in memory. Native Hermes logging, browser access, provider calls, session storage and approvals still apply. Content returned by an explicitly requested read or a visible page may contain personal data. Route/form heuristics cannot identify all private content or all attacks.

**Not a sandbox, DLP product, semantic trust engine or security boundary.** Pattern matching misses novel/obfuscated attacks and can flag legitimate quoted text. Approval outcomes depend on the host's settings; unattended auto-approval is not protective. Use least privilege, sandboxing and account isolation separately. See [SECURITY.md](SECURITY.md).

## 🧪 Validate and contribute

~~~sh
python3 -B -m unittest discover -s tests -v
hermes plugins validate --json .
hermes plugins doctor --ci .
~~~

Native Chromium and gateway fixtures are in [tests/bench_agent_browser.py](tests/bench_agent_browser.py); they use synthetic loopback services and isolated Linux namespaces. See [BENCHMARKS.md](BENCHMARKS.md) for reproduction. Pull requests should demonstrate a measurable improvement against an equivalent Hermes baseline, retain negative results and avoid unnecessary dependencies, permissions and personal data.

Independent community project; not affiliated with Nous Research. Original implementation, Apache-2.0. No copied competitor code.
