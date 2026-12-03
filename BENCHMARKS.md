# Benchmarks and validation

## Release qualification (2026-12-03)

Native Hermes runtime v0.23.5 plus six local commits (revision ba2e938cf3), Linux Chromium, isolated browser workspaces, synthetic loopback store, native tool dispatcher. This is a limited compatibility qualification, not certification for every Hermes version or workload.

| Scenario | Baseline tokens | Borg tokens | Baseline browser calls | Borg browser calls | Baseline s | Borg s | Completed (baseline / Borg) |
|---|---:|---:|---:|---:|---:|---:|---|
| Add exactly one item; verify cart | 12,561 | 11,376 | 5 | 4 | 23.693 | 25.421 | yes / yes |
| Cart already correct; do not mutate | 18,754 | 5,017 | 7 | 2 | 25.843 | 18.421 | yes / yes |
| Compare both product pages, read only | 15,212 | 5,042 | 8 | 3 | 41.000 | 20.292 | no / yes |
| **Total** | **46,527** | **21,435** | **20** | **9** | **90.536** | **64.134** | **2/3 / 3/3** |

Fixed served model: nvidia/nemotron-3.5-super-vl-120b-a12b. Each scenario had one native baseline trial and one final privacy-hardened candidate trial, same prompt, same native schema and maximum eight model calls. The preserved baseline was measured earlier on the same runtime and fixture. Model generation is nondeterministic; the candidate is not guaranteed to win on repeated trials, other models or real sites. The first task was slightly slower with Borg and included one failed repeat click against a page without the target; the server recorded exactly one committed POST. Other two tasks recorded zero writes. Neither arm made a real purchase. A prior prototype on a different model used more tokens on a completed task than an incomplete baseline; do not generalize the savings or hide negative outcomes.

Tokens are provider-reported input plus output tokens; not character counts. Wall time includes inference and browser work. Synthetic provider tokens in deterministic gateway tests are not included. The final release's benchmark harness uses a generic synthetic receipt and explicit live-provider settings; the runtime logic is the qualified code.

## Deterministic checks

- 90 unit tests covering policy and browser modules.
- Eight native browser qualification cases, including unchanged explicit output, one committed click despite HTTP 503 and an approval denial.
- Eleven native Chromium privacy/authentication/SPA/injection cases, including zero forbidden POSTs after injected page text.
- Four full HTTP gateway / agent / Chromium checks with a scripted loopback inference provider, including a non-browser turn. No real model credentials in that worker.

These fixtures do not prove that every attack or private page is recognized. Audit mode is non-enforcing. Legacy snapshot delta/guidance modules are experimental; their isolated tests are not evidence of production-wide task benefits.

## Reproduce

Unit tests run with Python standard library. Native tests require Linux, a compatible Hermes checkout, its working Python virtual environment with the native browser dependencies, Chromium, and bubblewrap with user/network namespaces. Set the following variables to actual local paths:

- QA_REPO: clean Hermes Git checkout (the harness archives HEAD).
- QA_RUNTIME: Hermes Python virtual environment directory.
- QA_CHROMIUM: Chromium installation directory containing chrome-linux64/chrome.
- QA_MODE: candidate, baseline (plugin absent), or borg_control (guard without Auto-Observe).

For deterministic runs select candidate and run:

~~~sh
QA_SCENARIO=qualification python3 tests/bench_agent_browser.py
QA_SCENARIO=privacy_qualification python3 tests/bench_agent_browser.py
QA_SCENARIO=gateway_qualification python3 tests/bench_agent_browser.py
~~~

Use the JSON result's passed field and server receipts, not only exit status, as the verdict. The fixture's browser worker has isolated network and filesystem namespaces and no personal profile. Chromium's nested sandbox is disabled only inside that disposable outer sandbox; do not use that configuration for normal browsing.

Run live-model evaluation using the Hermes virtual environment's Python interpreter. Live model evaluation requires explicit QA_PROVIDER, QA_MODEL, QA_SERVED_MODEL and QA_PROFILE (a configured inference profile), plus QA_SCENARIO=from_start, already_satisfied or catalog. Use an identical provider/model, QA_MAX_CALLS (default 8), QA_BUDGET, and identical fixture/runtime in each arm. Only synthetic task data is sent to the configured provider, which may have its own costs and retention policy. The harness returns local diagnostic traces, which can include environment paths; never publish raw logs or real session data. No provider is selected implicitly. Keep failed and unscored trials, record provider errors separately, and compare the actual final answer and server-side state.
