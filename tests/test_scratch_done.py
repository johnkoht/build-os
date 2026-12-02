"""bin/scratch-done: removes only an agent's own scratch; every refusal has a sabotage check.

Safe-path tests make unique fake project dirs under the real /private/tmp/claude-<uid>/ and remove them.
Sabotage tests run a patched copy of the script against a FAKE root in a temp dir, so a removed guard can
only ever delete test fixtures, never the real Claude root. A sabotage test goes red (the guarded input is
removed) when its guard is taken out, which is the proof the guard is what refuses it.
"""
import base64
import hashlib
import os
from pathlib import Path
import shutil
import site
import stat
import subprocess
import sys
import tempfile
import unittest
import uuid

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "bin" / "scratch-done"
UID = os.getuid()
CLAUDE = Path(f"/private/tmp/claude-{UID}")
HAND_MADE_SHA = "389a0a77a81e97b6e39f823d808885d4c07ca95cdd6f8c69f7e0194836611efd"
GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t",
           "GIT_AUTHOR_EMAIL": "t@example.test", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.test"}


def run(script, *args, env=None, cwd=None):
    full = {k: v for k, v in os.environ.items() if k not in ("TMPDIR", "CDPATH")}
    full.update(env or {})
    for key in [k for k, v in full.items() if v is None]:
        del full[key]
    return subprocess.run(["bash", str(script), *args], env=full, cwd=cwd, text=True, capture_output=True)


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, env={**os.environ, **GIT_ENV})


def make_worktree(repo, wt):
    repo.mkdir(parents=True)
    git("init", "-q", cwd=repo)
    (repo / "f").write_text("x")
    git("add", "f", cwd=repo)
    git("commit", "-q", "-m", "init", cwd=repo)
    git("worktree", "add", "-q", str(wt), "-b", "b" + uuid.uuid4().hex[:6], cwd=repo)


@unittest.skipUnless(CLAUDE.parent.is_dir() and sys.platform == "darwin", "needs /private/tmp (macOS)")
class RealRootTests(unittest.TestCase):
    def setUp(self):
        CLAUDE.mkdir(exist_ok=True)
        self.project = CLAUDE / ("test-scratch-done-" + uuid.uuid4().hex[:8])
        self.session = self.project / "session"
        self.pad = self.session / "scratchpad"
        self.pad.mkdir(parents=True)
        self.addCleanup(self.cleanup)
        self.outside = Path(tempfile.mkdtemp(prefix="sd outside ")).resolve()
        self.addCleanup(shutil.rmtree, self.outside, True)

    def cleanup(self):
        for dirpath, dirs, _ in os.walk(self.project):
            for name in dirs:
                os.chmod(os.path.join(dirpath, name), 0o700)
        shutil.rmtree(self.project, True)

    def test_removes_child_and_reports_size(self):
        d = self.pad / "review copy"
        (d / "sub").mkdir(parents=True)
        (d / "sub" / "f").write_text("data")
        r = run(SCRIPT, str(d))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("removed", r.stdout)
        self.assertFalse(d.exists())
        self.assertTrue(self.pad.exists())

    def test_path_with_spaces_and_several_args(self):
        a, b = self.pad / "a b  c", self.pad / "d"
        a.mkdir(); b.mkdir()
        r = run(SCRIPT, str(a), str(b))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertFalse(a.exists() or b.exists())

    def test_shared_scratch_root_child_removed(self):
        shared = self.project.parent / ("scratch-test-" + uuid.uuid4().hex[:8])
        d = shared / "copy"
        d.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, shared, True)
        self.assertEqual(run(SCRIPT, str(d)).returncode, 0)
        self.assertFalse(d.exists())
        # the shared root itself is refused
        r = run(SCRIPT, str(shared))
        self.assertEqual(r.returncode, 1)
        self.assertTrue(shared.exists())

    def refused(self, target, **kw):
        r = run(SCRIPT, str(target), **kw)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("refused", r.stdout)
        self.assertTrue(Path(target).exists())
        return r

    def test_refuses_scratchpad_session_project_and_claude_root(self):
        for t in (self.pad, self.session, self.project, CLAUDE):
            self.refused(t)
        self.assertTrue(CLAUDE.exists())

    def test_refuses_symlink_out_of_roots(self):
        (self.outside / "keep").write_text("x")
        link = self.pad / "link"
        link.symlink_to(self.outside)
        self.refused(link)
        self.assertTrue((self.outside / "keep").exists())

    def test_refuses_dotdot_back_to_a_root(self):
        (self.pad / "x").mkdir()
        self.refused(self.pad / "x" / ".." / "..")  # session dir
        self.refused(self.pad / "x" / "..")  # scratchpad
        self.assertTrue((self.pad / "x").exists())

    def test_refuses_empty_path(self):
        r = run(SCRIPT, "", cwd=self.pad / ".." / "scratchpad")
        self.assertEqual(r.returncode, 1)
        self.assertIn("refused", r.stdout)

    def test_missing_dir_fails(self):
        r = run(SCRIPT, str(self.pad / "nope"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("no such dir", r.stdout)

    def test_refuses_nested_linked_worktree_but_removes_plain_clone(self):
        d = self.pad / "holder"
        d.mkdir()
        repo = self.outside / "repo"
        make_worktree(repo, d / "deep" / "wt")
        r = self.refused(d)
        self.assertIn("worktree", r.stdout)
        self.assertTrue((d / "deep" / "wt" / ".git").is_file())
        clone = self.pad / "clone"
        subprocess.run(["git", "clone", "-q", str(repo), str(clone)], check=True, capture_output=True,
                       env={**os.environ, **GIT_ENV})
        self.assertTrue((clone / ".git").is_dir())
        r = run(SCRIPT, str(clone))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertFalse(clone.exists())

    def test_tmpdir_unset_refuses_system_temp_child(self):
        (self.outside / "c").mkdir()
        self.refused(self.outside / "c")  # TMPDIR unset by run()

    def test_tmpdir_system_dirs_refused(self):
        d = Path("/private/tmp") / ("sd-test-" + uuid.uuid4().hex[:8])
        d.mkdir()
        self.addCleanup(shutil.rmtree, d, True)
        self.refused(d, env={"TMPDIR": "/tmp"})
        self.refused(d, env={"TMPDIR": "/private/tmp"})

    def test_tmpdir_home_and_above_home_refused(self):
        home = self.outside / "home"
        child = home / "work"
        child.mkdir(parents=True)
        self.refused(child, env={"TMPDIR": str(home), "HOME": str(home)})
        self.refused(child, env={"TMPDIR": str(self.outside), "HOME": str(home)})

    def test_tmpdir_under_home_refused(self):
        home = self.outside / "home"
        tmp = home / "code" / "tmp"
        child = tmp / "repo"
        child.mkdir(parents=True)
        self.refused(child, env={"TMPDIR": str(tmp), "HOME": str(home)})
        self.refused(child, env={"TMPDIR": str(home / "code"), "HOME": str(home)})

    def test_refuses_qa_tree_components(self):
        for name in ("line-88-tools", "qa-pr-1"):
            d = self.pad / name
            (d / "x").mkdir(parents=True)
            self.refused(d)
            self.refused(d / "x")
        # a name that merely contains the text is fine
        ok = self.pad / "squad-copy"
        ok.mkdir()
        self.assertEqual(run(SCRIPT, str(ok)).returncode, 0)

    def test_no_arguments_prints_usage_and_exits_2(self):
        r = run(SCRIPT)
        self.assertEqual(r.returncode, 2)
        self.assertIn("usage", r.stderr)

    def test_tmpdir_inside_claude_root_refused(self):
        self.refused(self.session, env={"TMPDIR": str(self.project)})

    def test_valid_tmpdir_child_removed(self):
        tmp = self.outside / "tmpdir"
        d = tmp / "work"
        d.mkdir(parents=True)
        (self.outside / "elsewhere").mkdir()
        r = run(SCRIPT, str(d), env={"TMPDIR": str(tmp), "HOME": str(self.outside / "elsewhere")})
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertFalse(d.exists())
        self.assertTrue(tmp.exists())

    def test_cdpath_does_not_change_outcome(self):
        d = self.pad / "viaCdpath"
        d.mkdir()
        r = run(SCRIPT, "viaCdpath", env={"CDPATH": str(self.pad)}, cwd=self.outside)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("no such dir", r.stdout)
        self.assertTrue(d.exists())
        # an absolute path with CDPATH set still works and prints one clean line
        r = run(SCRIPT, str(d), env={"CDPATH": str(self.pad)}, cwd=self.outside)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(len(r.stdout.strip().splitlines()), 1, r.stdout)
        self.assertFalse(d.exists())

    def test_failed_removal_is_not_reported_as_success(self):
        d = self.pad / "stuck"
        (d / "locked").mkdir(parents=True)
        (d / "locked" / "f").write_text("x")
        os.chmod(d / "locked", stat.S_IRUSR | stat.S_IXUSR)  # rm cannot unlink f
        r = run(SCRIPT, str(d))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("failed", r.stdout)
        self.assertNotIn("removed", r.stdout)
        self.assertTrue(d.exists())


class SabotageTests(unittest.TestCase):
    """Take each guard out of a copy aimed at a fake root; the guarded input must then be deleted."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="sd sabotage ")).resolve()
        self.addCleanup(self.cleanup)
        self.fake = self.tmp / "claude-root"
        self.pad = self.fake / "proj" / "sess" / "scratchpad"
        self.pad.mkdir(parents=True)
        self.text = SCRIPT.read_text()
        self.fake_line = f'base="{self.fake}"'
        self.assertIn('base="/private/tmp/claude-$uid"', self.text)

    def cleanup(self):
        for dirpath, dirs, _ in os.walk(self.tmp):
            for name in dirs:
                os.chmod(os.path.join(dirpath, name), 0o700)
        shutil.rmtree(self.tmp, True)

    def script(self, old=None, new=None, name="sab", extra=None):
        text = self.text.replace('base="/private/tmp/claude-$uid"', self.fake_line)
        if old is not None:
            pairs = [(old, new)] + list(extra or [])
            for o, n in pairs:
                self.assertEqual(text.count(o), 1, f"guard text not unique/found: {o}")
                text = text.replace(o, n)
        path = self.tmp / name
        path.write_text(text)
        return path

    def check(self, target, old, new, env=None, expect_gone=True, extra=None, **kw):
        # intact copy (fake root, no sabotage) refuses; sabotaged copy deletes
        r = run(self.script(name="intact"), str(target), env=env, **kw)
        self.assertEqual(r.returncode, 1, "intact guard should refuse: " + r.stdout)
        self.assertTrue(Path(target).exists())
        r = run(self.script(old, new, extra=extra), str(target), env=env, **kw)
        self.assertEqual(r.returncode, 0 if expect_gone else r.returncode, r.stdout)
        self.assertFalse(Path(target).exists(), "sabotaged copy should have deleted it (guard was effective): " + r.stdout)

    def test_sabotage_roots_whitelist(self):
        out = self.tmp / "elsewhere"; out.mkdir()
        self.check(out, '[ -n "$where" ] ||', 'true ||')

    def test_sabotage_scratchpad_itself(self):
        self.check(self.pad, '"$base"/*/*/scratchpad/?*)', '"$base"/*/*/scratchpad*)')

    def test_sabotage_session_dir(self):
        self.check(self.pad.parent, '"$base"/*/*/scratchpad/?*)', '"$base"/*/*)')

    def test_sabotage_claude_root_itself(self):
        self.check(self.fake, '"$base"/*/*/scratchpad/?*)', '"$base"*)')

    def test_sabotage_symlink_out(self):
        out = self.tmp / "elsewhere"; out.mkdir()
        link = self.pad / "link"; link.symlink_to(out)
        # without the roots guard the resolved target (outside) is deleted
        r = run(self.script(), str(link))
        self.assertEqual(r.returncode, 1); self.assertTrue(out.exists())
        run(self.script('[ -n "$where" ] ||', 'true ||'), str(link))
        self.assertFalse(out.exists())

    def test_sabotage_dotdot(self):
        (self.pad / "x").mkdir()
        self.check(self.pad / "x" / ".." / "..", '"$base"/*/*/scratchpad/?*)', '"$base"/*/*)')

    # No sabotage test for the empty-path guard: on the bash 3.2 that macOS ships, `cd -- ""` fails
    # (so "no such dir" already refuses), and on bashes where it is a no-op that stays in cwd the guard
    # is what stops an empty argument deleting the current directory. It is defence in depth; the
    # intact refusal is covered by RealRootTests.test_refuses_empty_path.

    def test_sabotage_worktree(self):
        d = self.pad / "holder"; d.mkdir()
        make_worktree(self.tmp / "repo", d / "wt")
        self.check(d, '[ -z "$g" ] ||', 'true ||')

    def test_sabotage_tmpdir_system(self):
        d = Path("/private/tmp") / ("sd-sab-" + uuid.uuid4().hex[:8]); d.mkdir()
        self.addCleanup(shutil.rmtree, d, True)
        self.check(d, 'case "$tmp_root" in / | /tmp | /private/tmp) tmp_ok=0 ;; esac',
                   ':', env={"TMPDIR": "/tmp"})

    def test_sabotage_tmpdir_home(self):
        home = self.tmp / "home"; (home / "work").mkdir(parents=True)
        # the above-home and under-home guards also cover TMPDIR == HOME, so all three come out together
        self.check(home / "work", '[ "$tmp_root" = "$home_real" ] && tmp_ok=0', ':',
                   env={"TMPDIR": str(home), "HOME": str(home)},
                   extra=[('case "$home_real/" in "$tmp_root"/*) tmp_ok=0 ;; esac', ':'),
                          ('case "$tmp_root/" in "$home_real"/*) tmp_ok=0 ;; esac', ':')])

    def test_sabotage_tmpdir_above_home(self):
        home = self.tmp / "home2"; home.mkdir()
        target = self.tmp / "sibling"; target.mkdir()
        self.check(target, 'case "$home_real/" in "$tmp_root"/*) tmp_ok=0 ;; esac', ':',
                   env={"TMPDIR": str(self.tmp), "HOME": str(home)})

    def test_sabotage_tmpdir_unset(self):
        # TMPDIR unset means no TMPDIR root: make the script believe /elsewhere is a root
        out = self.tmp / "elsewhere"; out.mkdir()
        self.check(out, 'tmp_root=""\ntmp_ok=0', f'tmp_root="{self.tmp}"\ntmp_ok=1')

    def test_sabotage_tmpdir_inside_claude_root(self):
        self.check(self.pad.parent, 'case "$tmp_root/" in "$base"/*) tmp_ok=0 ;; esac', ':',
                   env={"TMPDIR": str(self.fake / "proj")})

    def test_sabotage_tmpdir_under_home(self):
        home = self.tmp / "home3"
        tmp = home / "code" / "tmp"
        child = tmp / "repo"
        child.mkdir(parents=True)
        # TMPDIR is below HOME (not equal, not above): only the under-home guard refuses it
        self.check(child, 'case "$tmp_root/" in "$home_real"/*) tmp_ok=0 ;; esac', ':',
                   env={"TMPDIR": str(tmp), "HOME": str(home)})

    def test_sabotage_qa_tree(self):
        d = self.pad / "qa-pr-1"
        d.mkdir()
        self.check(d, 'case "$p" in */line-*|*/qa-*) echo "scratch-done: refused (QA tree): $p"; status=1; continue ;; esac', ':')
        d2 = self.pad / "line-88-tools"
        d2.mkdir()
        self.check(d2, 'case "$p" in */line-*|*/qa-*) echo "scratch-done: refused (QA tree): $p"; status=1; continue ;; esac', ':')

    def test_sabotage_usage(self):
        r = run(self.script('[ "$#" -gt 0 ] || { echo "usage: scratch-done <dir>..." >&2; exit 2; }', ':'))
        self.assertEqual(r.returncode, 0, "without the usage guard a bare call silently succeeds")
        self.assertEqual(run(self.script(name="intact")).returncode, 2)

    def test_sabotage_cdpath(self):
        d = self.pad / "viaCdpath"; d.mkdir()
        env = {"CDPATH": str(self.pad)}
        r = run(self.script(name="intact"), "viaCdpath", env=env, cwd=self.tmp)
        self.assertEqual(r.returncode, 1); self.assertTrue(d.exists())
        text = self.text.replace('base="/private/tmp/claude-$uid"', self.fake_line).replace(
            'p=$(CDPATH= cd --', 'p=$(cd --')
        bad = self.tmp / "nocdpath"; bad.write_text(text)
        run(bad, "viaCdpath", env=env, cwd=self.tmp)
        self.assertFalse(d.exists())

    def test_sabotage_verify_after_rm(self):
        d = self.pad / "stuck"; (d / "locked").mkdir(parents=True); (d / "locked" / "f").write_text("x")
        os.chmod(d / "locked", stat.S_IRUSR | stat.S_IXUSR)
        r = run(self.script('if [ ! -e "$p" ] && [ ! -L "$p" ]; then', 'if true; then'), str(d))
        self.assertEqual(r.returncode, 0, "sabotaged verify wrongly reports success")
        self.assertIn("removed", r.stdout)
        self.assertTrue(d.exists())


class InstallerAdoptionTests(unittest.TestCase):
    """Installer manages ~/.local/bin/scratch-done against a temp HOME, never the real one."""

    def setUp(self):
        t = tempfile.TemporaryDirectory(prefix="sd install ")
        self.addCleanup(t.cleanup)
        self.base = Path(t.name).resolve()
        self.source = self.base / "source"
        self.source.mkdir()
        for directory in ("bin", "build", "commands", "templates", "adapters"):
            shutil.copytree(ROOT / directory, self.source / directory, ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("install.sh", "AGENTS.md", "CLAUDE.md"):
            shutil.copy2(ROOT / name, self.source / name)
        self.home = self.base / "home"
        self.bin = self.home / "bin"
        self.env = {**os.environ, "HOME": str(self.home), "BUILD_OS_HOME": str(self.home / "core"),
                    "BUILD_OS_CONFIG_HOME": str(self.home / "cfg"), "BUILD_OS_CLAUDE_HOME": str(self.home / "claude"),
                    "BUILD_OS_BIN_HOME": str(self.bin), "BUILD_OS_REPO": str(self.source),
                    "BUILD_OS_PYTHON": sys.executable, "PYTHONDONTWRITEBYTECODE": "1",
                    "CODEX_HOME": str(self.home / "codex"), "PI_CODING_AGENT_DIR": str(self.home / "pi"),
                    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
                    "PYTHONUSERBASE": site.getuserbase()}  # keep the real user site (pyyaml) with a temp HOME
        for key in ("BUILD_OS_LEGACY_MANIFEST", "BUILD_OS_INSTALL_FAIL_AFTER", "BUILD_OS_INSTALL_INTERRUPT_AFTER",
                    "BUILD_OS_INSTALL_FAIL_VALIDATION"):
            self.env.pop(key, None)
        subprocess.run(["git", "init", "-q", str(self.source)], check=True, env=self.env)
        subprocess.run(["git", "-C", str(self.source), "add", "."], check=True, env=self.env)
        self.project = self.base / "proj"
        self.project.mkdir()

    def install(self):
        return subprocess.run(["bash", str(self.source / "install.sh")], cwd=self.project, env=self.env,
                              text=True, capture_output=True)

    def test_fresh_install_links_scratch_done(self):
        r = self.install()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        link = self.bin / "scratch-done"
        self.assertTrue(link.is_symlink())
        self.assertEqual(os.readlink(link), str(self.home / "core" / "bin" / "scratch-done"))

    def test_adopts_exact_hand_made_reference(self):
        reference = Path.home() / ".local/bin/scratch-done"
        if not reference.is_file() or hashlib.sha256(reference.read_bytes()).hexdigest() != HAND_MADE_SHA:
            self.skipTest("reference hand-made helper not present at its known sha on this machine")
        self.bin.mkdir(parents=True)
        shutil.copy2(reference, self.bin / "scratch-done")
        r = self.install()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.bin / "scratch-done").is_symlink())

    def test_adoption_uses_the_known_sha_constant(self):
        # the constant in the installer is the reference sha this suite pins
        self.assertIn(HAND_MADE_SHA, (ROOT / "bin/build-install.py").read_text())

    def test_other_existing_file_stops_as_unowned_conflict(self):
        self.bin.mkdir(parents=True)
        (self.bin / "scratch-done").write_text("#!/bin/sh\necho mine\n")
        r = self.install()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("unowned conflict", r.stderr)
        self.assertEqual((self.bin / "scratch-done").read_text(), "#!/bin/sh\necho mine\n")


if __name__ == "__main__":
    unittest.main()
