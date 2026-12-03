import ast
import contextlib
import importlib.util
import io
import pathlib
import unittest

p=pathlib.Path(__file__).resolve().parents[1]/"auto_observe.py"
spec=importlib.util.spec_from_file_location("borg_auto_observe_test",p)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class AutoObserveTests(unittest.TestCase):
    def execute(self,source,value="visible page"):
        calls=[]
        output=io.StringIO()
        changed=m.repair(source)
        self.assertIsNotNone(changed)
        def js(s):
            calls.append(s)
            return value
        def page_info():
            calls.append("page_info")
            return {"url":"https://example.test/","w":780}
        with contextlib.redirect_stdout(output):
            exec(changed,{"js":js,"page_info":page_info,"new_tab":lambda _:None,"wait_for_load":lambda:None})
        return changed,output.getvalue(),calls
    def test_exact_native_return_once(self):
        changed,out,calls=self.execute("new_tab('https://example.test/')\nwait_for_load()\npage_info()")
        self.assertIn("https://example.test",out)
        self.assertEqual(calls,["page_info",m.COMPACT_JS])
        self.assertIsNone(m.repair(changed))
    def test_compact_page_observation_and_dialog(self):
        for metadata,extra in (({"url":"https://example.test/","title":"test"},True),
                               ({"dialog":{"type":"alert","message":"test"}},False)):
            calls=[]
            code=m.repair("page_info()")
            out=io.StringIO()
            def page_info():
                calls.append("page_info")
                return metadata
            def js(expr):
                calls.append(expr)
                return "VISIBLE PAGE: test"
            with contextlib.redirect_stdout(out):
                exec(code,{"page_info":page_info,"js":js})
            self.assertEqual(calls,["page_info",m.COMPACT_JS] if extra else ["page_info"])
            self.assertEqual("VISIBLE PAGE" in out.getvalue(),extra)
    def test_raw_html_stays_explicit(self):
        self.assertIsNone(m.repair("js('document.body.innerHTML')"))
    def test_single_click_followed_by_observation(self):
        for source in ("click_at_xy(1,2)\npage_info()",
                       "js(\"document.getElementById('add').click()\")\nwait_for_load()\npage_info()",
                       "js(\"document.querySelector('#add').click()\")\nprint(page_info())"):
            calls=[]
            def js(expr):
                calls.append("observe" if expr==m.COMPACT_JS else "click")
                return "VISIBLE PAGE: fixture"
            def click_at_xy(*_):calls.append("click")
            def page_info():
                calls.append("metadata")
                return {"url":"https://example.test/"}
            out=io.StringIO()
            with contextlib.redirect_stdout(out):
                exec(m.repair(source),{"js":js,"click_at_xy":click_at_xy,
                    "page_info":page_info,"wait_for_load":lambda:None})
            self.assertEqual(calls,["click","metadata","observe"])
            self.assertIn("VISIBLE PAGE",out.getvalue())
    def test_unknown_or_multiple_actions_no_extra_read(self):
        for source in ("js('arbitrary_code()')\npage_info()",
                       "click_at_xy(1,2)\nclick_at_xy(3,4)\npage_info()",
                       "fill_input('#x','secret')\npage_info()",
                       "js(\"document.querySelector('#x').click(); other()\")\npage_info()"):
            self.assertIsNone(m.repair(source),source)
    def test_explicit_navigation_preserves_metadata_once(self):
        calls=[]
        out=io.StringIO()
        source="new_tab('https://example.test/')\nwait_for_load()\nprint(page_info())  # keep"
        changed=m.repair(source)
        def page_info():
            calls.append("metadata")
            return {"url":"https://example.test/"}
        def js(_):
            calls.append("observe")
            return "VISIBLE PAGE: fixture"
        with contextlib.redirect_stdout(out):
            exec(changed,{"new_tab":lambda _:None,"wait_for_load":lambda:None,
                          "page_info":page_info,"js":js})
        self.assertEqual(calls,["metadata","observe"])
        self.assertEqual(out.getvalue().count("https://example.test/"),1)
        self.assertIn("# keep",changed)
        self.assertIsNone(m.repair(changed))
    def test_parenthesized_metadata(self):
        changed,output,calls=self.execute("(page_info())")
        self.assertEqual(calls,["page_info",m.COMPACT_JS])
        self.assertIn("https://example.test",output)
    def test_generated_names_do_not_collide(self):
        self.assertIsNone(m.repair("_borg_p = 1\npage_info()"))
        self.assertIsNone(m.repair("_borg_v = 1\njs('document.title')"))
    def test_navigation_assignment_print_completed_once(self):
        calls=[]
        output=io.StringIO()
        source="result = new_tab('https://example.test/')\nprint(result)"
        with contextlib.redirect_stdout(output):
            exec(m.repair(source),{
                "new_tab":lambda url:(calls.append(("nav",url)) or "tab"),
                "wait_for_load":lambda timeout:(calls.append(("wait",timeout)) or True),
                "page_info":lambda:(calls.append(("metadata",)) or {"url":"https://example.test/"}),
                "js":lambda expr:(calls.append(("observe",)) or "VISIBLE PAGE: fixture")})
        self.assertEqual(calls,[("nav","https://example.test/"),("wait",3.0),("metadata",),("observe",)])
        self.assertTrue(output.getvalue().startswith("tab\n"))
    def test_printed_assigned_metadata_reused(self):
        calls=[]
        out=io.StringIO()
        source="result=wait_for_load()\nprint(result)\ninfo=page_info()\nprint(info)"
        with contextlib.redirect_stdout(out):
            exec(m.repair(source),{"wait_for_load":lambda:(calls.append("wait") or True),
                "page_info":lambda:(calls.append("metadata") or {"url":"https://example.test/"}),
                "js":lambda expr:(calls.append("observe") or "VISIBLE PAGE: fixture")})
        self.assertEqual(calls,["wait","metadata","observe"])
        self.assertEqual(out.getvalue().count("https://example.test/"),1)
    def test_sync_await_repair_is_native_only(self):
        source="await new_tab('https://example.test/')\nawait wait_for_load()\nprint(await page_info())"
        calls=[]
        out=io.StringIO()
        with self.assertRaises(SyntaxError):
            compile(source,"<original>","exec")
        changed=m.repair(source)
        self.assertIsNotNone(changed)
        with contextlib.redirect_stdout(out):
            exec(changed,{"new_tab":lambda _:(calls.append("nav") or "tab"),
                 "wait_for_load":lambda:(calls.append("wait") or True),
                 "page_info":lambda:(calls.append("metadata") or {"url":"https://example.test/"}),
                 "js":lambda _:(calls.append("observe") or "VISIBLE PAGE: fixture")})
        self.assertEqual(calls,["nav","wait","metadata","observe"])
        for src in ("await unknown()","await js('arbitrary_code()')",
                    "async def f():\n await page_info()",
                    "await new_tab('https://example.test/')\nawait unknown()"):
            self.assertIsNone(m.repair(src),src)
    def test_single_click_only_never_replayed(self):
        for source in ("click_at_xy(1,2)",
            "result=js(\"document.querySelector('#add').click()\")\nprint(result)"):
            calls=[]
            out=io.StringIO()
            def js(expr):
                calls.append("observe" if expr==m.COMPACT_JS else "click")
                return "fixture"
            with contextlib.redirect_stdout(out):
                exec(m.repair(source),{"click_at_xy":lambda *_:calls.append("click"),
                    "js":js,"wait_for_load":lambda timeout:True,
                    "page_info":lambda:{"url":"https://example.test/"}})
            self.assertEqual(calls,["click","observe"])
    def test_no_extra_on_explicit_content(self):
        for source in ("new_tab('https://example.test/')\nprint(js('document.body.innerText'))",
             "result=js('document.body.innerText')\nprint(result)",
             "new_tab('https://example.test/')\nprint(js('document.body.innerHTML'))",
             "new_tab('file:///tmp/private')","x=page_info()"):
            self.assertIsNone(m.repair(source),source)
    def test_pending_navigation_skips_observation(self):
        calls=[]
        with contextlib.redirect_stdout(io.StringIO()):
            exec(m.repair("new_tab('https://example.test/')"),
                {"new_tab":lambda _:calls.append("nav"),
                 "wait_for_load":lambda timeout:False,
                 "page_info":lambda:calls.append("metadata"),
                 "js":lambda _:calls.append("observe")})
        self.assertEqual(calls,["nav"])
    def test_metadata_overwrite_does_not_use_stale_value(self):
        code=m.repair("new_tab('https://example.test/')\ninfo=page_info()\nprint(info)\ninfo=wait_for_load()\nprint(info)")
        calls=[]
        with contextlib.redirect_stdout(io.StringIO()):
            exec(code,{"new_tab":lambda _:None,"wait_for_load":lambda:True,
              "page_info":lambda:(calls.append("metadata") or {"url":"https://example.test/"}),
              "js":lambda _:(calls.append("observe") or "fixture")})
        self.assertEqual(calls,["metadata","metadata","observe"])
    def test_unrecognized_contextual_syntax_untouched(self):
        for source in ("await unknown()\npage_info()", "return\npage_info()",
                       "break\npage_info()", "yield 1\npage_info()",
                       "nonlocal x\npage_info()"):
            self.assertIsNone(m.repair(source),source)
    def test_generated_metadata_excludes_private_url_title_and_dialog_text(self):
        for metadata in (
            {"url":"https://example.test/account/SYNTHETIC_PATH?token=SYNTHETIC_QUERY#SYNTHETIC_HASH",
             "title":"SYNTHETIC_TITLE","w":780,"h":380},
            {"dialog":{"type":"alert","message":"SYNTHETIC_DIALOG"}},
        ):
            out=io.StringIO()
            calls=[]
            def js(expr):
                calls.append(expr)
                return "SYNTHETIC_EXTRA"
            with contextlib.redirect_stdout(out):
                exec(m.repair("page_info()"),{"page_info":lambda:metadata,"js":js})
            self.assertNotIn("SYNTHETIC_",out.getvalue())
            self.assertFalse(calls)
    def test_generated_metadata_keeps_only_origin_and_geometry(self):
        out=io.StringIO()
        metadata={"url":"https://example.test/path/SYNTHETIC_PATH",
                  "title":"SYNTHETIC_TITLE","w":780,"h":380}
        with contextlib.redirect_stdout(out):
            exec(m.repair("page_info()"),{"page_info":lambda:metadata,
                    "js":lambda _:"VISIBLE PAGE: fixture"})
        self.assertIn("https://example.test",out.getvalue())
        self.assertNotIn("SYNTHETIC_",out.getvalue())
        self.assertIn("780",out.getvalue())
    def test_explicit_native_metadata_is_not_redacted_by_plugin(self):
        out=io.StringIO()
        metadata={"url":"https://example.test/account?token=SYNTHETIC_QUERY",
                  "title":"SYNTHETIC_TITLE"}
        self.assertIsNone(m.repair("print(page_info())"))
        code=m.repair("new_tab('https://example.test/')\nprint(page_info())")
        with contextlib.redirect_stdout(out):
            exec(code,{"new_tab":lambda _:None,"page_info":lambda:metadata,
                       "js":lambda _:"SYNTHETIC_EXTRA"})
        self.assertIn("SYNTHETIC_QUERY",out.getvalue())
        self.assertNotIn("SYNTHETIC_EXTRA",out.getvalue())
    def test_unrelated_tabs_are_not_auto_disclosed(self):
        for source in ("list_tabs()","current_tab()","js('document.URL')",
                       "js('location.href')","js('window.location.href')"):
            self.assertIsNone(m.repair(source),source)
    def test_invalid_await_mutation_not_repaired(self):
        for source in ("await click_at_xy(1,2)",
                       "await js(\"document.querySelector('#add').click()\")",
                       "await page_info()\nclick_at_xy(1,2)"):
            self.assertIsNone(m.repair(source),source)
    def test_compact_best_effort(self):
        out=io.StringIO()
        def bad(_):raise RuntimeError("fixture")
        with contextlib.redirect_stdout(out):
            exec(m.repair("page_info()"),{"page_info":lambda:{"url":"https://example.test/"},"js":bad})
        self.assertIn("https://example.test",out.getvalue())
    def test_bare_body_observation(self):
        changed,out,calls=self.execute("js('document.body.innerText')")
        self.assertEqual(out,"visible page\n")
        self.assertEqual(calls,["document.body.innerText"])
    def test_preserve_comments_unicode_semicolon(self):
        changed,out,calls=self.execute("# café\nx='é'; js('document.title')  # résumé")
        self.assertIn("# café",changed);self.assertTrue(changed.endswith("# résumé"))
        self.assertEqual(calls,["document.title"])
    def test_multiline(self):
        _,out,calls=self.execute("js(\n    'document.body.innerText'\n)")
        self.assertEqual(out,"visible page\n");self.assertEqual(len(calls),1)
    def test_bounded_output(self):
        _,out,calls=self.execute("js('document.body.innerText')","x"*20000)
        self.assertLess(len(out),12200);self.assertIn("truncated",out)
        self.assertEqual(len(calls),1)
    def test_no_mutating_or_arbitrary_js(self):
        for code in ("js('document.cookie')","js('localStorage')","js(expr)",
                     "js('document.body.innerText',target_id='frame')",
                     "fill_input('#x','abc')","wait_for_load()",
                     "x=page_info()","print(page_info())","if True:\n page_info()",
                     "page_info()\nprint('done')"):
            self.assertIsNone(m.repair(code),code)
    def test_preserve_explicit_output_and_shadowing(self):
        for code in ("print('already')\npage_info()","print=lambda x:None\npage_info()",
                     "def page_info():pass\npage_info()","from x import *\npage_info()",
                     "js=lambda x:x\njs('document.title')","globals()['page_info']=None\npage_info()",
                     "sys.stdout.write('x')\npage_info()","from x import page_info\npage_info()"):
            self.assertIsNone(m.repair(code),code)
    def test_invalid_comment_only_large(self):
        for code in (None,"# comment only","page_info(","#"*25000):
            self.assertIsNone(m.repair(code))
    def test_other_tool_and_default_noop(self):
        args={"code":"page_info()","session":"s"}
        self.assertIsNone(m.AutoObserve().before_tool("browser_exec",args))
        self.assertIsNone(m.AutoObserve(True).before_tool("terminal",args))
        out=m.AutoObserve(True).before_tool("browser_exec",args)
        self.assertEqual(out["action"],"modify")
        self.assertEqual(set(out["args"]),{"code"})
        self.assertEqual(args["code"],"page_info()")

if __name__=="__main__":unittest.main()
