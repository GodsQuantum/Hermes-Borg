"""Owner-configured prospective reminders: boundaries, durability, and wire isolation."""
import concurrent.futures
import copy
from pathlib import Path
import tempfile
import unittest

from intent_cue import IntentCue, parse_rules

NOW = 1796300000
RULE = dict(id="release-check", platform="telegram", session_id="fixture-session",
            sender_id="fixture-owner", terms=["release", "rollback"],
            reminder="Confirm the rollback owner.", expires_at="2026-12-10T00:00:00Z",
            cooldown_seconds=60, max_attempts=2)
IDS = dict(session_id="fixture-session", sender_id="fixture-owner",
           platform="telegram", task_id="fixture-task", turn_id="turn-1",
           parent_session_id="")
TEXT = "Discuss the release and rollback."
WIRE = {"model":"fixture","messages":[{"role":"system","content":"System unchanged"},
                                    {"role":"user","content":TEXT}]}


class CueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/"cue.sqlite3"
        self.now = NOW
        self.rules = parse_rules([RULE])
        self.engine = self.new_engine()

    def new_engine(self, rules=None):
        return IntentCue(self.rules if rules is None else rules,
                         lambda:self.path, clock=lambda:self.now)

    def start(self, engine=None, text=TEXT, **overrides):
        (engine or self.engine).before_turn(user_message=text, **(IDS|overrides))

    def apply(self, engine=None, request=None, **overrides):
        return (engine or self.engine).rewrite(request=copy.deepcopy(WIRE if request is None else request),
                    api_mode="chat_completions", **(IDS|overrides))

    def test_exact_scope_terms_and_no_disk_on_nonmatch(self):
        for changes, text in [
            ({"sender_id":"other"},TEXT), ({"sender_id":""},TEXT),
            ({"session_id":"other"},TEXT), ({"platform":"cron"},TEXT),
            ({"parent_session_id":"parent"},TEXT), ({"turn_id":""},TEXT),
            ({}, "Pre-releaseable and rollback"), ({}, "Release only."),
            ({}, [{"type":"text","text":TEXT}]), ({}, "x"*16001+TEXT),
        ]:
            with self.subTest(changes=changes):
                engine=self.new_engine()
                self.start(engine,text,**changes)
                self.assertIsNone(self.apply(engine,**changes))
        self.assertFalse(self.path.exists())

    def test_wire_only_and_same_turn_retry(self):
        original=copy.deepcopy(WIRE)
        self.start()
        self.assertFalse(self.path.exists())
        a=self.apply()
        self.assertIn(RULE["reminder"],a["request"]["messages"][-1]["content"])
        self.assertIn("not authorization",a["request"]["messages"][-1]["content"])
        self.assertEqual(a["request"]["messages"][0],WIRE["messages"][0])
        self.assertEqual(WIRE,original)
        self.assertEqual(a,self.apply())
        self.start(turn_id="turn-2")
        self.assertIsNone(self.apply(turn_id="turn-2"))
        self.assertIsNone(self.apply(turn_id="unrelated"))

    def test_anchor_and_unsupported_mode_do_not_consume(self):
        self.start()
        self.assertIsNone(self.engine.rewrite(request=WIRE,api_mode="codex_responses",**IDS))
        self.assertIsNone(self.apply(request={"messages":[{"role":"user","content":"Another request"}]}))
        self.assertFalse(self.path.exists())
        self.assertIsNotNone(self.apply(request={"messages":[{"role":"user","content":TEXT+"\n\nRecall context"}]}))

    def test_durable_cooldown_budget_and_replayed_turn(self):
        self.start();self.assertIsNotNone(self.apply())
        second=self.new_engine()
        self.start(second);self.assertIsNone(self.apply(second))
        self.start(second,turn_id="turn-2");self.assertIsNone(self.apply(second,turn_id="turn-2"))
        self.now+=61
        self.start(second,turn_id="turn-3");self.assertIsNotNone(self.apply(second,turn_id="turn-3"))
        self.now+=61
        third=self.new_engine()
        self.start(third,turn_id="turn-4");self.assertIsNone(self.apply(third,turn_id="turn-4"))

    def test_same_turn_different_task_cannot_rearm(self):
        self.start();self.assertIsNotNone(self.apply())
        self.now+=61
        second=self.new_engine()
        self.start(second,task_id="new-task")
        self.assertIsNone(self.apply(second,task_id="new-task"))
        self.start(second,turn_id="turn-2")
        self.assertIsNotNone(self.apply(second,turn_id="turn-2"))

    def test_expiry_during_retry(self):
        self.start();self.assertIsNotNone(self.apply())
        self.now+=86400*30
        self.assertIsNone(self.apply())

    def test_expired_and_cancelled(self):
        self.now+=86400*30
        self.start();self.assertIsNone(self.apply());self.assertFalse(self.path.exists())
        self.now=NOW
        empty=self.new_engine(())
        self.start(empty);self.assertIsNone(self.apply(empty))

    def test_invalid_config_and_literal_unicode(self):
        for row in [RULE|{"id":"bad/thing"},RULE|{"terms":[]},
                    RULE|{"max_attempts":True},RULE|{"expires_at":"never"},
                    RULE|{"session_id":"*"},RULE|{"platform":"api_server"},
                    RULE|{"cooldown_seconds":-1},RULE|{"sender_id":""}]:
            with self.subTest(row=row):
                with self.assertRaises(ValueError):parse_rules([row])
        with self.assertRaises(ValueError):parse_rules([RULE,RULE])
        engine=self.new_engine(parse_rules([RULE|{"terms":["ÉCHÉANCE","projet"]}]))
        text="Le PROJET, son e\u0301che\u0301ance."
        self.start(engine,text=text)
        self.assertIsNotNone(self.apply(engine,request={"messages":[{"role":"user","content":text}]}))

    def test_concurrent_instances_one_attempt(self):
        engines=[self.new_engine() for _ in range(8)]
        for engine in engines:self.start(engine)
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            outcomes=list(pool.map(self.apply,engines))
        self.assertEqual(sum(r is not None for r in outcomes),1)

    def test_ledger_contains_no_raw_identifiers_or_reminders(self):
        import os
        self.start();self.assertIsNotNone(self.apply())
        raw=self.path.read_bytes()
        for value in (RULE["id"],RULE["reminder"],RULE["session_id"],RULE["sender_id"],IDS["turn_id"]):
            self.assertNotIn(value.encode(),raw)
        if os.name!="nt":
            self.assertEqual(self.path.stat().st_mode & 0o777,0o600)

    def test_profile_ledgers_are_independent(self):
        self.start();self.assertIsNotNone(self.apply())
        other=IntentCue(self.rules,lambda:Path(self.tmp.name)/"other.sqlite3",clock=lambda:self.now)
        self.start(other);self.assertIsNotNone(self.apply(other))

    def test_storage_error_fails_open_without_reminder(self):
        self.path.mkdir()
        self.start()
        self.assertIsNone(self.apply())


class RegistrationTests(unittest.TestCase):
    def test_disabled_invalid_and_redacted_rules_register_no_middleware(self):
        import importlib.util
        import sys
        root = Path(__file__).resolve().parents[1]
        name = "fixture_borg_registration"
        spec = importlib.util.spec_from_file_location(name, root/"__init__.py",
                   submodule_search_locations=[str(root)])
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        try:
            spec.loader.exec_module(mod)
            class Context:
                def __init__(self, settings):
                    self.settings = settings
                    self.middleware = []
                def get_config(self, key, default=None):
                    return self.settings.get(key, default)
                def register_hook(self, *args):
                    pass
                def register_middleware(self, *args):
                    self.middleware.append(args)
                def redact_text(self, text, force=False):
                    self.assert_forced = force
                    return "[redacted]"
            for settings in ({},
                             {"intent_cues_enabled":True,"intent_cues":[{}]},
                             {"intent_cues_enabled":True,"intent_cues":[]},
                             {"intent_cues_enabled":True,"intent_cues":[RULE]}):
                with self.subTest(settings=settings):
                    ctx=Context(settings)
                    mod.register(ctx)
                    self.assertEqual(ctx.middleware,[])
            self.assertTrue(ctx.assert_forced)
        finally:
            for key in list(sys.modules):
                if key == name or key.startswith(name+"."):
                    sys.modules.pop(key,None)


if __name__=="__main__":
    unittest.main()
