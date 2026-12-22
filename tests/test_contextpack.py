"""Lossless compaction contract for native structured read results."""
import importlib.util
import json
import pathlib
import sys
import unittest

root=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("borg_contextpack_test",root/"__init__.py",
    submodule_search_locations=[str(root)])
plugin=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=plugin
spec.loader.exec_module(plugin)

class ContextPackTests(unittest.TestCase):
    def transform(self,name,result,**kwargs):
        from borg_contextpack_test.contextpack import ContextPack
        return ContextPack(True).transform(name,result=result,status=kwargs.pop("status","ok"),**kwargs)

    def test_native_web_search(self):
        payload={"success":True,"data":{"web":[{"title":"Test α","url":"https://example.test/a","description":"  preserve \\n whitespace\tand \"quotes\" ","position":1}]}}
        raw=json.dumps(payload,indent=2,ensure_ascii=False)
        out=self.transform("web_search",raw)
        self.assertEqual(json.loads(out),payload)
        self.assertEqual(out,json.dumps(payload,separators=(",",":"),ensure_ascii=False))
        self.assertLess(len(out),len(raw))
        self.assertIsNone(self.transform("web_search",out))

    def test_native_web_extract(self):
        raw=json.dumps({"results":[{"url":"https://example.test/a","content":"Line 1\n    code\nLine 3","error":None},{"url":"https://example.test/b","error":"not found","content":""}]},indent=2)
        out=self.transform("web_extract",raw)
        self.assertEqual(json.loads(out),json.loads(raw))
        self.assertLess(len(out),len(raw))

    def test_preserve_exact_scalar_lexemes_order_and_duplicate_keys(self):
        raw=' { "success" : true, "data" : { "web" : [ { "a" : -0, "a" : 1.2300000000000000001e+42, "s" : "\\u0041\\\\\\\"  \\t", "n" : null } ] } } '
        expected='{"success":true,"data":{"web":[{"a":-0,"a":1.2300000000000000001e+42,"s":"\\u0041\\\\\\\"  \\t","n":null}]}}'
        self.assertEqual(self.transform("web_search",raw),expected)

    def test_untouched_errors_nonweb_and_unknown_shapes(self):
        cases=[
            ("terminal",'{"output": "  x  "}'),
            ("mcp__fixture__search",'{"result": [1, 2]}'),
            ("web_search",'{"success": false, "error": "timeout"}'),
            ("web_search",'{"success": true, "data": {"other": []}}'),
            ("web_search",'{"success": true, "error": "fixture", "data": {"web": []}}'),
            ("web_extract",'{"error": "fixture", "results": []}'),
            ("web_extract",'{"results": "not a list"}'),
            ("web_search",'{"success": true, "data": {"web": [NaN]}}'),
            ("web_search",'{"success": true, "data": {"web": [}}'),
            ("web_search",{"success":True,"data":{"web":[]}}),
        ]
        for name,raw in cases:
            self.assertIsNone(self.transform(name,raw),(name,raw))
        self.assertIsNone(self.transform("web_search",'{"success": true, "data": {"web": []}}',status="error"))

    def test_oversized_and_deep_json(self):
        from borg_contextpack_test.contextpack import MAX_CHARS
        for raw in ('{"results": ["'+"x"*MAX_CHARS+'"]}', '{"results": '+ '['*1500+'0'+']'*1500+'}'):
            self.assertIsNone(self.transform("web_extract",raw))

    def test_schedule_list_opt_in_and_exact_action(self):
        from borg_contextpack_test.contextpack import ContextPack
        raw = json.dumps({"success": True, "count": 1, "jobs": [
            {"job_id": "fixture", "prompt_preview": "  keep spaces\n",
             "enabled": False}], "gateway_running": False,
             "warning": "Not active"}, indent=2)
        args = {"action": "list"}
        compact = ContextPack(False, schedule_enabled=True)
        self.assertIsNone(ContextPack(True).transform("cronjob_manage", raw, "ok", args))
        out = compact.transform("cronjob_manage", raw, "ok", args)
        self.assertEqual(json.loads(out), json.loads(raw))
        self.assertLess(len(out), len(raw))
        for bad in (None, {}, {"action": "create"}, {"action": "run"}, {"action": "remove"}):
            self.assertIsNone(compact.transform("cronjob_manage", raw, "ok", bad))
        self.assertIsNone(compact.transform("cronjob_manage", raw, "error", args))
        self.assertIsNone(compact.transform("cronjob_manage", raw.replace('"count": 1', '"count": 2'), "ok", args))

    def test_native_registration_opt_in(self):
        class Context:
            def __init__(self,enabled): self.enabled=enabled; self.hooks=[]
            def get_config(self,name,default=None):
                return False if name=="intent_cues_enabled" else self.enabled if name=="compact_web_results" else default
            def register_hook(self,name,callback): self.hooks.append((name,callback))
        raw='{"success": true, "data": {"web": []}}'
        for enabled in (False,True):
            ctx=Context(enabled)
            plugin.register(ctx)
            out=[f("web_search",result=raw,status="ok") for n,f in ctx.hooks if n=="transform_tool_result"]
            self.assertEqual(any(isinstance(x,str) for x in out),enabled)

if __name__=="__main__":
    unittest.main()
