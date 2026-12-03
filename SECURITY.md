# Security policy

Hermes-Borg is a community-maintained defense-in-depth plugin, not a security boundary. Use the latest reviewed release compatible with your Hermes runtime.

Please use GitHub's private vulnerability reporting on this repository when available. Do not post credentials, private URLs, real browser profiles, conversation logs, or personal data in issues. A minimal synthetic fixture, affected version, native Hermes version, expected behavior and observed result are sufficient.

The plugin does not grant authorization. Audit mode only reports detected signal categories; protect and strict use the native approval gate. Pattern-based detection can miss attacks or flag benign material. The optional browser observation module can expose visible page content to the existing model, and sensitive-page heuristics are incomplete. Keep host sandboxing, explicit permissions, safe approval settings and account isolation. No separate telemetry, model API, or credential store is added.

IntentCue is a default-off preview for operator-configured advisory reminders. It is not an authorization or confidentiality boundary. Exact session/sender/platform matching limits injection; it does not prove that a conversation is private. No reminder is sent or executed independently. Configure no secrets; registration rejects text flagged by native redaction, but no redactor detects every secret. Native provider/logging policy and assistant answer persistence still apply. The SQLite attempt ledger stores hashed identifiers and timestamps, not raw reminder text, and is bounded; a reservation does not establish delivery. A model can still repeat a prior reminder or ignore advice. Removing a rule and reloading stops further injection, not historic answers.
