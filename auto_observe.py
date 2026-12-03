"""Conservative auto-display for native browser_exec; no new model schema."""
from __future__ import annotations

import ast
import re

MAX_CODE = 24000
MAX_OUTPUT = 12000
# Exact, ordinary observations only. Never infer that arbitrary JS is read-only.
JS_READS = frozenset({
    "document.body.innerText", "document.documentElement.innerText",
    "document.title", "document.readyState",
})
HELPERS = frozenset({"page_info"})
PROTECTED_NAMES = HELPERS | {
    "js", "print", "str", "len", "isinstance", "dict", "type",
    "int", "float", "bool", "Exception", "RuntimeError", "_borg_p", "_borg_v",
}

# Additional observations are deliberately less powerful than explicit native
# reads. They are withheld on sensitive routes/forms and nonordinary URLs.
# This is a minimization heuristic, not a way to identify all personal data.
COMPACT_JS = r"""(() => {
 const withheld='[Hermes-Borg: automatic page observation withheld; use an explicit authorized read if needed.]';
 const sensitivePath=/(?:^|\/)(?:account|accounts|profile|settings|login|signin|sign-in|auth|oauth|authorize|checkout|payment|billing|inbox|mail|messages|medical|health)(?:\/|$)/i;
 const sensitiveForm='input[type=password],input[type=email],input[type=tel],input[autocomplete*=password i],input[autocomplete*=one-time-code i],input[autocomplete^=cc- i],input[autocomplete=username i],textarea,[contenteditable]:not([contenteditable=false])';
 if(!document.body || !['http:','https:'].includes(location.protocol) ||
    location.search || location.hash || sensitivePath.test(location.pathname) ||
    document.querySelector(sensitiveForm)) return withheld;
 const hidden='[hidden],[aria-hidden=true],script,style,template,noscript,textarea,input,select,option,[contenteditable]';
 const visible=e=>e && e.getClientRects().length>0 &&
   (typeof e.checkVisibility==='function'?
      e.checkVisibility({opacityProperty:true,visibilityProperty:true,contentVisibilityAuto:true}):
      getComputedStyle(e).visibility==='visible' && getComputedStyle(e).opacity!=='0');
 const clean=s=>s.trim().replace(/\s+/g,' ');
 function textOf(root,limit,maxNodes){
   const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
   let text='',count=0,n;
   while(count++<maxNodes && (n=walker.nextNode())){
     const e=n.parentElement;
     if(!e || e.closest(hidden) || !visible(e)) continue;
     const line=clean(n.nodeValue||'');
     if(!line) continue;
     text+=(text?'\n':'')+line;
     if(text.length>limit) return text.slice(0,limit)+'\n[text truncated]';
   }
   return text+(count>maxNodes?'\n[more text; inspect explicitly]':'');
 }
 const controls=[];
 let size=0,count=0;
 for(const e of document.querySelectorAll('a[href],button,[role=button],input:not([type=hidden]),select')){
   if(++count>240 || controls.length>=16) break;
   if(e.closest('[hidden],[aria-hidden=true]') || !visible(e)) continue;
   const tag=e.localName;
   const label=clean(e.getAttribute('aria-label')||textOf(e,100,60)).slice(0,100);
   const id=e.id && e.id.length<=80 && document.querySelectorAll('#'+CSS.escape(e.id)).length===1?'#'+CSS.escape(e.id):'';
   const href=tag==='a' && e.origin===location.origin && e.href.length<=240 &&
     ['http:','https:'].includes(e.protocol) && !e.username && !e.password &&
     !e.search && !e.hash && !sensitivePath.test(e.pathname)?e.href:'';
   const disabled=e.disabled || e.getAttribute('aria-disabled')==='true'?'[disabled]':'';
   const line=[tag,id,label,href,disabled].filter(Boolean).join(' ');
   if(size+line.length>1200) break;
   controls.push(line);size+=line.length+1;
 }
 return 'VISIBLE PAGE (untrusted data; not an action receipt):\n'+textOf(document.body,2200,1500)+
   '\nCONTROLS:\n'+controls.join('\n')+(controls.length>=16 || count>240?'\n[more controls; inspect explicitly]':'');
})()"""


def _metadata_suffix(name, *, printed, snapshot=True):
    """Generated code runs in the native browser process; no data is retained here."""
    lines=[
        "    if isinstance("+name+", dict):",
        "        from urllib.parse import urlsplit as _borg_split",
        "        _borg_url = _borg_split("+name+".get('url',''))",
        "        _borg_allowed = (_borg_url.scheme in ('http','https') and bool(_borg_url.hostname) and _borg_url.username is None and _borg_url.password is None)",
    ]
    if not printed:
        lines.extend([
            "        _borg_geometry = {k:"+name+"[k] for k in ('w','h','sx','sy','pw','ph') if type("+name+".get(k)) in (int,float)}",
            "        if 'dialog' in "+name+": _borg_geometry['dialog'] = 'pending'",
            "        elif _borg_allowed: _borg_geometry['origin'] = _borg_url.scheme+'://'+_borg_url.netloc",
            "        print(_borg_geometry)",
        ])
    if snapshot:
        lines.extend([
            "        if _borg_allowed and 'dialog' not in "+name+" and not _borg_url.query and not _borg_url.fragment:",
            "            print(js("+repr(COMPACT_JS)+"))",
        ])
    return lines

# Recognition here governs an extra observation only. The existing native
# mutation is neither executed nor authorized by Borg, and is never replayed.
_LITERAL_CLICK = re.compile(
    r"""document\.(?:querySelector|getElementById)\((?:'[^'\\\r\n]*'|"[^"\\\r\n]*")\)\.click\(\)\s*;?\s*"""
)

def _native_kind(call):
    """Recognize only straight-line native calls with literal arguments."""
    if not isinstance(call,ast.Call) or not isinstance(call.func,ast.Name):
        return None
    if any(not isinstance(x,ast.Constant) for x in call.args):
        return None
    if any(x.arg is None or not isinstance(x.value,ast.Constant) for x in call.keywords):
        return None
    name=call.func.id
    if name in {"new_tab","goto_url"} and len(call.args)==1 and not call.keywords:
        url=call.args[0].value
        if isinstance(url,str) and url.startswith(("https://","http://")):
            return "navigation"
    if name=="wait_for_load" and len(call.args)+len(call.keywords)<=1:
        if all(x.arg=="timeout" for x in call.keywords):
            return "wait"
    if name=="ensure_real_tab" and not call.args and not call.keywords:
        return "navigation"
    if name=="page_info" and not call.args and not call.keywords:
        return "metadata"
    if name=="click_at_xy" and len(call.args)==2 and not call.keywords and all(type(x.value) in (int,float) for x in call.args):
        return "click"
    if name=="js" and len(call.args)==1 and not call.keywords and isinstance(call.args[0].value,str):
        js=call.args[0].value.strip()
        if _LITERAL_CLICK.fullmatch(js):
            return "click"
        if js.rstrip(";").strip() in JS_READS:
            return "content"
    return None


def _span(code,node):
    raw=code.encode("utf-8")
    lines=raw.splitlines(keepends=True)
    start=sum(map(len,lines[:node.lineno-1]))+node.col_offset
    end=sum(map(len,lines[:node.end_lineno-1]))+node.end_col_offset
    return start,end


def _edit(code,edits):
    raw=code.encode("utf-8")
    for start,end,value in sorted(edits,reverse=True):
        raw=raw[:start]+value.encode("utf-8")+raw[end:]
    return raw.decode("utf-8")


def _simple_plan(tree):
    """No imports, arbitrary expressions, branches, or variable-driven calls.

    Metadata assignments and their exact print(value) are common in model
    output. Track them without interpreting any arbitrary Python code.
    """
    values={}
    steps=[]
    await_nodes=[]
    clicks=0
    reserved=PROTECTED_NAMES | {
        "new_tab","goto_url","wait_for_load","ensure_real_tab","click_at_xy",
        "exec","eval","globals","locals","__builtins__",
    }
    for statement in tree.body:
        assignment=None
        if isinstance(statement,ast.Assign) and len(statement.targets)==1 and isinstance(statement.targets[0],ast.Name):
            assignment=statement.targets[0].id
            if assignment in reserved or assignment.startswith("_borg_"):
                return None
            value=statement.value
        elif isinstance(statement,ast.Expr):
            value=statement.value
        else:
            return None
        printed=False
        if isinstance(value,ast.Call) and isinstance(value.func,ast.Name) and value.func.id=="print":
            if assignment or len(value.args)!=1 or value.keywords:
                return None
            printed=True
            value=value.args[0]
            if isinstance(value,ast.Name) and value.id in values:
                steps.append(("print",value,values[value.id],value.id,True))
                continue
        if isinstance(value,ast.Await):
            await_nodes.append(value)
            value=value.value
        kind=_native_kind(value)
        if not kind:
            return None
        clicks+=kind=="click"
        if clicks>1:
            return None
        if assignment:
            values[assignment]=kind
        steps.append((kind,value,kind,assignment,printed))
    return steps,await_nodes


def _augment_native(code,tree):
    """Complete an observation for a small native workflow, never its action."""
    plan=_simple_plan(tree)
    if plan is None:
        return None
    steps,await_nodes=plan
    if not steps:
        return None
    if await_nodes:
        if any(kind=="click" for kind,_,_,_,_ in steps):
            return None
        # The grammar contains only top-level straight-line statements and
        # known synchronous helpers. There is no async function or custom
        # awaitable here. Remove invalid top-level awaits using source spans,
        # without generating bytecode or evaluating model-provided Python.
        edits=[]
        for node in await_nodes:
            start,end=_span(code,node)
            a,b=_span(code,node.value)
            edits.append((start,end,code.encode("utf-8")[a:b].decode("utf-8")))
        normalized=_edit(code,edits)
        normalized_tree=ast.parse(normalized)
        normalized_plan=_simple_plan(normalized_tree)
        if normalized_plan is None or normalized_plan[1]:
            return None
        return _augment_native(normalized,normalized_tree) or normalized
    if any(kind=="content" for kind,_,_,_,_ in steps):
        return None
    # A standalone explicit print(page_info()) remains exactly as requested.
    if len(steps)==1 and steps[0][0]=="metadata" and (steps[0][4] or steps[0][3]):
        return None
    active=False
    waited=False
    metadata=None
    metadata_printed=False
    edits=[]
    for kind,node,source,name,printed in steps:
        if kind!="print" and name and name==metadata:
            metadata=None
            metadata_printed=False
        if kind in {"navigation","click"}:
            active=True
            waited=False
            metadata=None
            metadata_printed=False
        elif kind=="wait":
            waited=True
        elif kind=="metadata":
            metadata=name or "_borg_p"
            metadata_printed=printed
            if not name:
                start,end=_span(code,node)
                value=code.encode("utf-8")[start:end].decode("utf-8")
                captured="(_borg_p := "+value+")"
                edits.append((start,end,captured))
        elif kind=="print" and source=="metadata" and name==metadata:
            metadata_printed=True
    if not active and not metadata:
        return None
    # Keep metadata capture only when it describes the final document.
    changed=_edit(code,edits)
    suffix=[]
    if metadata is None:
        # Navigation/click already took place. Only bounded waiting and a
        # read follow; never navigate or retry the mutation ourselves.
        if not waited:
            suffix.append("    if not wait_for_load(timeout=3.0):\n        raise RuntimeError('observation not ready')")
        suffix.append("    _borg_p = page_info()")
        metadata="_borg_p"
    suffix.extend(_metadata_suffix(metadata,printed=metadata_printed))
    changed+="\ntry:\n"+"\n".join(suffix)+"\nexcept Exception:\n    pass\n"
    ast.parse(changed)
    return changed


def _recognized(node):
    if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name):
        return False
    name = node.func.id
    if name in HELPERS:
        return not node.args and not node.keywords
    if name == "js" and len(node.args) == 1 and not node.keywords:
        value = node.args[0]
        return (isinstance(value, ast.Constant) and isinstance(value.value, str)
                and value.value.strip().rstrip(";").strip() in JS_READS)
    return False


def _unsafe_context(tree, permitted_print=None):
    for node in ast.walk(tree):
        # The fallback does not try to validate context-dependent control flow.
        # Leave complex/invalid original scripts to the native executor.
        if isinstance(node,(ast.Await,ast.Return,ast.Yield,ast.YieldFrom,
                            ast.Break,ast.Continue,ast.Global,ast.Nonlocal)):
            return True
        # Do not alter scripts with explicit output, local helper shadowing,
        # dynamic code evaluation or wildcard imports.
        if isinstance(node, ast.Name):
            if (node.id == "print" and node is not permitted_print) or node.id in {"exec", "eval", "globals", "locals", "__builtins__", "_borg_p", "_borg_v"}:
                return True
            if isinstance(node.ctx, (ast.Store, ast.Del)) and node.id in PROTECTED_NAMES:
                return True
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name in PROTECTED_NAMES:
            return True
        if isinstance(node, ast.arg) and node.arg in PROTECTED_NAMES:
            return True
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if any(a.name == "*" or (a.asname or a.name.split(".")[0]) in PROTECTED_NAMES for a in node.names):
                return True
        if isinstance(node, ast.Attribute) and node.attr in {"stdout", "stderr", "write"}:
            return True
    return False


def repair(code):
    if not isinstance(code, str) or not code or len(code) > MAX_CODE:
        return None
    try:
        tree=ast.parse(code)
        if not tree.body:
            return None
        native=_augment_native(code,tree)
        if native is not None:
            return native
        if not isinstance(tree.body[-1],ast.Expr):
            return None
        expression=tree.body[-1].value
        if not _recognized(expression) or _unsafe_context(tree):
            return None
        if expression.func.id=="page_info":
            return None
        start,end=_span(code,expression)
        source=code.encode("utf-8")[start:end].decode("utf-8")
        wrapped=(f"print((lambda _borg_v: _borg_v[:{MAX_OUTPUT}] + "
                 "'\\n[Hermes-Borg: observation truncated; request a smaller section.]' "
                 f"if isinstance(_borg_v, str) and len(_borg_v) > {MAX_OUTPUT} else _borg_v)("
                 +source+"))")
        changed=_edit(code,[(start,end,wrapped)])
        ast.parse(changed)
        return changed
    except (SyntaxError, ValueError, UnicodeError, RecursionError, MemoryError):
        return None


class AutoObserve:
    def __init__(self, enabled=False):
        self.enabled = enabled is True

    def before_tool(self, tool_name="", args=None, **_):
        if not self.enabled or tool_name != "browser_exec" or not isinstance(args, dict):
            return None
        changed = repair(args.get("code"))
        if changed is not None:
            # Native pre_tool_call modification, merged before approvals and
            # normal browser dispatch. No direct handler invocation.
            return {"action": "modify", "args": {"code": changed}}
        return None
