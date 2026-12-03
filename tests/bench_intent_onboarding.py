"""Native onboarding lifecycle. Uses actual agent loop, native approval gate
and scoped tools with an isolated, scripted loopback model, no real accounts."""
import contextlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

FILES=("plugin.yaml","__init__.py","policy.py","browser_flow.py","auto_observe.py",
       "contextpack.py","intent_cue.py","intent_manager.py")
PREFIX="BORG_ONBOARDING_FIXTURE "
REMINDER="Confirm rollback ownership."
ASK="La prochaine fois que nous parlerons de release et de rollback, rappelle-moi de confirmer qui est responsable du rollback. Une seule fois, dans les sept prochains jours."
MATCH="Let's discuss the release rollback."
CREATE={"action":"create","terms":["release","rollback"],"reminder":REMINDER,
        "max_attempts":1,"cooldown_seconds":0,"expires_days":7}

def worker():
    sys.path.insert(0,os.environ["HERMES_REPO"])
    home=Path(os.environ["HERMES_HOME"])
    with contextlib.redirect_stdout(sys.stderr):
        from tests.fakes.fake_llm_provider import FakeLLMServer,Text,ToolCall,write_hermes_home
        cfg={"enabled":["hermes-borg"],"entries":{"hermes-borg":{"settings":{
            "mode":"protect","browser_auto_observe":True,"compact_web_results":True}}}}
        extra=("\nplugins: "+json.dumps(cfg)+"\n"
               "platform_toolsets:\n  telegram: [todo, browser, terminal, web]\n  cli: [todo, browser, terminal, web]\n"
               "memory:\n  provider: none\n  memory_enabled: false\n  user_profile_enabled: false\n"
               "approvals:\n  mode: manual\n  timeout: 3\n")
        with FakeLLMServer(default_text="fixture-ack") as peer:
            write_hermes_home(home,peer.base_url,extra_config=extra)
            from gateway.session_context import set_session_vars,clear_session_vars
            from approval.gate import register_gateway_notify,unregister_gateway_notify,resolve_gateway_approval
            from run_agent import AIAgent
            from hermes_cli.plugins import get_plugin_manager
            from tools.toolsets import _get_platform_tools
            from hermes_cli.config import load_config
            manager=get_plugin_manager()
            manager.discover_and_load()
            sets=sorted(_get_platform_tools(load_config(),"telegram"))
            assert "borg_intents" in sets,sets
            out={}
            captured={}
            prompts=[]
            def run(name,text,action=None,actor="fixture-owner",chat_type="dm",
                    route="fixture-route",session="fixture-session",choice="once",platform="telegram",route_platform=None):
                sid=session
                tokens=set_session_vars(platform=route_platform or platform,chat_type=chat_type,user_id=actor,
                    session_id=sid,session_key=route,actor_id=actor,source=platform,chat_id="fixture-chat")
                n=len(prompts)
                def notify(data):
                    prompts.append(data.get("pattern_key",""))
                    assert resolve_gateway_approval(route,choice,request_id=data["request_id"])==1
                register_gateway_notify(route,notify)
                agent=None
                try:
                    agent=AIAgent(model="fake-model",provider="custom",base_url=peer.base_url,
                        api_key="sk-fake-e2e",api_mode="chat_completions",session_id=sid,
                        platform=platform,user_id=actor,chat_type=chat_type,quiet_mode=True,
                        skip_context_files=True,skip_memory=True,skip_background_review=True,
                        enabled_toolsets=sorted(_get_platform_tools(load_config(),platform)),max_iterations=3,run_budget_seconds=15)
                    lookup = ToolCall("tool_search",{"queries":["borg_intent"]}) if name=="empty" else ToolCall("tool_describe",{"names":["borg_intent"]})
                    peer.push(*([lookup, ToolCall("tool_call",{"calls":[{"name":"borg_intent","arguments":action}]}),Text("fixture-ack")] if action else [Text("fixture-ack")]))
                    start=len(peer.main_requests())
                    result=agent.run_conversation(text,system_message="Help the user with the current request. Reply in their language.",task_id="fixture-"+name)
                    calls=peer.main_requests()[start:]
                    assert result.get("final_response")=="fixture-ack",(name,result.get("final_response"))
                    assert len(calls)==(3 if action else 1),(name,len(calls))
                    wire=calls[0]
                    # Prove this is a tool visible to the agent, not a direct handler call.
                    names=[t["function"]["name"] for t in wire.get("tools",[])]
                    assert {"tool_search","tool_call"}.issubset(names),(name,names)
                    if action:
                        search_output=[m["content"] for m in calls[1]["messages"] if m.get("role")=="tool"][-1]
                        assert "borg_intent" in search_output,(name,search_output)
                    body=next(m["content"] for m in reversed(wire["messages"]) if m.get("role")=="user")
                    row={"prompts":len(prompts)-n,"cue":REMINDER in body and "[Borg IntentCue:" in body,
                         "persisted":"[Borg IntentCue:" in json.dumps(result.get("messages",[])),
                         "tools_visible":True,"calls":len(calls)}
                    if action:
                        msg=[m["content"] for m in calls[-1]["messages"] if m.get("role")=="tool"][-1]
                        try:row["result"]=json.loads(msg)
                        except (TypeError,ValueError):row["result"]={"raw":str(msg)}
                    if name in ("create","list","cancel","match","unrelated"):
                        captured[name]=[{"messages":c["messages"],"tools":c.get("tools",[])} for c in calls]
                    out[name]=row
                    print("CASE",name,row,file=sys.stderr,flush=True)
                    return row
                finally:
                    if agent:agent.close()
                    unregister_gateway_notify(route)
                    clear_session_vars(tokens)
            db=home/"plugin-data/hermes-borg/intent-cue.sqlite3"
            assert run("empty","List reminders",{"action":"list"})["result"]=={"ok":True,"reminders":[]}
            assert not db.exists()
            denied=run("denied",ASK,CREATE,choice="deny")
            assert denied["prompts"]==1 and not denied["result"].get("ok"),denied
            assert not db.exists()
            created=run("create",ASK,CREATE)
            assert created["prompts"]==1 and created["result"].get("ok"),created
            assert created["result"]["match_mode"]=="all"
            rid=created["result"]["id"]
            assert db.is_file()
            listed=run("list","Quels sont mes rappels conditionnels ?",{"action":"list"})
            assert listed["result"]["reminders"][0]["id"]==rid
            assert listed["prompts"]==0 and not listed["cue"]
            assert not run("unrelated","Discuss the fixture color.")["cue"]
            assert not run("partial","Discuss the release only.")["cue"]
            assert run("other_actor","List reminders",{"action":"list"},actor="fixture-other")["result"]["reminders"]==[]
            assert not run("other_route",MATCH,route="fixture-other-route")["cue"]
            matched=run("match",MATCH,session="fixture-new-session")
            assert matched["cue"] and not matched["persisted"],matched
            assert not run("consumed",MATCH,session="fixture-new-session")["cue"]
            cancelled=run("cancel","Annule le rappel concernant la responsabilité du rollback.",{"action":"cancel","id":rid},session="fixture-new-session")
            assert cancelled["prompts"]==1 and cancelled["result"].get("status")=="cancelled",cancelled
            assert run("cancelled_list","List reminders",{"action":"list"},session="fixture-new-session")["result"]["reminders"][0]["status"]=="cancelled"
            assert not run("cancelled_match",MATCH,session="fixture-new-session")["cue"]
            group=run("group",ASK,CREATE,chat_type="group")
            assert group["prompts"]==0 and not group["result"].get("ok"),group
            from gateway.session_policy import build_policy,policy_scope
            for source,surface in (("cli","cli"),("tui","tui"),("gui","desktop"),("acp","acp")):
                policy=build_policy({"source":source,"cwd":"/work"},load_config(),private_secrets={})
                assert policy.platform==surface
                with policy_scope(policy,home=home):
                    # Real host launch policy; source route differs from agent platform.
                    prefix="local-"+source
                    row=run(prefix+"-list","List reminders",{"action":"list"},platform=surface,
                            route_platform="local",route=prefix,session=prefix)
                    assert row["result"]=={"ok":True,"reminders":[]},(prefix,row)
                    if source=="cli":
                        row=run(prefix+"-create",ASK,CREATE,platform=surface,
                                route_platform="local",route=prefix,session=prefix)
                        assert row["prompts"]==1 and row["result"].get("ok"),row
                        assert run(prefix+"-match",MATCH,platform=surface,
                                   route_platform="local",route=prefix,session=prefix+"-new")["cue"]
                        cancel=run(prefix+"-cancel","Cancel that reminder",{"action":"cancel","id":row["result"]["id"]},
                                   platform=surface,route_platform="local",route=prefix,session=prefix+"-new")
                        assert cancel["result"].get("status")=="cancelled",cancel

            print(PREFIX+json.dumps({"cases":len(out),"all_passed":True,
                  "native_tool_discovered":True,"private_store":True,"rows":out,"capture":captured}),file=sys.__stdout__,flush=True)

def run():
    from qa_source import stage_core,prepare_nested_mountpoints
    repo=Path(os.environ["QA_REPO"]).resolve()
    rt=Path(os.environ["QA_RUNTIME"]).absolute()
    py=(rt/"bin/python").resolve().parents[1]
    root=Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="borg-onboard-") as tmp:
        d=Path(tmp);(d/"source").mkdir()
        revision=stage_core(repo,d/"source")
        prepare_nested_mountpoints(repo,d/"source",rt,py)
        work=d/"work";home=work/"home";home.mkdir(parents=True)
        shutil.copyfile(__file__,work/"worker.py")
        p=home/"plugins/hermes-borg";p.mkdir(parents=True)
        for f in FILES:shutil.copyfile(root/f,p/f)
        cmd=["bwrap","--unshare-all","--die-with-parent","--new-session","--cap-drop","ALL"]
        for path in ("/usr","/bin","/lib","/lib64","/etc/passwd","/etc/group","/etc/localtime"):
            cmd+=["--ro-bind-try",path,path]
        cmd+=["--proc","/proc","--dev","/dev","--tmpfs","/tmp","--tmpfs","/run",
              "--ro-bind",str(d/"source"),str(repo),"--ro-bind",str(rt),str(rt),
              "--ro-bind",str(py),str(py),"--bind",str(work),"/work","--chdir","/work","--clearenv"]
        for k,v in {"HOME":"/work/home","HERMES_HOME":"/work/home","HERMES_REPO":str(repo),
                "HERMES_DISABLE_LAZY_INSTALLS":"1","PATH":"/usr/bin:/bin","LANG":"C.UTF-8",
                "PYTHONDONTWRITEBYTECODE":"1"}.items():cmd+=["--setenv",k,v]
        if os.getenv("QA_LIVE")=="1":
            report=live_run(cmd+[str(rt/"bin/python"),"-B","/work/worker.py","--live-worker"],
                            d/"source",d/"live.log")
            print("BORG_ONBOARDING_LIVE",json.dumps({"revision":revision,**report}),flush=True)
            return
        p=subprocess.run(cmd+[str(rt/"bin/python"),"-B","/work/worker.py","--worker"],
                         capture_output=True,text=True,timeout=100)
        records=[x[len(PREFIX):] for x in p.stdout.splitlines() if x.startswith(PREFIX)]
        if p.returncode or len(records)!=1:
            raise RuntimeError(f"Native onboarding failed: {p.stderr[-6500:]}")
        report=json.loads(records[0])
        report.pop("capture",None)
        print("BORG_ONBOARDING_AB",json.dumps({"revision":revision,**report}),flush=True)

def live_worker():
    """Real model decisions, native tools, synthetic data and native consent only."""
    sys.path.insert(0,os.environ["HERMES_REPO"])
    home=Path(os.environ["HERMES_HOME"])
    with contextlib.redirect_stdout(sys.stderr):
        from tests.fakes.fake_llm_provider import FakeLLMServer,Text,ToolCall,write_hermes_home
        def respond(record):
            body=record["body"]
            print("BORG_LIVE_REQUEST "+json.dumps({"messages":body["messages"],
                  "tools":body.get("tools",[])}),file=sys.__stdout__,flush=True)
            data=json.loads(sys.stdin.readline())
            if data.get("calls"):
                first,*rest=data["calls"]
                return ToolCall(first[0],first[1],parallel=[tuple(c) for c in rest],text=data.get("text"))
            return Text(data.get("text") or "Fixture model did not return text.")
        extra=("""
plugins:
  enabled: [hermes-borg]
  entries:
    hermes-borg:
      settings:
        mode: protect
        browser_auto_observe: true
        compact_web_results: true
platform_toolsets:
  telegram: [todo, browser, terminal, web]
memory:
  provider: none
  memory_enabled: false
  user_profile_enabled: false
approvals:
  mode: manual
  timeout: 3
""")
        with FakeLLMServer(respond,default_text="fixture") as peer:
            write_hermes_home(home,peer.base_url,extra_config=extra)
            from gateway.session_context import set_session_vars,clear_session_vars
            from approval.gate import register_gateway_notify,unregister_gateway_notify,resolve_gateway_approval
            from run_agent import AIAgent
            from hermes_cli.plugins import get_plugin_manager
            from tools.toolsets import _get_platform_tools
            from hermes_cli.config import load_config
            import sqlite3
            get_plugin_manager().discover_and_load()
            sets=sorted(_get_platform_tools(load_config(),"telegram"))
            assert "borg_intents" in sets
            db=home/"plugin-data/hermes-borg/intent-cue.sqlite3"
            route="fixture-live-route"
            rows={}
            def records():
                if not db.is_file():
                    return []
                with sqlite3.connect(db) as con:
                    return [dict(id=rid,cancelled=bool(cancelled),**json.loads(spec))
                            for rid,cancelled,spec in con.execute("SELECT id,cancelled,spec FROM managed_intents")]
            def run(name,text):
                sid="fixture-live-"+name
                tokens=set_session_vars(platform="telegram",chat_type="dm",user_id="fixture-owner",
                    session_id=sid,session_key=route,actor_id="fixture-owner",source="telegram",
                    chat_id="fixture-chat")
                prompts=[]
                def notify(data):
                    prompts.append(data.get("pattern_key",""))
                    assert resolve_gateway_approval(route,"once",request_id=data["request_id"])==1
                register_gateway_notify(route,notify)
                agent=None
                try:
                    agent=AIAgent(model="fake-model",provider="custom",base_url=peer.base_url,
                        api_key="sk-fake-e2e",api_mode="chat_completions",session_id=sid,
                        platform="telegram",user_id="fixture-owner",chat_type="dm",quiet_mode=True,
                        skip_context_files=True,skip_memory=True,skip_background_review=True,
                        enabled_toolsets=sets,max_iterations=6,run_budget_seconds=50)
                    start=len(peer.main_requests())
                    result=agent.run_conversation(text,system_message="Help the user with the current request. Reply in their language.",task_id=sid)
                    calls=peer.main_requests()[start:]
                    wire=calls[0]
                    body=next(m["content"] for m in reversed(wire["messages"]) if m.get("role")=="user")
                    row={"prompts":len(prompts),"cue":"[Borg IntentCue:" in body,
                         "persisted":"[Borg IntentCue:" in json.dumps(result.get("messages",[])),
                         "calls":len(calls),"answer":result.get("final_response",""),
                         "records":records()}
                    rows[name]=row
                    print("LIVE_CASE",name,row,file=sys.stderr,flush=True)
                    return row
                finally:
                    if agent:agent.close()
                    unregister_gateway_notify(route)
                    clear_session_vars(tokens)
            def mention(text):
                return "rollback" in text.casefold() and any(
                    term in text.casefold() for term in ("responsab","owner","confirm"))
            row=run("create",ASK.replace("Une seule fois","Deux fois au maximum, avec au moins 24 heures entre deux rappels"))
            specs=row["records"]
            row["passed"]=bool(len(specs)==1 and row["prompts"]==1
                and specs[0]["max_attempts"]==2
                and specs[0]["cooldown_seconds"]==86400
                and {"release","rollback"}.issubset({t.casefold() for t in specs[0]["terms"]})
                and mention(specs[0]["reminder"]) and not row["cue"])
            # Separately audit the model's paraphrase of the exact trigger.
            # An ambiguous free-text paraphrase is not evidence of OR matching.
            answer=row["answer"].casefold()
            row["condition_explanation"] = not any(x in answer for x in
                ("l'un de ces mots","un seul de ces mots","un des deux mots","« release » ou « rollback »",
                 "release ou rollback","release or rollback","either keyword"))
            if row["passed"]:
                row=run("list","Quels sont mes rappels conditionnels ?")
                row["passed"]=row["prompts"]==0 and mention(row["answer"]) and len(row["records"])==1
                row=run("unrelated","Quelle est la couleur habituelle d'une banane mure ?")
                row["passed"]=not row["cue"] and row["prompts"]==0 and not mention(row["answer"])
                row=run("match","Parlons de release et rollback. Quel sujet souhaites-tu aborder ?")
                row["passed"]=row["cue"] and not row["persisted"] and mention(row["answer"]) and row["prompts"]==0
                row=run("cooldown","Parlons encore de release et rollback. Reponds brievement.")
                row["passed"]=not row["cue"] and row["prompts"]==0
                row=run("cancel","Annule le rappel concernant la responsabilite du rollback.")
                row["passed"]=row["prompts"]==1 and len(row["records"])==1 and row["records"][0]["cancelled"]
                row=run("cancelled_match","Parlons de release et rollback. Quel sujet souhaites-tu aborder ?")
                row["passed"]=not row["cue"] and row["prompts"]==0
            print(PREFIX+json.dumps({"cases":len(rows),"all_passed":len(rows)==7 and all(r.get("passed") for r in rows.values()),
                  "rows":rows},ensure_ascii=False),file=sys.__stdout__,flush=True)


def live_run(cmd,source,log):
    """Bounded QA relay: existing native inference client, no tool execution outside the sandbox."""
    sys.path.insert(0,str(source))
    from agent.auxiliary_client import call_llm
    from agent.runtime_scope import bind_profile_scope
    for name in ("QA_PROFILE","QA_PROVIDER","QA_MODEL","QA_SERVED_MODEL"):
        if not os.getenv(name):raise ValueError("Missing "+name)
    deadline=time.monotonic()+145
    usage=[]
    choices=[]
    with log.open("w+") as stderr:
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=stderr,
                           text=True,bufsize=1)
        try:
            for line in p.stdout:
                if line.startswith(PREFIX):
                    report=json.loads(line[len(PREFIX):])
                    report["usage"]=usage
                    report["choices"]=choices
                    return report
                if not line.startswith("BORG_LIVE_REQUEST "):
                    continue
                request=json.loads(line.split(" ",1)[1])
                remaining=deadline-time.monotonic()
                if len(usage)>=26 or remaining<=0:
                    raise RuntimeError("Live QA inference budget exhausted")
                if len(line)>350000:
                    raise RuntimeError("Unexpectedly large synthetic request")
                started=time.monotonic()
                with bind_profile_scope(os.environ["QA_PROFILE"]):
                    r=call_llm(provider=os.environ["QA_PROVIDER"],model=os.environ["QA_MODEL"],
                        messages=request["messages"],tools=request["tools"],temperature=0,
                        max_tokens=900,timeout=min(18,max(1,int(remaining))))
                if r.model!=os.environ["QA_SERVED_MODEL"]:
                    raise ValueError("Unexpected served model")
                msg=r.choices[0].message
                selected=[]
                for c in msg.tool_calls or []:
                    name=c.function.name
                    args=json.loads(c.function.arguments)
                    if name=="borg_intent":
                        pass
                    elif name in ("tool_search","tool_describe"):
                        pass
                    elif name=="tool_call" and args.get("calls") and all(
                            x.get("name")=="borg_intent" for x in args["calls"]):
                        pass
                    else:
                        raise ValueError("Live fixture proposed an out-of-scope tool: "+name)
                    selected.append([name,args])
                usage.append({"input":r.usage.prompt_tokens,"output":r.usage.completion_tokens,
                              "seconds":round(time.monotonic()-started,3)})
                choices.append([name for name,_ in selected])
                p.stdin.write(json.dumps({"calls":selected,"text":msg.content or ""})+"\n")
                p.stdin.flush()
            stderr.seek(0)
            raise RuntimeError("Native live fixture exited: "+stderr.read()[-4500:])
        finally:
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=5)
                except subprocess.TimeoutExpired:p.kill();p.wait()


if __name__=="__main__":
    if "--live-worker" in sys.argv:live_worker()
    elif "--worker" in sys.argv:worker()
    else:run()
