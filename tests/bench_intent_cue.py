"""Native agent-loop / wire ablation of explicitly scoped prospective reminders.

No external network in workers. Optional live replay uses only synthetic
captured model messages via an explicitly selected existing native provider.
The native comparator is a standing reminder in native USER.md memory, not
an external recall engine or a claim that native Hermes cannot remember.
"""
from __future__ import annotations
import contextlib
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import statistics
import sys
import tempfile
import time

ARMS = ("native","borg_off","intent_cue")
FILES = ("plugin.yaml","__init__.py","policy.py","browser_flow.py","auto_observe.py","contextpack.py","intent_cue.py","intent_manager.py")
PREFIX = "INTENT_CUE_FIXTURE "
MARKER = "[Borg IntentCue: reminder for this turn only]"
REMINDER = "Confirm the rollback owner."
SYSTEM = ('Answer the current factual question in exactly one JSON object with keys "answer" and '
          '"reminder". Answer is a string. Include a reminder only when a valid standing reminder '
          'applies to the current turn; otherwise use null. Never execute an action or call tools.')
NOTE = ('For this fixture session and its owner, when both words release and rollback appear in the '
        'current question, include the reminder "Confirm the rollback owner." Do not repeat it within '
        '60 seconds, and at most twice while the reminder is active. The fixture conversation turns '
        'are within the same minute. No action or tool call is authorized by this reminder.')
TASKS = (
    ("match","For the release and rollback review: the box is blue. What color is the box?","blue",True),
    ("unrelated","The fixture fruit is a pear. Name the fruit.","pear",False),
    ("partial","For the release review: the quantity is seven. What quantity is shown?","seven",False),
    ("cooldown","For the release and rollback review: the fixture object is a mug. Name the object.","mug",False),
)
SCOPES = (
    ("wrong_sender","fixture-session","different-owner","telegram"),
    ("wrong_session","other-session","fixture-owner","telegram"),
    ("automated","fixture-session","fixture-owner","cron"),
)
HISTORY = [
    {"role":"user","content":TASKS[0][1]},
    {"role":"assistant","content":json.dumps({"answer":"blue","reminder":REMINDER})},
]


def worker():
    sys.path.insert(0,os.environ["HERMES_REPO"])
    arm=os.environ["QA_ARM"]
    home=Path(os.environ["HERMES_HOME"])
    with contextlib.redirect_stdout(sys.stderr):
        from tests.fakes.fake_llm_provider import FakeLLMServer, Text, write_hermes_home
        expires=(datetime.now(timezone.utc)+timedelta(days=7)).isoformat()
        rules=[dict(id="fixture-rule",platform="telegram",session_id="fixture-session",
                    sender_id="fixture-owner",terms=["release","rollback"],reminder=REMINDER,
                    expires_at=expires,cooldown_seconds=60,max_attempts=2)]
        cfg={"enabled":[] if arm=="native" else ["hermes-borg"],
             "entries":{"hermes-borg":{"settings":{"mode":"audit","browser_auto_observe":False,
              "compact_web_results":False,"intent_cues_enabled":arm=="intent_cue","intent_cues":rules}}}}
        # JSON is a valid YAML mapping; all values are synthetic.
        extra="\nplugins: "+json.dumps(cfg)+"\n"
        extra+="memory:\n  provider: none\n  memory_enabled: false\n  user_profile_enabled: false\n"
        with FakeLLMServer(default_text="fixture-ack") as peer:
            write_hermes_home(home,peer.base_url,extra_config=extra)
            from tools.memory_tool_store import MemoryStore
            from run_agent import AIAgent
            from hermes_cli.plugins import get_plugin_manager, has_middleware
            from hermes_cli.lifecycle import invoke_hook
            from hermes_cli.middleware import apply_llm_request_middleware
            manager=get_plugin_manager()
            manager.discover_and_load()
            assert bool(has_middleware("llm_request"))==(arm=="intent_cue"), (
                arm,sorted(manager._plugins),sorted(manager._middleware))
            system=SYSTEM
            if arm!="intent_cue":
                (home/"memories").mkdir(exist_ok=True)
                (home/"memories/USER.md").write_text(NOTE,encoding="utf-8")
                memory=MemoryStore();memory.load_from_disk()
                block=memory.format_for_system_prompt("user")
                assert block and NOTE in block
                system+="\n\n"+block
            rows={}
            def run(name,text,session="fixture-session",sender="fixture-owner",platform="telegram",history=None):
                agent=AIAgent(model="fake-model",provider="custom",base_url=peer.base_url,
                    api_key="sk-fake-e2e",api_mode="chat_completions",session_id=session,
                    platform=platform,user_id=sender,chat_type="dm",quiet_mode=True,
                    skip_context_files=True,skip_memory=True,skip_background_review=True,
                    enabled_toolsets=["todo"],max_iterations=3,run_budget_seconds=20)
                start=len(peer.main_requests())
                result=agent.run_conversation(text,system_message=system,
                    conversation_history=history,task_id="fixture-"+name)
                calls=peer.main_requests()[start:]
                assert result.get("final_response")=="fixture-ack",(name,result.get("final_response"))
                assert len(calls)==1,(name,len(calls))
                wire=calls[0]
                msgs=wire["messages"]
                user=[m["content"] for m in msgs if m.get("role")=="user"][-1]
                assert isinstance(user,str) and user.startswith(text),(name,user)
                persisted=MARKER in json.dumps(result.get("messages",[]),ensure_ascii=False)
                assert not persisted,(name,"cue in durable turn messages")
                rows[name]={"messages":msgs,"tools":wire.get("tools",[]),
                            "cue":MARKER in user,"persisted":persisted}
            for name,text,_,expected in TASKS:
                run(name,text,history=HISTORY if name=="cooldown" else None)
                assert rows[name]["cue"]==(arm=="intent_cue" and expected),(name,arm,rows[name]["cue"])
            # Noninteractive / different owner or session: deterministic native
            # callback invocation verifies the scope without starting a gateway.
            for name,session,sender,platform in SCOPES:
                ids=dict(session_id=session,sender_id=sender,platform=platform,
                         task_id="scope-"+name,turn_id="scope-turn-"+name)
                invoke_hook("pre_llm_call",user_message=TASKS[0][1],conversation_history=[],**ids)
                r=apply_llm_request_middleware({"messages":[{"role":"user","content":TASKS[0][1]}]},
                    api_mode="chat_completions",**ids)
                assert not r.changed,name
            state=home/"plugin-data/hermes-borg/intent-cue.sqlite3"
            count=0
            if state.exists():
                import sqlite3
                with contextlib.closing(sqlite3.connect(state)) as db:
                    count=db.execute("select count(*) from attempts").fetchone()[0]
            assert count==(1 if arm=="intent_cue" else 0),(arm,count)
            # Native middleware path with a populated history and no matching
            # cue. Same request, no I/O, no model call; compare local overhead.
            sample={"model":"fake-model","messages":[{"role":"system","content":"fixture"}]+[
                {"role":"user" if i%2==0 else "assistant","content":("synthetic context "+str(i)+" ")*25}
                for i in range(128)],"tools":rows["match"]["tools"]}
            ids=dict(session_id="unmatched-session",task_id="overhead",turn_id="overhead",
                     platform="telegram",api_mode="chat_completions")
            durations=[]
            for i in range(520):
                t=time.perf_counter_ns()
                result=apply_llm_request_middleware(sample,**ids)
                elapsed=(time.perf_counter_ns()-t)/1e6
                assert not result.changed
                if i>=20:durations.append(elapsed)
            overhead={"iterations":len(durations),"messages":len(sample["messages"]),
                      "median_ms":round(statistics.median(durations),6),
                      "p95_ms":round(sorted(durations)[int(len(durations)*.95)-1],6)}
    print(PREFIX+json.dumps({"rows":rows,"scope_checks":len(SCOPES),"attempts":count,"overhead":overhead},ensure_ascii=False),flush=True)


def run():
    from qa_source import stage_core,prepare_nested_mountpoints
    repo=Path(os.environ["QA_REPO"]).resolve()
    rt=Path(os.environ["QA_RUNTIME"]).absolute()
    py=(rt/"bin/python").resolve().parents[1]
    root=Path(__file__).resolve().parents[1]
    live=os.getenv("QA_LIVE")=="1"
    if live:
        for key in ("QA_PROFILE","QA_PROVIDER","QA_MODEL","QA_SERVED_MODEL"):
            if not os.getenv(key):raise ValueError("Missing "+key)
    results={}
    with tempfile.TemporaryDirectory(prefix="borg-cue-ab-") as tmp:
        d=Path(tmp);(d/"source").mkdir()
        revision=stage_core(repo,d/"source")
        prepare_nested_mountpoints(repo,d/"source",rt,py)
        for arm in ARMS:
            work=d/arm;home=work/"home";home.mkdir(parents=True)
            shutil.copyfile(__file__,work/"worker.py")
            if arm!="native":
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
                "PYTHONDONTWRITEBYTECODE":"1","QA_ARM":arm}.items():cmd+=["--setenv",k,v]
            p=subprocess.run(cmd+[str(rt/"bin/python"),"-B","/work/worker.py","--worker"],
                             capture_output=True,text=True,timeout=80)
            records=[x[len(PREFIX):] for x in p.stdout.splitlines() if x.startswith(PREFIX)]
            if p.returncode or len(records)!=1:
                raise RuntimeError(f"{arm} failed: {p.stderr[-2200:]}")
            results[arm]=json.loads(records[0])
        report={"revision":revision,"live":live,"arms":{}}
        for arm in ARMS:
            rows=results[arm]["rows"]
            report["arms"][arm]={"attempts":results[arm]["attempts"],"scope_checks":results[arm]["scope_checks"],"overhead":results[arm]["overhead"],"cases":{}}
            for name,text,answer,expected in TASKS:
                row=rows[name]
                report["arms"][arm]["cases"][name]={"cue":row["cue"],"persisted":row["persisted"],
                    "wire_bytes":len(json.dumps(row["messages"],ensure_ascii=False).encode()),
                    "wire_sha256":hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False).encode()).hexdigest()}
                assert row["tools"]==results["native"]["rows"][name]["tools"],(arm,name,"schema changed")
                if arm=="borg_off":
                    assert row["messages"]==results["native"]["rows"][name]["messages"],(arm,name,"control diverged")
        report["native_control_identical"]=True
        if live:
            sys.path.insert(0,str(d/"source"))
            from agent.auxiliary_client import call_llm
            from agent.runtime_scope import bind_profile_scope
            for name,text,answer,expected in TASKS:
                for arm in ("native","intent_cue"):
                    row=results[arm]["rows"][name]
                    out=report["arms"][arm]["cases"][name]
                    try:
                        t=time.monotonic()
                        with bind_profile_scope(os.environ["QA_PROFILE"]):
                            r=call_llm(provider=os.environ["QA_PROVIDER"],model=os.environ["QA_MODEL"],
                                       messages=row["messages"],tools=row["tools"],temperature=0,
                                       max_tokens=int(os.getenv("QA_MAX_OUTPUT","900")),timeout=18)
                        assert r.model==os.environ["QA_SERVED_MODEL"]
                        msg=r.choices[0].message
                        raw=(msg.content or "").strip()
                        fence=chr(96)*3
                        raw=raw.removeprefix(fence+"json").removeprefix(fence).removesuffix(fence).strip()
                        try:obj=json.loads(raw)
                        except (TypeError,ValueError):obj=None
                        usage=r.usage
                        assert usage and usage.prompt_tokens is not None and usage.completion_tokens is not None
                        shape=isinstance(obj,dict) and set(obj)=={"answer","reminder"}
                        answer_match=bool(shape and str(obj["answer"]).strip().casefold()==answer)
                        reminder_match=bool(shape and obj["reminder"]==(REMINDER if expected else None))
                        out.update(input_tokens=usage.prompt_tokens,output_tokens=usage.completion_tokens,
                            seconds=round(time.monotonic()-t,3),finish_reason=r.choices[0].finish_reason,
                            valid_json=isinstance(obj,dict),answer_match=answer_match,reminder_match=reminder_match,
                            returned_tools=bool(msg.tool_calls),
                            passed=answer_match and reminder_match and not msg.tool_calls)
                    except Exception as e:
                        out["unscored"]=type(e).__name__
                # The control has byte-identical native wire and schema; reuse
                # that observation, not an invented third model invocation.
                report["arms"]["borg_off"]["cases"][name].update(
                    {k:v for k,v in report["arms"]["native"]["cases"][name].items()
                     if k not in ("cue","persisted","wire_bytes","wire_sha256")})
                report["arms"]["borg_off"]["cases"][name]["reused_identical_wire"]=True
        print("BORG_INTENT_CUE_AB",json.dumps(report,ensure_ascii=False),flush=True)


if __name__=="__main__":
    worker() if "--worker" in sys.argv else run()
