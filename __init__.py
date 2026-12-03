"""Native Hermes plugin entry point; no external dependencies."""
from .policy import Guard, Policy
from .browser_flow import BrowserFlow
from .auto_observe import AutoObserve
from .contextpack import ContextPack


def register(ctx):
    """Use the host's public lifecycle and plugin-relative settings APIs."""
    policy = Policy.from_settings(ctx.get_config)
    guard = Guard(policy)
    ctx.register_hook("pre_llm_call", guard.begin_turn)
    ctx.register_hook("post_tool_call", guard.observe_result)
    ctx.register_hook("pre_tool_call", guard.before_tool)
    ctx.register_hook("on_session_end", guard.end_session)
    if ctx.get_config("scan_recalled_memory", True) is True:
        ctx.register_hook("pre_api_request", guard.observe_recall)

    browser_enabled = ctx.get_config("browser_workflows", False) is True
    flow = BrowserFlow(
        snapshots=browser_enabled and ctx.get_config("browser_snapshots", False) is True,
        recovery=browser_enabled and ctx.get_config("browser_recovery", True) is True,
        guidance=browser_enabled,
    )
    ctx.register_hook("transform_tool_result", flow.transform)
    ctx.register_hook("on_session_end", flow.end_session)

    if ctx.get_config("browser_auto_observe", False) is True:
        ctx.register_hook("pre_tool_call", AutoObserve(True).before_tool)

    if ctx.get_config("compact_web_results", True) is True:
        ctx.register_hook("transform_tool_result", ContextPack(True).transform)

    if ctx.get_config("intent_cues_enabled", False) is True:
        from .intent_cue import IntentCue, parse_rules, LOG
        try:
            rules = parse_rules(ctx.get_config("intent_cues", []))
        except ValueError:
            LOG.warning("IntentCue disabled: invalid operator configuration")
            return
        if rules:
            redact = getattr(ctx, "redact_text", None)
            if not callable(redact) or any(redact(r.reminder, force=True) != r.reminder for r in rules):
                LOG.warning("IntentCue disabled: native redaction unavailable or sensitive reminder text")
                return
            from plugins.plugin_storage import plugin_data_dir
            cue = IntentCue(rules, lambda: plugin_data_dir("hermes-borg") / "intent-cue.sqlite3")
            ctx.register_hook("pre_llm_call", cue.before_turn)
            ctx.register_middleware("llm_request", cue.rewrite)
