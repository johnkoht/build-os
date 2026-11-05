"""Exercise the real read-only CLI against disposable repositories/worktrees."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "bin/build-boundary"


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="build boundary ")
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.repo, self.work = root / "main", root / "feature"
        self.repo.mkdir()
        self.env = {**os.environ, "HOME": str(root / "home"), "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
        self.git(self.repo, "init", "-b", "main")
        self.git(self.repo, "config", "user.email", "test@example.invalid")
        self.git(self.repo, "config", "user.name", "Test")
        self.relative = Path("plans/example")
        self.artifacts = self.repo / self.relative
        self.artifacts.mkdir(parents=True)
        (self.artifacts / "plan.md").write_text("---\nstatus: in-progress\n---\n")
        (self.artifacts / "prd.json").write_text(json.dumps({"userStories": [{"id": "one", "status": "pending", "passes": False}]}))
        (self.repo / "code").write_text("base\n")
        self.git(self.repo, "add", ".")
        self.git(self.repo, "commit", "-m", "plan artifacts")
        self.base = self.git(self.repo, "rev-parse", "HEAD")
        self.git(self.repo, "worktree", "add", "-b", "feature/example", str(self.work))
        self.artifacts = self.work / self.relative
        (self.artifacts / "plan.md").write_text("---\nstatus: shipped\n---\n")
        (self.artifacts / "prd.json").write_text(json.dumps({"userStories": [{"id": "one", "status": "complete", "passes": True}]}))
        (self.work / "code").write_text("feature\n")
        self.git(self.work, "add", ".")
        self.git(self.work, "commit", "-m", "finalize implementation")
        self.final = self.git(self.work, "rev-parse", "HEAD")
        self.record = self.call("capture", "--base", self.base, "--mainline", "refs/heads/main", "--harness", "claude")
        self.save()

    def git(self, cwd, *args, ok=True):
        result = subprocess.run(["git", "-C", str(cwd), *args], env=self.env, capture_output=True, text=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip() if ok else result

    def call(self, *args, rc=0, plan=None):
        result = subprocess.run([sys.executable, str(CLI), *args, "--plan", str(plan or self.artifacts)], cwd=ROOT, env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, rc, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def save(self):
        (self.artifacts / "merge-boundary.json").write_text(json.dumps(self.record))

    def test_declined_merge_cross_harness_resume_is_read_only(self):
        before = self.git(self.work, "status", "--porcelain")
        result = self.call("inspect")
        self.assertEqual(result["state"], "merge-pending")
        self.assertFalse(result["mergeAuthorized"])
        self.assertFalse(result["rebuild"])
        self.assertEqual(self.git(self.work, "status", "--porcelain"), before)
        self.assertEqual(self.git(self.work, "rev-parse", "HEAD"), self.final)
        # Originating harness is provenance, not a lock on the next adapter.
        for harness in ("codex", "pi"):
            self.record["harness"] = harness
            self.save()
            self.assertEqual(self.call("inspect")["state"], "merge-pending")

    def test_failed_merge_remains_pending(self):
        (self.repo / "code").write_text("main conflict\n")
        self.git(self.repo, "commit", "-am", "main update")
        result = self.git(self.repo, "merge", "--no-ff", "feature/example", ok=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.call("inspect")["state"], "merge-pending")
        self.git(self.repo, "merge", "--abort")

    def test_saved_boundary_handoff_preserves_one_plan_memory_and_original_provenance(self):
        memory = self.work / 'memory/MEMORY.md'
        memory.parent.mkdir()
        memory.write_text('# One project memory\n')
        working = self.artifacts / 'working-memory.md'
        working.write_text('Saved boundary; completed tasks must not rerun.\n')
        # Save the shared artifacts in the fixture finalization, then capture
        # once. Later harnesses inspect the same record rather than relabel it.
        self.git(self.work, 'add', '.')
        self.git(self.work, 'commit', '-m', 'save shared boundary artifacts')
        self.record = self.call('capture', '--base', self.base, '--mainline', 'refs/heads/main', '--harness', 'claude')
        self.save()
        before = {p: p.read_bytes() for p in (memory, working, self.artifacts / 'plan.md', self.artifacts / 'prd.json', self.artifacts / 'merge-boundary.json')}
        for harness in ('claude', 'codex', 'pi'):
            # The shared checker has no harness selector: provenance is immutable.
            result = self.call('inspect')
            self.assertEqual(result['state'], 'merge-pending')
            self.assertFalse(result['rebuild'])
            self.assertFalse(result['mergeAuthorized'])
            self.assertEqual({p: p.read_bytes() for p in before}, before)
        self.assertEqual(json.loads((self.artifacts / 'merge-boundary.json').read_text())['harness'], 'claude')

    def test_confirmed_inclusion_is_terminal_even_after_worktree_removed(self):
        self.git(self.work, "add", ".")
        self.git(self.work, "commit", "-m", "record boundary")
        self.git(self.repo, "merge", "--no-ff", "feature/example", "-m", "merge")
        self.git(self.repo, "worktree", "remove", str(self.work))
        self.assertEqual(self.call("inspect", plan=self.repo / self.relative)["state"], "merged")
        self.git(self.repo, "branch", "-d", "feature/example")
        self.assertEqual(self.call("inspect", plan=self.repo / self.relative)["state"], "merged")

    def test_unmerged_source_commit_after_finalization_blocks_completion(self):
        self.git(self.repo, "merge", "--ff-only", self.final)
        (self.work / "code").write_text("later correction\n")
        self.git(self.work, "commit", "-am", "correct implementation")
        result = self.call("inspect", rc=2)
        self.assertEqual(result["state"], "incomplete")
        self.assertIn("source", result["next"])

    def test_dirty_source_after_finalization_blocks_completion(self):
        self.git(self.repo, "merge", "--ff-only", self.final)
        (self.work / "code").write_text("dirty correction\n")
        self.assertEqual(self.call("inspect", rc=2)["state"], "incomplete")
        self.git(self.work, "add", "code")
        self.assertEqual(self.call("inspect", rc=2)["state"], "incomplete")
        (self.work / "code").write_text("feature\n")
        self.assertEqual(self.call("inspect", rc=2)["state"], "incomplete")
        self.git(self.work, "restore", "--staged", "code")
        self.git(self.work, "restore", "code")
        (self.work / "new-source").write_text("untracked correction\n")
        self.assertEqual(self.call("inspect", rc=2)["state"], "incomplete")

    def test_unmerged_evidence_commit_keeps_merge_pending(self):
        self.git(self.repo, "merge", "--ff-only", self.final)
        (self.artifacts / "build-log.md").write_text("finalized; awaiting merge\n")
        self.git(self.work, "add", ".")
        self.git(self.work, "commit", "-m", "record boundary")
        result = self.call("inspect")
        self.assertEqual(result["state"], "merge-pending")
        self.assertFalse(result["rebuild"])
        self.assertFalse(result["mergeAuthorized"])

    def test_complete_merge_with_surviving_workspace_is_terminal(self):
        self.git(self.work, "add", ".")
        self.git(self.work, "commit", "-m", "record boundary")
        self.git(self.repo, "merge", "--ff-only", "feature/example")
        self.assertEqual(self.call("inspect")["state"], "merged")

    def test_merged_source_correction_then_unmerged_evidence_is_pending(self):
        (self.work / "code").write_text("reviewed correction\n")
        self.git(self.work, "commit", "-am", "reviewed implementation correction")
        self.git(self.repo, "merge", "--ff-only", "feature/example")
        self.git(self.work, "add", ".")
        self.git(self.work, "commit", "-m", "record boundary")
        self.assertEqual(self.call("inspect")["state"], "merge-pending")
        self.git(self.repo, "merge", "--ff-only", "feature/example")
        self.assertEqual(self.call("inspect")["state"], "merged")

    def test_dirty_evidence_after_complete_merge_is_pending(self):
        self.git(self.work, "add", ".")
        self.git(self.work, "commit", "-m", "record boundary")
        self.git(self.repo, "merge", "--ff-only", "feature/example")
        (self.artifacts / "build-log.md").write_text("resumed session evidence\n")
        self.assertEqual(self.call("inspect")["state"], "merge-pending")

    def test_removed_workspace_with_unmerged_source_is_incomplete(self):
        self.git(self.repo, "merge", "--ff-only", self.final)
        (self.work / "code").write_text("later correction\n")
        self.git(self.work, "add", ".")
        self.git(self.work, "commit", "-m", "correction plus evidence")
        (self.repo / self.relative / "merge-boundary.json").write_text(json.dumps(self.record))
        self.git(self.repo, "worktree", "remove", str(self.work))
        self.assertEqual(self.call("inspect", plan=self.repo / self.relative, rc=2)["state"], "incomplete")

    def test_premerge_source_correction_requires_reconciliation(self):
        (self.work / "code").write_text("later correction\n")
        self.git(self.work, "commit", "-am", "correct implementation")
        self.assertEqual(self.call("inspect", rc=2)["state"], "incomplete")

    def test_finalized_plan_status_drift_does_not_rebuild(self):
        (self.artifacts / "plan.md").write_text("---\nstatus: approved\n---\n")
        self.assertEqual(self.call("inspect", rc=2)["state"], "incomplete")

    def test_plan_presence_is_not_merge_evidence(self):
        self.assertTrue((self.repo / self.relative / "plan.md").exists())
        self.assertEqual(self.call("inspect")["state"], "merge-pending")

    def test_malformed_record_shapes_fail_closed(self):
        for bad in (None, [], 1, True, "text", {}, {"schemaVersion": 2}, {"schemaVersion": True}):
            with self.subTest(bad=bad):
                (self.artifacts / "merge-boundary.json").write_text(json.dumps(bad))
                self.assertEqual(self.call("inspect", rc=2)["state"], "incomplete")

    def test_invalid_fields_fail_closed(self):
        original = self.record.copy()
        for key, bad in (("workspace", "relative"), ("workspace", "/missing/worktree"), ("workspace", str(self.repo)), ("branch", "main"), ("baseCommit", self.final), ("baseCommit", "f" * 40), ("finalizedCommit", self.base), ("mainlineRef", "HEAD"), ("mainlineRef", "refs/heads/feature/example"), ("harness", "unknown"), ("plan", "plans/other")):
            with self.subTest(key=key, bad=bad):
                self.record = {**original, key: bad}
                self.save()
                self.assertEqual(self.call("inspect", rc=2)["state"], "incomplete")

    def test_missing_record_does_not_rebuild_shipped(self):
        (self.artifacts / "merge-boundary.json").unlink()
        self.assertEqual(self.call("inspect", rc=2)["state"], "incomplete")

    def test_invalid_json_and_missing_mainline_fail_closed(self):
        (self.artifacts / "merge-boundary.json").write_text("{invalid")
        self.assertEqual(self.call("inspect", rc=2)["state"], "incomplete")
        self.record["mainlineRef"] = "refs/heads/missing"
        self.save()
        self.assertEqual(self.call("inspect", rc=2)["state"], "incomplete")

    def test_current_task_drift_blocks_resume(self):
        (self.artifacts / "prd.json").write_text('{"userStories": []}')
        self.assertEqual(self.call("inspect", rc=2)["state"], "incomplete")

    def test_terminal_statuses_never_reset(self):
        for status in ("archived", "superseded"):
            (self.artifacts / "plan.md").write_text(f"---\nstatus: {status}\n---\n")
            self.assertEqual(self.call("inspect")["state"], "terminal")

    def test_capture_requires_explicit_inputs_and_isolation(self):
        self.assertEqual(self.call("capture", rc=2)["state"], "incomplete")
        self.assertEqual(self.call("capture", "--base", self.base, "--mainline", "refs/heads/main", "--harness", "codex", plan=self.repo / self.relative, rc=2)["state"], "incomplete")

    def test_in_progress_routes_only_to_existing_preflight(self):
        self.assertEqual(self.call("inspect", plan=self.repo / self.relative)["state"], "not-finalized")


if __name__ == "__main__":
    unittest.main()
