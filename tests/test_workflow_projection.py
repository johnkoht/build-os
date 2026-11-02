"""Canonical workflow and real legacy generation conformance (scratch homes only)."""
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CONFIG = runpy.run_path(str(ROOT / "bin/build-config"), run_name="build_config_test")

# Behavioral anchors retain gates/arguments in every workflow, not just filenames.
CONTRACTS = {
    "approve": ["Confirm intent", "status: approved", "Does not invoke `/ship`", "status: in-progress"],
    "plan": ["drafts-only", "keep editing", "Then STOP", "has_pre_mortem: false"],
    "ship": ["/ship lite {slug}", "resume", "Task fails (2 attempts)", "NEEDS_REWORK", "merge-boundary", "5.7 Merge Gate"],
    "build": ["Reviewer Pre-Work Sanity Check", "Reviewer Code Review", "two failed attempts", "Decision Ledger drained", "does NOT set `shipped`"],
    "hotfix": ["Wait for builder approval", "regression test", "reviewer subagent is required", "Last resort only", "not equivalent to an independent reviewer"],
    "review": ["Quick / Full", "Devil's Advocate (Mandatory)", "cannot Approve without pre-mortem", "plans/{slug}/review.md"],
    "pre-mortem": ["CRITICAL", "Wait for approval", "plans/{slug}/pre-mortem.md"],
    "plan-to-prd": ["do NOT re-parse the markdown", "attemptCount", "Decision Ledger", "approved plan"],
    "post-mortem": ["Pre-Mortem Retrospective", "Route Learnings", "memory/MEMORY.md", "Follow-ups"],
    "wrap": ["Quality gates", "no `open` entries", "in-progress", "git status --porcelain"],
    "projects": ["/projects all", "/projects cleanup", "strictly read-only", "sequential", "explicit", "Fast-follow extraction", "Archive mechanics"],
    "cleanup": ["/cleanup claude", "/cleanup agents", "zero information loss", "Approve.", "Apply + relocate"],
    "build-os-retrofit": ["Get user confirmation before any write", "Path A", "Path B", "Never overwrite", "show the diff"],
    "new-project": ["--lang typescript|ruby|python|go", "only missing", "QUALITY_GATES", ".build/agents/{name}.md"],
}


class WorkflowProjectionTests(unittest.TestCase):
    def test_every_workflow_keeps_its_behavioral_contract(self):
        skills = CONFIG["read_skills"](ROOT / "commands")
        self.assertEqual(set(skills), set(CONTRACTS))
        for name, anchors in CONTRACTS.items():
            with self.subTest(workflow=name):
                text = skills[name]["body"]
                for anchor in anchors:
                    self.assertIn(anchor.casefold(), text.casefold())
                self.assertIn("default `$HOME/.local/share/build-os`", text)
                self.assertIn("preserve the original invocation arguments", text)

    def test_runtime_specific_syntax_is_outside_shared_sources(self):
        paths = list((ROOT / "commands").glob("*.md")) + list((ROOT / "build/agents").glob("*.md"))
        paths += [ROOT / "build/AGENTS.md", ROOT / "build/internals.md", ROOT / "build/standards/build-standards.md"]
        forbidden = re.compile(r"~/.claude|EnterWorktree|ExitWorktree|EnterPlanMode|Agent tool|subagent_type|model: [\"']?(?:haiku|sonnet|opus)|dev/work/plans|dev/executions|worktree recommended|no worktree needed|^tools:|^disable-model-invocation:", re.M)
        for path in paths:
            if path.name == "LEARNINGS.md":  # explicitly historical compatibility notes
                continue
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertIsNone(forbidden.search(path.read_text()))

    def test_projection_preserves_all_bodies_and_native_approval(self):
        with patch.dict(os.environ, {"BUILD_OS_REPO": str(ROOT)}):
            for name, meta in CONFIG["read_skills"](ROOT / "commands").items():
                with self.subTest(workflow=name):
                    original = meta["body"]
                    output = CONFIG["_build_managed_content"](meta, "inherit")
                    fm, body = CONFIG["parse_frontmatter"](output)
                    self.assertTrue(body.endswith(original))
                    self.assertEqual(body.count(original), 1)
                    self.assertIn("**Adapter selection:** claude", body)
                    self.assertEqual(fm.get("disable-model-invocation"), True if name == "approve" else None)
                    self.assertNotIn("model", fm)
                    self.assertNotIn("context", fm)
                    self.assertEqual(CONFIG["parse_frontmatter"](meta["path"].read_text())[1], original)

    def test_native_metadata_missing_or_malformed_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"BUILD_OS_REPO": tmp}):
            with self.assertRaises(FileNotFoundError):
                CONFIG["project_claude_entrypoint"]("approve", {}, "body")
            path = Path(tmp) / "adapters/claude/entrypoints.json"
            path.parent.mkdir(parents=True)
            for data in [[], {}, {"schemaVersion": 1, "commands": {}}, {"schemaVersion": 1, "commands": {"approve": {"disable-model-invocation": False}}}]:
                path.write_text(json.dumps(data))
                with self.subTest(data=data), self.assertRaises(ValueError):
                    CONFIG["project_claude_entrypoint"]("approve", {}, "body")

    def test_real_global_and_project_sync_apply_binding_without_duplicate_prefix(self):
        with tempfile.TemporaryDirectory(prefix="build-os projection ") as tmp:
            base = Path(tmp).resolve()
            home = base / "home"
            claude = home / ".claude"
            (claude / "commands").mkdir(parents=True)
            (claude / "build").mkdir()
            (claude / "build/config.yaml").write_text("{}\n")
            project = base / "project with spaces"
            (project / ".build").mkdir(parents=True)
            (project / ".build/config.yaml").write_text("default_model: sonnet\n")
            env = {**os.environ, "HOME": str(home), "BUILD_OS_HOME": str(base / "core"), "BUILD_OS_CONFIG_HOME": str(home / ".config/build-os"), "PYTHONDONTWRITEBYTECODE": "1", "BUILD_OS_REPO": str(ROOT), "BUILD_OS_CLAUDE_HOME": str(claude)}
            for scope, output_dir in [("--global", claude / "commands"), ("--project", project / ".claude/commands")]:
                for iteration in range(2):
                    result = subprocess.run([sys.executable, str(ROOT / "bin/build-config"), "sync", scope], cwd=project, env=env, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    if iteration:
                        self.assertIn("0", result.stdout)
                for name, anchors in CONTRACTS.items():
                    fm, body = CONFIG["parse_frontmatter"]((output_dir / f"{name}.md").read_text())
                    self.assertEqual(body.count("**Adapter selection:** claude"), 1)
                    canonical = CONFIG["parse_frontmatter"]((ROOT / "commands" / f"{name}.md").read_text())[1]
                    self.assertTrue(body.endswith(canonical))
                    self.assertEqual(fm.get("disable-model-invocation"), True if name == "approve" else None)
                    if scope == "--project":
                        self.assertEqual(fm["model"], "sonnet")

    def test_invalid_metadata_never_publishes_or_changes_global_targets(self):
        for invalid in (None, "{", '{"schemaVersion": 1, "commands": {"approve": {"disable-model-invocation": false}}}', '{"schemaVersion": 1, "commands": {"approve": {"disable-model-invocation": true}, "wrap": {"unknown": true}}}'):
            for layout in ("empty", "materialized", "symlink"):
                with self.subTest(invalid=invalid, layout=layout), tempfile.TemporaryDirectory() as tmp:
                    base = Path(tmp).resolve()
                    source = base / "source"
                    shutil.copytree(ROOT / "commands", source / "commands")
                    metadata = source / "adapters/claude/entrypoints.json"
                    metadata.parent.mkdir(parents=True)
                    if invalid is not None:
                        metadata.write_text(invalid)
                    claude = base / "home/.claude"
                    (claude / "build").mkdir(parents=True)
                    (claude / "build/config.yaml").write_text("{}\n")
                    target = claude / "commands"
                    if layout == "symlink":
                        target.symlink_to(source / "commands", target_is_directory=True)
                    else:
                        target.mkdir()
                        if layout == "materialized":
                            (target / "approve.md").write_text("---\nname: approve\ndisable-model-invocation: true\n---\nPersonalized safe command\n")
                            (target / "custom.txt").write_text("unrelated bytes\n")
                    before = {p.name: p.read_bytes() for p in target.iterdir()}
                    env = {**os.environ, "HOME": str(base / "home"), "BUILD_OS_HOME": str(base / "core"), "BUILD_OS_CONFIG_HOME": str(base / "home/.config/build-os"), "PYTHONDONTWRITEBYTECODE": "1", "BUILD_OS_CLAUDE_HOME": str(claude), "BUILD_OS_REPO": str(source)}
                    result = subprocess.run([sys.executable, str(ROOT / "bin/build-config"), "sync", "--global"], cwd=base, env=env, capture_output=True, text=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual({p.name: p.read_bytes() for p in target.iterdir()}, before)
                    self.assertEqual(target.is_symlink(), layout == "symlink")
                    if layout == "empty":
                        self.assertFalse((target / "approve.md").exists())
                    elif layout == "materialized":
                        self.assertTrue(CONFIG["parse_frontmatter"]((target / "approve.md").read_text())[0]["disable-model-invocation"])

    def test_symlink_materialization_publishes_only_projected_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            source = base / "source"
            shutil.copytree(ROOT / "commands", source / "commands")
            shutil.copytree(ROOT / "adapters/claude", source / "adapters/claude")
            claude = base / "home/.claude"
            (claude / "build").mkdir(parents=True)
            (claude / "build/config.yaml").write_text("{}\n")
            target = claude / "commands"
            target.symlink_to(source / "commands", target_is_directory=True)
            original_source = {p.name: p.read_bytes() for p in target.iterdir()}
            env = {**os.environ, "HOME": str(base / "home"), "BUILD_OS_HOME": str(base / "core"), "BUILD_OS_CONFIG_HOME": str(base / "home/.config/build-os"), "PYTHONDONTWRITEBYTECODE": "1", "BUILD_OS_CLAUDE_HOME": str(claude), "BUILD_OS_REPO": str(source)}
            # Task4 requires a recorded link baseline even for a known source link.
            import hashlib
            manifest = base / "prior-provenance.json"
            link = {"kind": "link", "target": str(source / "commands")}
            from test_installation import baseline
            outputs = {str(target): hashlib.sha256(json.dumps(link, sort_keys=True).encode()).hexdigest()}
            outputs.update({str(child): baseline(child) for child in target.glob("*.md")})
            manifest.write_text(json.dumps({"schemaVersion": 1, "outputs": outputs}))
            env["BUILD_OS_LEGACY_MANIFEST"] = str(manifest)
            result = subprocess.run([sys.executable, str(ROOT / "bin/build-config"), "sync", "--global"], cwd=base, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(target.is_symlink())
            self.assertTrue(CONFIG["parse_frontmatter"]((target / "approve.md").read_text())[0]["disable-model-invocation"])
            self.assertEqual({p.name: p.read_bytes() for p in (source / "commands").iterdir()}, original_source)
            self.assertEqual((target / "LEARNINGS.md").read_bytes(), original_source["LEARNINGS.md"])
            self.assertEqual(sorted(p.name for p in claude.iterdir()), ["build", "commands"])

    def test_project_metadata_failure_precedes_owned_file_deletion(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            source = base / "source"
            shutil.copytree(ROOT / "commands", source / "commands")
            claude = base / "home/.claude"
            (claude / "build").mkdir(parents=True)
            (claude / "build/config.yaml").write_text("{}\n")
            project = base / "project"
            (project / ".build").mkdir(parents=True)
            (project / ".build/config.yaml").write_text("{}\n")
            target = project / ".claude/commands"
            target.mkdir(parents=True)
            approval = target / "approve.md"
            approval.write_text("---\nname: approve\nmanaged: build-os\ndisable-model-invocation: true\n---\nSafe owned command\n")
            before = approval.read_bytes()
            env = {**os.environ, "HOME": str(base / "home"), "BUILD_OS_HOME": str(base / "core"), "BUILD_OS_CONFIG_HOME": str(base / "home/.config/build-os"), "PYTHONDONTWRITEBYTECODE": "1", "BUILD_OS_CLAUDE_HOME": str(claude), "BUILD_OS_REPO": str(source)}
            result = subprocess.run([sys.executable, str(ROOT / "bin/build-config"), "sync", "--project"], cwd=project, env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(approval.read_bytes(), before)

    def test_context_bootstrap_preserves_project_rules_and_resolves_worker_paths(self):
        shared = (ROOT / "AGENTS.md").read_text()
        bridge = (ROOT / "CLAUDE.md").read_text()
        runtime = (ROOT / "build/runtime.md").read_text()
        self.assertIn("Read `AGENTS.md`", bridge)
        self.assertNotIn("## Memory", bridge)
        for name in CONTRACTS:
            self.assertIn(f"`/{name}`", shared)
        for anchor in ["never guess", "memory/MEMORY.md", "one line per entry", "user-only"]:
            self.assertIn(anchor, shared)
        for anchor in ["standards/build-standards.md", ".build/agents/<persona>.md", ".build/expertise", "working memory", "absolute workspace", "never pass literal placeholders", "$HOME/.config/build-os", "Missing required context stops code work"]:
            self.assertIn(anchor, runtime)
        self.assertLess(len((ROOT / "build/AGENTS.md").read_text().split()), 1500)

    def test_adapter_owns_native_operations_and_preserves_interactive_parent(self):
        binding = (ROOT / "adapters/claude/README.md").read_text()
        for anchor in ["EnterWorktree", "ExitWorktree", "worktree.baseRef: head", 'model: "haiku"', 'subagent_type: "Explore"', "Agent tool", "disable-model-invocation", "$ARGUMENTS", "interactive cleanup parent inline", "omit", "fail-open", "unverified"]:
            self.assertIn(anchor, binding)
        self.assertNotIn("## Phase 4: Build", binding)  # no copied canonical workflow


if __name__ == "__main__":
    unittest.main()
