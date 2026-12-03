"""Exact-revision staging and feature-ablation verdict regression tests."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from qa_source import stage_core
from bench_contextpack import summarize


class SourceTests(unittest.TestCase):
    def test_verified_archive_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            repo=root/"repo";repo.mkdir()
            src=root/"archive";src.mkdir()
            dst=root/"out";dst.mkdir()
            def git(*args):
                return subprocess.check_output(["git","-C",str(repo),*args],stderr=subprocess.DEVNULL,text=True).strip()
            git("init","-q")
            (repo/"fixture.txt").write_bytes(b"first\nsecond\n")
            git("add","fixture.txt")
            git("-c","user.name=Fixture","-c","user.email=fixture","commit","-qm","fixture")
            expected=git("rev-parse","HEAD")
            (src/"fixture.txt").write_bytes(b"first\r\nsecond\r\n")
            (src/"untracked.txt").write_text("excluded")
            with patch.dict(os.environ,{"QA_CORE_REF":"HEAD","QA_SOURCE_DIR":str(src)}):
                self.assertEqual(stage_core(repo,dst),expected)
                self.assertEqual((dst/"fixture.txt").read_bytes(),b"first\nsecond\n")
                self.assertFalse((dst/"untracked.txt").exists())
                (dst/"fixture.txt").unlink()
                (src/"fixture.txt").write_bytes(b"changed")
                with self.assertRaisesRegex(ValueError,"blob mismatch"):
                    stage_core(repo,dst)

    def test_nested_runtime_mountpoints(self):
        from qa_source import prepare_nested_mountpoints
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            repo=root/"repo";repo.mkdir()
            staged=root/"staged";staged.mkdir()
            runtime=repo/".venv"
            runtime.mkdir()
            (runtime/"private-data").write_text("not copied")
            prepare_nested_mountpoints(repo,staged,runtime,runtime/"python",root/"external")
            self.assertTrue((staged/".venv").is_dir())
            self.assertEqual(list((staged/".venv").iterdir()),[])
            self.assertFalse((staged/"external").exists())
            self.assertTrue((runtime/"private-data").is_file())

    def test_nested_mount_cannot_cover_source_or_follow_symlink(self):
        from qa_source import prepare_nested_mountpoints
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            repo=root/"repo";repo.mkdir()
            staged=root/"staged";staged.mkdir()
            (staged/"tracked").mkdir()
            (staged/"tracked"/"file").write_text("tracked")
            (staged/"link").symlink_to(root,target_is_directory=True)
            for path in (repo/"tracked",repo/"link"/"mount",repo):
                with self.assertRaises(ValueError):
                    prepare_nested_mountpoints(repo,staged,path)
            self.assertFalse((root/"mount").exists())

    def test_verdicts(self):
        def report(live=True, same=False, passed=True, unscored=False):
            arms={}
            for arm in ("native","borg","contextpack"):
                candidate=arm=="contextpack"
                row={"utf8_bytes":100 if not candidate or same else 80,
                     "equivalent":True,"byte_identical_to_native":not candidate or same}
                if live:
                    row.update(input_tokens=80 if candidate and not same else 100,output_tokens=10,
                               passed=passed if candidate else True)
                    if candidate and unscored:row.pop("passed")
                arms[arm]={"fixture":row}
            return {"live":live,"arms":arms}
        self.assertEqual(summarize(report())["verdict"],"observed_gain")
        self.assertEqual(summarize(report(live=False))["verdict"],"structural_gain_only")
        self.assertEqual(summarize(report(same=True))["verdict"],"redundancy_candidate")
        self.assertEqual(summarize(report(passed=False))["verdict"],"regression_or_inconclusive")
        self.assertEqual(summarize(report(unscored=True))["verdict"],"inconclusive")


if __name__=="__main__":
    unittest.main()
