# Assimilation ledger

**Mission:** discover effective ideas in other AI agents, adapt only missing or weaker capabilities through native Hermes interfaces, measure the gain, and retire features that upstream makes redundant. This is a dated engineering review, not a ranking of overall agent quality.

## Wave 1 review — 2026-12-03

Official release metadata checked on December 3, 2026. For hosted products without a published source or version, only documented product behavior is considered.

| Project / reference | Current reviewed release | Useful pattern and disposition |
|---|---|---|
| [Hermes Agent](https://github.com/NousResearch/hermes-agent/releases/tag/v0.23.6) | v0.23.6 (Dec 2 publication) | Reference upstream: native tool-loop guardrails, cache-aware tool-output pruning, durable subagents, cron and native event triggers, browser vault, tool discovery/batching, MCP structured-result deduplication. Do not duplicate these. |
| [Nod](https://github.com/n8n-io/nod/releases/tag/nod-v0.10.7) | 0.10.7 (Dec 2) | Shipped: bounded risk signals and native approval integration (v0.3.0). Study consent-first useful suggestions and recovery/visibility of interrupted scheduled runs; native scheduling first. No separate Nod checker port. |
| [OpenClaw](https://github.com/openclaw/openclaw/releases/tag/v2026.12.1) | 2026.12.1 (Dec 2) | Shipped: ContextPack (v0.4.0), inspired by keeping tool context lean. [Session pruning](https://docs.openclaw.ai/concepts/session-pruning) itself is already covered by Hermes native pruning. [Memory provenance and action-sensitive recall](https://docs.openclaw.ai/concepts/memory) remain research; [standing intents](https://docs.openclaw.ai/concepts/standing-intents) inspired the scoped IntentCue preview in v0.5.0; do not replace native memory providers or treat memory as authorization. |
| [IronClaw](https://github.com/nearai/ironclaw/releases/tag/ironclaw-v1.4.1) | 1.4.1 (Sep 29) | Durable outcomes and actionable notifications (introduced in 1.4.0), scoped credentials, sandboxing. Compare native run/session authority and notification capabilities first. A Python hook cannot reproduce OS/WASM isolation; no sandbox or credential-store feature claimed. |
| [Instinct](https://instinct.com/) | Hosted product; no public version or inspectable implementation verified | Natural personal assistance and follow-up UX. Study useful, permission-scoped proactive suggestions and trusted collaboration using existing native event/scheduling/peer tools. No independent scheduler, polling service or automatic access expansion. |
| [agent-browser](https://github.com/vercel-labs/agent-browser/releases/tag/v0.45.0) | 0.45.0 (Nov 25) | Shipped: compact browser observations (v0.3.0). Stable snapshot-scoped element references remain unqualified. |
| [Playwright MCP](https://github.com/microsoft/playwright-mcp/releases/tag/v0.0.86) | 0.0.86 (Nov 18) | Shipped: useful post-interaction state via native browser executor (v0.3.0). No second browser engine. |
| [Public Browser](https://github.com/Silbercue/public-browser/releases/tag/v3.0.0) | 3.0.0 (Sep 24) | Study multi-step execution; Hermes already has programmatic batching. Do not add a competing execution service. |
| [Codex](https://github.com/openai/codex/releases/tag/rust-v0.173.0), [Claude Code](https://github.com/anthropics/claude-code/releases/tag/v2.1.335), [Gemini CLI](https://github.com/google-gemini/gemini-cli/releases/tag/v0.72.0) | 0.173.0 / 2.1.335 / 0.72.0 (Dec 2–3) | Release watchlist for coding workflows and skills/hooks. No distinct capability gap or measured Borg adaptation established in this wave. |

## Qualified adaptations

| Feature | Benefit and evidence | Ablation / removal test |
|---|---|---|
| Guard | Known injection signals; optional native approval/veto. Bounded defense in depth, not a trust oracle. | Native synthetic injection, approved normal reads and operations; run with plugin absent and with appropriate protection mode. |
| Auto-Observe | Fewer browser/model turns on the three measured synthetic tasks. | Native baseline, guard-only control, candidate. Browser fixtures and live-model tasks in tests/bench_agent_browser.py. |
| ContextPack | Exact decoded JSON, scalar lexemes, key order and strings retained; 25.9% fewer fixture result bytes and 9.7% fewer total model tokens on v0.23.6. | Native, Borg without feature, Borg with feature in tests/bench_contextpack.py. If all supported fixture outputs become byte-identical to native, report redundancy_candidate. |
| IntentCue (opt-in preview) | Explicitly configured reminders only on matching scoped turns; 4/4 versus 3/4 decisions, 13.7% fewer tokens in one four-task replay. | Native memory note, Borg off and Borg on; exact native wire, durable attempt budget and scope tests in tests/bench_intent_cue.py. No autonomous scheduling or action. |

## Next candidates, not shipped

1. **Memory provenance and action boundaries (OpenClaw):** compare native memory-provider retention/recall, approval context and pre-compaction contracts. Test useful recall, poisoned external instructions and legitimate user-directed memory writes in isolation. Never replace or silently discard user memory.
2. **Consent-first proactivity (Instinct, Nod):** compare existing cron, webhooks, native scheduling and event-conditioned actions. Measure useful notifications, false interruptions, missed deadlines and added inference. No new polling loop.
3. **Action receipts and recovery (IronClaw, Nod):** compare durable native run/session and delivery receipts, including ambiguous errors. Verify exactly-once synthetic side effects, no extra approvals bypassed, and no notification duplication. Prior browser recovery/delta experiments remain disabled because their benefits were mixed.
4. **Workflow reuse and batching (Public Browser and coding agents):** prefer native skills/tool search and batch execution, benchmark only a demonstrated missing capability.

## Release and upstream requalification gate

- Identify an official source and the actual native gap in a specific Hermes revision.
- Reuse the native extension interface; no new dependencies, permissions, background services or inference without demonstrated benefit.
- Compare three arms when possible: native, existing Borg with candidate disabled, Borg with candidate enabled. Match source data, tool schema, prompt, model and budget; save only synthetic aggregate receipts and hashes.
- Require no loss of correctness or security invariants. ContextPack reports observed_gain on the defined fixtures when every scored answer passes and aggregate total tokens improve at least 5%; this is a screening threshold, not a universal performance guarantee. A non-live run reports structural_gain_only. Keep negative/unscored trials; cached response latencies are not evidence of speed.
- Re-run on the exact next upstream revision using QA_CORE_REF (and optionally a Git-verified QA_SOURCE_DIR archive). When native matches candidate outputs/behavior, mark the module for removal, validate other fixtures, and remove it only after review. No benchmark automatically changes production config or deletes modules.

See [BENCHMARKS.md](BENCHMARKS.md) for reproduction. Third-party marks identify their source projects only.
