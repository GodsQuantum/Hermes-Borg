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
