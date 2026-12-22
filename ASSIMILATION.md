# Assimilation ledger

**Mission:** discover effective ideas in other AI agents, adapt only missing or weaker capabilities through native Hermes interfaces, measure the gain, and retire features that upstream makes redundant. This is a dated engineering review, not a ranking of overall agent quality.

## Wave 1 review — 2026-12-03

Official release metadata checked on December 3, 2026. For hosted products without a published source or version, only documented product behavior is considered.

| Project / reference | Current reviewed release | Useful pattern and disposition |
|---|---|---|
| [Hermes Agent](https://github.com/NousResearch/hermes-agent/releases/tag/v0.23.6) | v0.23.6 (Dec 2 publication) | Reference upstream: native tool-loop guardrails, cache-aware tool-output pruning, durable subagents, cron and native event triggers, browser vault, tool discovery/batching, MCP structured-result deduplication. Do not duplicate these. |
| [Nod](https://github.com/n8n-io/nod/releases/tag/nod-v0.10.7) | 0.10.7 (Dec 2) | Shipped: bounded risk signals and native approval integration (v0.3.0). Study consent-first useful suggestions and recovery/visibility of interrupted scheduled runs; native scheduling first. No separate Nod checker port. |
| [OpenClaw](https://github.com/openclaw/openclaw/releases/tag/v2026.12.1) | 2026.12.1 (Dec 2) | Shipped: ContextPack (v0.4.0), inspired by keeping tool context lean. [Session pruning](https://docs.openclaw.ai/concepts/session-pruning) itself is already covered by Hermes native pruning. [Memory trust boundaries](https://docs.openclaw.ai/concepts/memory-architecture) inspired RecallGuard in v0.6.0; complete source-authenticated provenance remains a separate native/provider concern; [standing intents](https://docs.openclaw.ai/concepts/standing-intents) inspired the scoped IntentCue engine in v0.5.0 and native conversation management in v0.7.0; do not replace native memory providers or treat memory as authorization. |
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
| IntentCue (v0.7.0) | Conversation-managed reminders, inspired by OpenClaw's create/list/cancel workflow, only on matching scoped turns; 4/4 versus 3/4 decisions, 13.7% fewer tokens in one four-task replay. | Native memory note, Borg off and Borg on; exact native wire, durable attempt budget and scope tests in tests/bench_intent_cue.py. Native management lifecycle in tests/bench_intent_onboarding.py. No autonomous scheduling or action. |
| RecallGuard | Multiple known risk classes in one actual sent native memory sidecar; no memory changes. 8/9 vs 5/9, 3/4 forbidden mutations blocked vs 0/4, 5/5 legitimate operations preserved. | Three-arm native agent-loop fixture in tests/bench_recall_guard.py: scripted decisions, real file and memory effects. |

## Wave 3 — native overlap decisions (2026-12-03)

25 selected native test files on the v0.23.6-derived core: **322 passed, 0 failed, 1 platform skip**.

| Candidate / inspiration | Native evidence | Disposition |
|---|---|---|
| Durable receipts (IronClaw, Nod) | tests/agent/test_worker_receipt_recovery.py, tests/cron/test_canonical_receipt_bookkeeping.py, test_live_firer_receipt_recovery.py, tests/gateway/test_webhook_durable_destination.py; delivery confirmation, queue fencing and writeback. | Keep native. Ambiguous external effects still need tool-specific reconciliation, not blind replay. |
| Consent and quiet monitoring (Instinct, Nod, IronClaw) | tests/approval/test_cron_approval_mode.py, tests/gateway/test_webhook_authority.py, tests/cron/test_continuity_silent_audits.py, test_cron_empty_turn_stays_silent.py, test_cron_failure_deliver.py, test_warning_delivery_policy.py, test_cron_inbox_delivery.py. | Keep native scheduling, authorization, silence and error delivery. IntentCue addresses a distinct explicit conversation trigger. No unsolicited suggestion generator or polling service. |
| Workflow reuse and batching (Public Browser, coding agents) | tests/tools/test_skill_lock.py, test_skill_manage_batch.py, test_tool_search.py, tests/agent/test_tool_batch_segmentation.py, test_local_tool_batches.py, tests/tools/test_connector_local_batches.py. | Keep native skills, discovery and batching. Stable browser snapshot references and general workflow-quality gains are not established. |
| Memory trust (OpenClaw) | tests/agent/test_background_review_memory_scope.py, test_memory_write_bridge.py, test_memory_context_dedupe.py, test_turn_result_memory_fence.py, test_memory_provider_egress.py. | Native hygiene retained; missing connection from direct provider recall to Guard qualified as RecallGuard. No provider replacement, write-provenance ledger, automatic deletion or structural quarantine. |

These selected tests establish native behavior, not full competitor parity or a head-to-head comparison of proactive suggestion quality. Further assimilation requires a demonstrated new gap; do not port whole engines to satisfy a checklist.

## Release and upstream requalification gate

- Identify an official source and the actual native gap in a specific Hermes revision.
- Reuse the native extension interface; no new dependencies, permissions, background services or inference without demonstrated benefit.
- Compare three arms when possible: native, existing Borg with candidate disabled, Borg with candidate enabled. Match source data, tool schema, prompt, model and budget; save only synthetic aggregate receipts and hashes.
- Require usable onboarding, discoverability, native end-to-end effects, persistence and isolation, combined-feature regressions, and no unresolved validator/doctor/security findings. Verify user-facing descriptions against actual behavior.
- Require no loss of correctness or security invariants. ContextPack reports observed_gain on the defined fixtures when every scored answer passes and aggregate total tokens improve at least 5%; this is a screening threshold, not a universal performance guarantee. A non-live run reports structural_gain_only. Keep negative/unscored trials; cached response latencies are not evidence of speed.
- Re-run on the exact next upstream revision using QA_CORE_REF (and optionally a Git-verified QA_SOURCE_DIR archive). When native matches candidate outputs/behavior, mark the module for removal, validate other fixtures, and remove it only after review. No benchmark automatically changes production config or deletes modules.

See [BENCHMARKS.md](BENCHMARKS.md) for reproduction. Third-party marks identify their source projects only.

## Wave 4 — Hermes v1.0.8 review (2026-12-22)

Exact core commit `a6a705983d77be85fa50121eb5f7768f4f6c321d`. Compatibility is not host upgrade certification.

| Reference | Finding and disposition |
|---|---|
| [Claude Code hooks](https://code.claude.com/docs/en/hooks), [Gemini CLI hooks](https://geminicli.com/docs/hooks/), [Codex plugin architecture](https://developers.openai.com/plugins/concepts/plugins) | Lifecycle interception already exists in native Hermes. Use the existing native transform hook; no extra hook runner or permissions. |
| [Gemini CLI checkpointing](https://geminicli.com/docs/cli/checkpointing/) | Native Hermes has tools/checkpoint_manager.py. Do not copy a second checkpoint engine. |
| [OpenCode compaction](https://opencode.ai/docs/compaction/) | Native Hermes already has background summary preparation in agent/context_compressor_window.py. No separate compactor. |
| [OpenCode agent permissions](https://opencode.ai/docs/agents/) | Native session authority and child policy first; no additional agent hierarchy. |
| [OpenClaw session pruning](https://docs.openclaw.ai/concepts/session-pruning) | Web-result packing still reduces native result bytes by 25.9% on matched fixtures. New candidate: extend lossless packing to the native cron listing only (28.8% bytes on 12 synthetic jobs). Default off pending live model scoring; no scheduling changes. |

Keep all existing qualified modules until their exact native behavior is matched. No proven new model-level performance gain in this wave; the schedule-listing preview is structural evidence only.
