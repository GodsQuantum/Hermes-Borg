"""Stage an exact Git core revision without changing the installed checkout.

Normally use git archive. QA_SOURCE_DIR optionally supplies a previously
downloaded official source archive; every tracked blob is verified against
QA_CORE_REF before use. Untracked files, profiles and local settings are never
copied. GitHub archive CRLF conversion is accepted only if its LF form hashes
to the exact Git blob.
"""
from pathlib import Path
import hashlib
import os
import subprocess


def stage_core(repo, destination):
    repo = Path(repo).resolve()
    dst = Path(destination).resolve()
    ref = os.getenv("QA_CORE_REF", "HEAD")
    revision = subprocess.check_output(
        ["git", "-C", str(repo), "rev-parse", "--verify", ref+"^{commit}"],
        text=True,
    ).strip()
    if any(dst.iterdir()):
        raise ValueError("Core staging directory is not empty")
    archive = os.getenv("QA_SOURCE_DIR")
    if not archive:
        with subprocess.Popen(["git","-C",str(repo),"archive",revision],
                              stdout=subprocess.PIPE) as process:
            subprocess.run(["tar","-xf","-","-C",str(dst)],stdin=process.stdout,check=True)
            process.stdout.close()
            if process.wait():
                raise RuntimeError("git archive failed")
        return revision
    source = Path(archive).resolve()
    entries = subprocess.check_output(
        ["git","-C",str(repo),"ls-tree","-r","-z",revision],
        env={**os.environ,"GIT_NO_LAZY_FETCH":"1"},
    )
    for row in entries.split(b"\0"):
        if not row:
            continue
        meta, name = row.split(b"\t",1)
        mode, kind, expected = meta.decode().split()
        rel = Path(os.fsdecode(name))
        src, target = source/rel, dst/rel
        if kind != "blob" or rel.is_absolute() or ".." in rel.parts:
            raise ValueError("Unsupported Git tree entry: "+str(rel))
        if not src.parent.resolve().is_relative_to(source):
            raise ValueError("Source path escapes archive: "+str(rel))
        target.parent.mkdir(parents=True,exist_ok=True)
        if mode=="120000" and src.is_symlink():
            raw=os.fsencode(os.readlink(src))
            link=Path(os.fsdecode(raw))
            if link.is_absolute() or not (target.parent/link).resolve().is_relative_to(dst):
                raise ValueError("Symlink escapes staged source: "+str(rel))
        elif mode in ("100644","100755") and src.is_file() and not src.is_symlink():
            raw=src.read_bytes()
        else:
            raise ValueError("Missing or unexpected archive entry: "+str(rel))
        def blob(data):
            return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
        if blob(raw)!=expected:
            lf=raw.replace(b"\r\n",b"\n")
            if mode=="120000" or blob(lf)!=expected:
                raise ValueError("Source blob mismatch: "+str(rel))
            raw=lf
        if mode=="120000":
            target.symlink_to(os.fsdecode(raw))
        else:
            target.write_bytes(raw)
            target.chmod(0o755 if mode=="100755" else 0o644)
    return revision


def prepare_nested_mountpoints(repo, staged_source, *mounts):
    """Reserve empty directories in the disposable source before its read-only bind.

    A venv inside the checkout is not in git archive. Bubblewrap cannot create
    its mountpoint after the source has been mounted read-only. Never copy
    runtime contents, hide tracked files, or follow a staged symlink.
    """
    repo = Path(repo).resolve()
    root = Path(staged_source).resolve()
    covered = []
    for mount in mounts:
        path = Path(os.path.abspath(mount))
        if not path.is_relative_to(repo):
            continue
        rel = path.relative_to(repo)
        if not rel.parts:
            raise ValueError("Runtime mount would replace the entire core")
        if any(path.is_relative_to(parent) for parent in covered):
            continue
        target = root
        for part in rel.parts:
            target = target / part
            if target.is_symlink() or (target.exists() and not target.is_dir()):
                raise ValueError("Runtime mount intersects a staged source entry: " + str(rel))
            target.mkdir(exist_ok=True)
        if any(target.iterdir()):
            raise ValueError("Runtime mount would hide staged source files: " + str(rel))
        covered.append(path)
