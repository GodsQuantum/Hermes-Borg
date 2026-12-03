import importlib.util
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("borg_browser_test", ROOT / "__init__.py",
                                               submodule_search_locations=[str(ROOT)])
plugin = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = plugin
spec.loader.exec_module(plugin)
from borg_browser_test.browser_flow import BrowserFlow, SNAPSHOT, GUIDANCE, MAX_STATES, TTL_SECONDS

IDS = dict(session_id="test", turn_id="turn1", task_id="task1", args={"session":"shop"})
URL = "https://shop.example.test/cart"
TEXT = "".join(f"Product {i:03d} - example item - 10.00 EUR\n" for i in range(100))

def result(text=TEXT, url=URL, full=False, **extra):
    return json.dumps({"success":True,"exit_code":0,
        "output":json.dumps({"kind":SNAPSHOT,"url":url,"text":text,"full":full}),**extra})

def reconstruct(old, delta):
    lines=old.splitlines(keepends=True)
    for i,j,content in reversed(delta["edits"]):
        lines[i:j]=content
    return "".join(lines)

class BrowserTests(unittest.TestCase):
    def make(self, **kw): return BrowserFlow(snapshots=True, **kw)
    def apply(self,b,r,**ids): return b.transform("browser_exec",result=r,**(ids or IDS))
    def test_default_no_delta(self):
        b=BrowserFlow(snapshots=False,recovery=False)
        self.assertIsNone(self.apply(b,result()))
        self.assertIsNone(self.apply(b,result()))
    def test_first_full_then_identical(self):
        b=self.make(); self.assertIsNone(self.apply(b,result()))
        d=json.loads(json.loads(self.apply(b,result()))["output"])
        self.assertEqual(d["edits"],[]); self.assertEqual(d["sequence"],2)
    def test_delta_exactly_reconstructs(self):
        b=self.make(); self.apply(b,result())
        n=TEXT.replace("Product 044","Updated 044").replace("Product 062","Added 062")
        d=json.loads(json.loads(self.apply(b,result(n)))["output"])
        self.assertEqual(reconstruct(TEXT,d),n)
    def test_insert_delete_and_trailing_newline(self):
        b=self.make(); self.apply(b,result())
        n=TEXT.replace("Product 000 - example item - 10.00 EUR\n","").replace("Product 040","NEW\nProduct 040").rstrip("\n")
        d=json.loads(json.loads(self.apply(b,result(n)))["output"])
        self.assertEqual(reconstruct(TEXT,d),n)
    def test_explicit_full(self):
        b=self.make(); self.apply(b,result()); self.assertIsNone(self.apply(b,result(full=True)))
    def test_new_url_no_delta(self):
        b=self.make(); self.apply(b,result()); self.assertIsNone(self.apply(b,result(url=URL+"?changed=1")))
    def test_new_turn_no_delta(self):
        b=self.make(); self.apply(b,result()); self.assertIsNone(self.apply(b,result(),**{**IDS,"turn_id":"turn2"}))
    def test_new_named_browser_no_delta(self):
        b=self.make(); self.apply(b,result()); self.assertIsNone(self.apply(b,result(),**{**IDS,"args":{"session":"other"}}))
    def test_unknown_output_invalidates_anchor(self):
        b=self.make(); self.apply(b,result())
        self.assertIsNone(self.apply(b,json.dumps({"success":True,"output":"unstructured"})))
        self.assertIsNone(self.apply(b,result()))
    def test_screenshot_not_transformed(self):
        b=self.make(); self.apply(b,result()); self.assertIsNone(self.apply(b,result(screenshot_path="/tmp/example.png")))
    def test_full_refresh_periodic(self):
        b=self.make(); self.apply(b,result())
        for _ in range(3): self.assertIsNotNone(self.apply(b,result()))
        self.assertIsNone(self.apply(b,result()))
    def test_large_change_not_compressed(self):
        b=self.make(); self.apply(b,result()); self.assertIsNone(self.apply(b,result("y"*len(TEXT))))
    def test_missing_identity(self):
        b=self.make(); self.apply(b,result()); self.assertIsNone(self.apply(b,result(),session_id=""))
    def test_native_error_preserved(self):
        b=self.make()
        r={"error":"browser-use exec timed out after 10s; retry with larger timeout_s"}
        o=json.loads(self.apply(b,json.dumps(r)))
        self.assertEqual(o["error"],r["error"]); self.assertIn("inspect",o["hermes_borg_recovery"])
    def test_block_not_modified(self):
        b=self.make(); self.assertIsNone(b.transform("browser_exec",result='{"error":"denied"}',status="blocked",**IDS))
    def test_unrelated_tool_no_change(self):
        self.assertIsNone(self.make().transform("read_file",result=result(),**IDS))
    def test_state_bounded_expiry(self):
        t=[0]; b=BrowserFlow(snapshots=True,clock=lambda:t[0])
        for i in range(MAX_STATES+5): self.apply(b,result(),**{**IDS,"turn_id":str(i)})
        self.assertEqual(len(b._states),MAX_STATES)
        t[0]=TTL_SECONDS+1; self.apply(b,result()); self.assertEqual(len(b._states),1)
    def test_session_cleanup(self):
        b=self.make(); self.apply(b,result()); b.end_session("test"); self.assertFalse(b._states)
    def test_browser_prompt_bounded(self): self.assertLess(len(GUIDANCE),1600)
    def test_guidance_on_demand_once(self):
        b=BrowserFlow(guidance=True,snapshots=True)
        self.assertIsNone(b.transform("read_file",result=result(),**IDS))
        first=json.loads(self.apply(b,result()))
        self.assertIn("hermes_borg_browser_guidance",first)
        self.assertIn(SNAPSHOT,first["hermes_borg_browser_guidance"])
        second=json.loads(self.apply(b,result()))
        self.assertNotIn("hermes_borg_browser_guidance",second)
        self.assertTrue(json.loads(second["output"])["kind"].endswith(".delta"))
    def test_guidance_no_snapshot_protocol_if_disabled(self):
        b=BrowserFlow(guidance=True,snapshots=False)
        first=json.loads(self.apply(b,result()))
        self.assertNotIn(SNAPSHOT,first["hermes_borg_browser_guidance"])
        self.assertIsNone(self.apply(b,result()))
    def test_guidance_no_duplicate_for_other_tab(self):
        b=BrowserFlow(guidance=True,snapshots=False)
        self.assertIsNotNone(self.apply(b,result()))
        self.assertIsNone(self.apply(b,result(),**{**IDS,"args":{"session":"second"}}))

    def test_no_delta_for_mixed_stdout(self):
        b=self.make(); self.apply(b,result())
        o=json.loads(result()); o["output"]+="\nExtra receipt"
        self.assertIsNone(self.apply(b,json.dumps(o)))

if __name__=="__main__": unittest.main()
