"""Synthetic three-arm native cron listing ablation; no jobs created or executed."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from qa_source import stage_core, prepare_nested_mountpoints
from bench_contextpack import FILES

def worker():
    from unittest.mock import patch
    from hermes_cli.plugins import get_plugin_manager
    from hermes_cli.lifecycle import invoke_hook
    from tools.calls import handle_function_call
    from tools import cronjob_tools as cron
    get_plugin_manager().discover_and_load()
    jobs=[{"id":f"fixture-{i:02d}","name":f"Task {i:02d}","prompt":"  synthetic text\n  with indentation", "schedule_display":"0 9 * * *","enabled":i!=7,"last_status":"success","deliver":"local"} for i in range(12)]
    with patch.object(cron,"list_jobs",return_value=jobs), patch.object(cron,"_gateway_liveness_notice",return_value={"gateway_running":False,"warning":"Fixture gateway not running"}):
        ids={"session_id":"fixture-list","turn_id":"turn-1","task_id":"task-1"}
        invoke_hook("pre_llm_call", user_message="List scheduled tasks",conversation_history=[],**ids)
        raw=handle_function_call("cronjob_manage",{"action":"list","include_disabled":True},tool_call_id="list",enabled_toolsets=["cronjob"],**ids)
        obj=json.loads(raw)
        assert obj["success"] is True and obj["count"]==12 and obj["jobs"][7]["enabled"] is False
        assert obj["warning"]=="Fixture gateway not running"
        print("BORG_SCHEDULE",json.dumps({"bytes":len(raw.encode()),"data":obj},ensure_ascii=False))


def run():
    repo = Path(os.environ["QA_REPO"]).resolve()
    rt = Path(os.environ["QA_RUNTIME"]).absolute()
    py = (rt / "bin/python").resolve().parents[1]
    root = Path(__file__).resolve().parents[1]
    rows = {}
    with tempfile.TemporaryDirectory(prefix="borg-schedule-pack-") as tmp:
        d=Path(tmp)
        (d/"source").mkdir()
        revision=stage_core(repo,d/"source")
        prepare_nested_mountpoints(repo,d/"source",rt,py)
        for arm in ("native","borg","candidate"):
            work=d/arm
            home=work/"home"
            home.mkdir(parents=True)
            shutil.copyfile(__file__,work/"worker.py")
            shutil.copyfile(root/"tests/qa_source.py",work/"qa_source.py")
            shutil.copyfile(root/"tests/bench_contextpack.py",work/"bench_contextpack.py")
            enabled="[]"
            if arm!="native":
                p=home/"plugins/hermes-borg"
                p.mkdir(parents=True)
                for f in FILES:
                    shutil.copyfile(root/f,p/f)
                enabled="[hermes-borg]"
            (home/"config.yaml").write_text(f"plugins:\n  enabled: {enabled}\n  entries:\n    hermes-borg:\n      settings:\n        mode: protect\n        compact_schedule_results: {str(arm=='candidate').lower()}\n")
            cmd=["bwrap","--unshare-all","--die-with-parent","--new-session","--cap-drop","ALL"]
            for path in ("/usr","/bin","/lib","/lib64","/etc/passwd","/etc/group","/etc/localtime"):
                cmd+=["--ro-bind-try",path,path]
            cmd+=["--proc","/proc","--dev","/dev","--tmpfs","/tmp","--tmpfs","/run",
                  "--ro-bind",str(d/"source"),str(repo),"--ro-bind",str(rt),str(rt),
                  "--ro-bind",str(py),str(py),"--bind",str(work),"/work","--chdir","/work","--clearenv"]
            for k,v in {"HOME":"/work/home","HERMES_HOME":"/work/home","PYTHONPATH":str(repo),
                        "HERMES_DISABLE_LAZY_INSTALLS":"1","PATH":"/usr/bin:/bin",
                        "LANG":"C.UTF-8","PYTHONDONTWRITEBYTECODE":"1"}.items():
                cmd+=["--setenv",k,v]
            proc=subprocess.run(cmd+[str(rt/"bin/python"),"-B","/work/worker.py","--worker"],
                                capture_output=True,text=True,timeout=30)
            lines=[x[len("BORG_SCHEDULE "):] for x in proc.stdout.splitlines() if x.startswith("BORG_SCHEDULE ")]
            if proc.returncode or len(lines)!=1:
                raise RuntimeError(f"{arm} fixture failed: {proc.stderr[-1200:]}")
            rows[arm]=json.loads(lines[0])
    assert rows["native"]==rows["borg"]
    assert rows["candidate"]["data"]==rows["native"]["data"]
    print(json.dumps({"core_revision":revision,"bytes":{k:v["bytes"] for k,v in rows.items()},
                      "equivalent":True,"verdict":"structural_gain_only" if rows["candidate"]["bytes"]<rows["native"]["bytes"] else "redundancy_candidate"}))

if __name__=="__main__":
    worker() if "--worker" in sys.argv else run()
