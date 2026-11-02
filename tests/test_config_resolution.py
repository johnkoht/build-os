"""Production configuration CLI, isolated homes and explicit native evidence fixtures."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "bin/build-config"


class ConfigResolutionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="build config ")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.project = self.base / "project with spaces"
        self.project.mkdir()
        self.home = self.base / "home"
        self.neutral = self.home / ".config/build-os"
        self.legacy = self.home / ".claude/build"
        self.env = {**os.environ, "HOME": str(self.home), "PYTHONDONTWRITEBYTECODE": "1", "BUILD_OS_REPO": str(ROOT),
                    "BUILD_OS_HOME": str(self.base / "core"),
                    "BUILD_OS_CONFIG_HOME": str(self.neutral),
                    "BUILD_OS_CLAUDE_HOME": str(self.home / ".claude"),
                    "CODEX_HOME": str(self.home / ".codex"),
                    "PI_CODING_AGENT_DIR": str(self.home / ".pi/agent")}
        for name in ("BUILD_OS_CODEX_MODEL_CATALOG", "BUILD_OS_PI_MODEL_CATALOG"):
            self.env.pop(name, None)
        self.bin = self.base / "bin"
        self.bin.mkdir()
        self.env["PATH"] = str(self.bin)  # No real runtime/config may be invoked.

    def write(self, path, data, raw=False):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if raw else yaml.safe_dump(data))

    def call(self, *args, rc=0, missing_yaml=False):
        if missing_yaml:
            bootstrap = """import builtins, runpy, sys
original = builtins.__import__
def import_without_yaml(name, *args, **kwargs):
    if name == 'yaml':
        raise ImportError('fixture missing dependency')
    return original(name, *args, **kwargs)
builtins.__import__ = import_without_yaml
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
"""
            command = [sys.executable, "-c", bootstrap, str(CLI), *args]
        else:
            command = [sys.executable, str(CLI), *args]
        result = subprocess.run(command, cwd=self.project, env=self.env, text=True, capture_output=True)
        self.assertEqual(result.returncode, rc, result.stdout + result.stderr)
        return result

    def role(self, *args, expected="inherit", warning=True, **kwargs):
        result = self.call(*args, **kwargs)
        self.assertEqual(result.stdout, expected + "\n")
        self.assertEqual(bool(result.stderr.strip()), warning, result.stderr)
        return result

    def global_config(self, data, legacy=False):
        self.write((self.legacy if legacy else self.neutral) / "config.yaml", data)

    def project_config(self, data):
        self.write(self.project / ".build/config.yaml", data)

    def native_catalog(self, harness):
        # Executable availability fixture only; execution is never claimed or needed.
        binary = self.bin / harness
        binary.write_text("#!/bin/sh\nexit 99\n")
        binary.chmod(0o755)
        path = self.base / f"{harness}-catalog.json"
        native = {"models": [{"slug": "gpt-6.1-sol"}]} if harness == "codex" else {"providers": {"openai": {"models": [{"id": "gpt-6.1-sol"}]}}}
        path.write_text(json.dumps(native))
        self.env[f"BUILD_OS_{harness.upper()}_MODEL_CATALOG"] = str(path)
        return "gpt-6.1-sol" if harness == "codex" else "openai/gpt-6.1-sol"

    def test_neutral_defaults_and_resolved_override_paths(self):
        self.env.pop("BUILD_OS_HOME")
        self.env.pop("BUILD_OS_CONFIG_HOME")
        report = json.loads(self.call("diagnose", "--harness", "codex").stdout)
        self.assertEqual(report["coreRoot"], str(self.home / ".local/share/build-os"))
        self.assertEqual(report["configRoot"], str(self.neutral))
        self.assertEqual(report["globalConfig"], str(self.neutral / "config.yaml"))
        self.assertEqual(report["projectConfig"], str(self.project / ".build/config.yaml"))
        self.env["BUILD_OS_HOME"] = "relative core"
        self.env["BUILD_OS_CONFIG_HOME"] = "~/custom preferences"
        report = json.loads(self.call("--harness=pi", "diagnose").stdout)
        self.assertEqual(report["coreRoot"], str(self.project / "relative core"))
        self.assertEqual(report["configRoot"], str(self.home / "custom preferences"))
        self.assertEqual(report["surface"], "interactive")

    def test_legacy_no_selector_retains_claude_config_and_aliases(self):
        self.global_config({"roles": {"developer": "sonnet"}}, legacy=True)
        self.role("role", "developer", expected="sonnet", warning=False)
        report = json.loads(self.call("diagnose").stdout)
        self.assertIn("legacy default", report["selectionOrigin"])
        self.assertEqual(report["globalConfig"], str(self.legacy / "config.yaml"))

    def test_selected_init_targets_neutral_and_project_config(self):
        self.call("init", "--global", "--harness", "codex")
        self.assertTrue((self.neutral / "config.yaml").exists())
        self.assertFalse(self.legacy.exists())
        self.call("--harness", "pi", "init", "--project")
        self.assertTrue((self.project / ".build/config.yaml").exists())

    def test_role_selector_positions_and_missing_dependency(self):
        for args in [("--harness", "codex", "role", "developer"),
                     ("role", "--harness", "codex", "developer"),
                     ("role", "developer", "--harness=codex"),
                     ("role", "developer")]:
            with self.subTest(args=args):
                self.role(*args, missing_yaml=True)
        self.call("--harness", "codex", "show", missing_yaml=True, rc=2)

    def test_unscoped_configuration_is_claude_only(self):
        self.global_config({"default_model": "opus", "roles": {"developer": "sonnet"}})
        for harness in ("codex", "pi"):
            with self.subTest(harness=harness):
                self.role("role", "developer", "--harness", harness)
                shown = self.call("show", "ship", "--harness", harness).stdout
                self.assertIn("inherit", shown)
                self.assertNotIn("opus", shown)

    def test_role_project_global_inherit_chain_is_distinct(self):
        self.global_config({"roles": {"developer": "haiku"}}, legacy=True)
        self.project_config({"default_model": "opus", "task_models": {"execution": "opus"}})
        self.role("role", "developer", expected="haiku", warning=False)
        self.project_config({"roles": {"developer": "inherit"}, "default_model": "opus"})
        self.role("role", "developer", warning=False)
        self.project_config({"roles": {"developer": "sonnet"}})
        self.role("role", "developer", expected="sonnet", warning=False)
        self.role("role", "reviewer")  # skill defaults never become role defaults

    def test_skill_precedence_and_explicit_inherit(self):
        # Each removal exposes the next documented step of the production chain.
        global_cfg = {"skills": {"ship": "haiku"}, "task_models": {"execution": "sonnet"}, "default_model": "opus"}
        project_cfg = {"skills": {"ship": "inherit"}, "task_models": {"execution": "haiku"}, "default_model": "sonnet"}
        cases = [("inherit", "project.skills.ship"), ("haiku", "project.task_models.execution"),
                 ("sonnet", "project.default_model"), ("haiku", "global.skills.ship"),
                 ("sonnet", "global.task_models.execution"), ("opus", "global.default_model")]
        removals = [(project_cfg, "skills"), (project_cfg, "task_models"), (project_cfg, "default_model"),
                    (global_cfg, "skills"), (global_cfg, "task_models"), (global_cfg, "default_model")]
        for (model, source), (cfg, key) in zip(cases, removals):
            self.global_config(global_cfg, legacy=True)
            self.project_config(project_cfg)
            result = self.call("show", "ship")
            self.assertIn(f"→ {model} (source: {source})", result.stdout)
            del cfg[key]

    def test_scoped_native_models_and_precedence(self):
        for harness in ("codex", "pi"):
            with self.subTest(harness=harness):
                model = self.native_catalog(harness)
                self.global_config({"harnesses": {harness: {"roles": {"developer": model}, "default_model": model}}})
                self.project_config({"harnesses": {harness: {"roles": {"developer": "inherit"}, "skills": {"ship": "inherit"}}}})
                self.role("--harness", harness, "role", "developer", warning=False)
                self.assertIn(f"source: project.harnesses.{harness}.skills.ship", self.call("show", "ship", "--harness", harness).stdout)
                self.project_config({})
                self.role("role", "developer", "--harness", harness, expected=model, warning=False)
                self.assertIn(f"→ {model}", self.call("--harness", harness, "show", "ship").stdout)

    def test_missing_native_cli_catalog_and_unknown_models_inherit(self):
        for harness in ("codex", "pi"):
            model = "gpt-6.1-sol" if harness == "codex" else "openai/gpt-6.1-sol"
            self.global_config({"harnesses": {harness: {"roles": {"developer": model}}}})
            self.role("role", "developer", "--harness", harness)
            self.native_catalog(harness)
            self.env.pop(f"BUILD_OS_{harness.upper()}_MODEL_CATALOG")
            self.role("role", "developer", "--harness", harness)
            self.native_catalog(harness)
            self.global_config({"harnesses": {harness: {"roles": {"developer": "unknown/model"}}}})
            self.role("role", "developer", "--harness", harness)

    def test_native_aliases_rejected_even_when_catalog_lists_them(self):
        for harness in ("codex", "pi"):
            self.native_catalog(harness)
            for alias in ("opus", "sonnet", "haiku", "fable"):
                self.global_config({"harnesses": {harness: {"roles": {"developer": alias}}}})
                self.role("role", "developer", "--harness", harness)

    def test_explicit_claude_scope_and_missing_cli(self):
        self.global_config({"roles": {"developer": "opus"}, "harnesses": {"claude": {"roles": {"developer": "sonnet"}}}})
        self.role("role", "developer", "--harness", "claude")
        binary = self.bin / "claude"
        binary.write_text("#!/bin/sh\nexit 99\n")
        binary.chmod(0o755)
        self.role("--harness", "claude", "role", "developer", expected="sonnet", warning=False)

    def test_role_malformed_top_level_and_nested_shapes(self):
        shapes = ["scalar", ["list"], 4, True, None]
        for value in shapes:
            for location in ("top", "roles", "role", "harnesses", "harness", "scoped_roles", "scoped_role"):
                with self.subTest(value=value, location=location):
                    config = {"top": value, "roles": {"roles": value}, "role": {"roles": {"developer": value}},
                              "harnesses": {"harnesses": value}, "harness": {"harnesses": {"codex": value}},
                              "scoped_roles": {"harnesses": {"codex": {"roles": value}}},
                              "scoped_role": {"harnesses": {"codex": {"roles": {"developer": value}}}}}[location]
                    scoped = location in {"harnesses", "harness", "scoped_roles", "scoped_role"}
                    self.global_config(config, legacy=not scoped)
                    # Avoid artificial neutral/legacy conflicts in this shape fixture.
                    other = (self.legacy if scoped else self.neutral) / "config.yaml"
                    other.unlink(missing_ok=True)
                    args = ("role", "developer", "--harness", "codex") if scoped else ("role", "developer")
                    self.role(*args)

    def test_invalid_project_role_stops_global_fallback(self):
        self.global_config({"roles": {"developer": "sonnet"}}, legacy=True)
        for value in (None, True, 7, [], {}, "unknown"):
            self.project_config({"roles": {"developer": value}})
            self.role("role", "developer")

    def test_skill_malformed_shapes_do_not_crash_or_forward_values(self):
        for shape in ("scalar", ["list"], None, True, 7, {}):
            for scope in ("skills", "task_models", "default_model"):
                with self.subTest(shape=shape, scope=scope):
                    data = {scope: shape}
                    if scope == "skills":
                        data = {"skills": {"ship": shape}}
                    elif scope == "task_models":
                        data = {"task_models": {"execution": shape}}
                    self.global_config(data, legacy=True)
                    result = self.call("show", "ship")
                    self.assertIn("→ inherit", result.stdout)
                    self.assertIn("warning", result.stderr)
        for section in ("skills", "task_models"):
            for shape in (True, None, ["list"], "scalar"):
                self.global_config({section: shape}, legacy=True)
                self.call("show", "ship", rc=2)
                self.role("role", "developer")

    def test_corrupt_yaml_missing_config_and_unknown_roles(self):
        self.role("role", "developer")
        self.write(self.legacy / "config.yaml", "roles: [broken", raw=True)
        self.role("role", "developer")
        self.global_config({"roles": {"arbitrary": "sonnet"}}, legacy=True)
        self.role("role", "arbitrary")

    def test_conflicts_preserve_bytes_and_block_selection_and_init(self):
        self.global_config({"roles": {"developer": "sonnet"}}, legacy=True)
        self.global_config({"roles": {"developer": "haiku"}})
        before = {p: p.read_bytes() for p in self.home.rglob("*") if p.is_file()}
        self.role("role", "developer")
        self.role("role", "developer", "--harness", "claude")
        self.call("init", "--global", "--force", "--harness", "codex", rc=2)
        report = json.loads(self.call("diagnose", "--harness", "codex").stdout)
        self.assertTrue(any("conflicting personal files" in warning for warning in report["warnings"]))
        self.assertEqual(before, {p: p.read_bytes() for p in self.home.rglob("*") if p.is_file()})

    def test_preference_conflict_and_identical_compatibility_files(self):
        data = {"roles": {"developer": "sonnet"}}
        self.global_config(data)
        self.global_config(data, legacy=True)
        self.role("role", "developer", expected="sonnet", warning=False)
        self.write(self.neutral / "collaboration.md", "new", raw=True)
        self.write(self.legacy / "memory/collaboration.md", "old", raw=True)
        self.role("role", "developer")
        self.assertIn("conflicting", self.call("show", rc=2).stderr)

    def test_unsupported_generation_never_writes_claude_commands(self):
        self.global_config({})
        for harness in ("codex", "pi"):
            self.call("sync", "--all", "--harness", harness, rc=11)
            self.assertFalse((self.home / ".claude/commands").exists())
            self.assertFalse((self.project / ".claude").exists())

    def test_diagnostics_report_sources_limits_shadowing_and_duplicates_read_only(self):
        model = self.native_catalog("codex")
        self.global_config({"harnesses": {"codex": {"roles": {"developer": model}}}})
        for name in ("AGENTS.md", "AGENTS.override.md", "CLAUDE.md"):
            self.write(self.project / name, "custom instruction", raw=True)
        for directory in (self.project / ".agents/skills", self.home / ".agents/skills"):
            self.write(directory / "build-os-ship/SKILL.md", "authored skill", raw=True)
        before = {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file()}
        report = json.loads(self.call("--surface", "app", "diagnose", "--harness", "codex").stdout)
        self.assertEqual(report["adapter"], "codex")
        self.assertEqual(report["surface"], "app")
        self.assertIsNone(report["observedModel"])
        self.assertFalse(report["shippingVerified"])
        self.assertEqual(report["selections"]["role:developer"]["source"], "global.harnesses.codex.roles.developer")
        self.assertEqual(report["capabilities"]["independent_review"]["state"], "unavailable")
        self.assertEqual(len(report["duplicateDiscovery"]["build-os-ship"]), 2)
        self.assertIn("shadowed", [item["state"] for item in report["guidance"]])
        self.assertEqual(before, {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file()})

    def test_diagnostics_missing_guidance_invalid_surface_and_config_are_actionable(self):
        self.global_config(["wrong shape"])
        report = json.loads(self.call("diagnose", "--harness", "pi", "--surface", "unknown").stdout)
        self.assertEqual(report["capabilities"], {})
        self.assertTrue(any("invalid config" in warning for warning in report["warnings"]))
        self.assertTrue(any("missing guidance" in warning for warning in report["warnings"]))
        self.assertIn("missing project bootstrap", [item["state"] for item in report["guidance"]])

    def test_native_catalog_malformed_shapes_inherit(self):
        for harness in ("codex", "pi"):
            model = self.native_catalog(harness)
            self.global_config({"harnesses": {harness: {"roles": {"developer": model}}}})
            path = Path(self.env[f"BUILD_OS_{harness.upper()}_MODEL_CATALOG"])
            for value in (None, True, [], {}, {"models": [None]}, {"providers": {"openai": None}}):
                path.write_text(json.dumps(value))
                self.role("role", "developer", "--harness", harness)

    def test_diagnostic_effective_models_match_config_parse_failures(self):
        for invalid_global in (False, True):
            with self.subTest(invalid_global=invalid_global):
                valid = {"roles": {"developer": "sonnet"}}
                self.global_config(valid, legacy=True)
                self.project_config(valid)
                broken = self.legacy / "config.yaml" if invalid_global else self.project / ".build/config.yaml"
                broken.write_text("roles: [broken")
                self.role("role", "developer")
                report = json.loads(self.call("diagnose").stdout)
                self.assertTrue(report["selectionBlocked"])
                self.assertEqual(report["selections"]["role:developer"]["effective"], "inherit")

    def test_invalid_skill_models_never_reach_generated_override_even_with_force(self):
        target = self.home / ".claude/commands"
        target.mkdir(parents=True)
        for bad in (True, ["opus"], {"model": "sonnet"}, "unknown", None):
            with self.subTest(bad=bad):
                self.global_config({"default_model": bad}, legacy=True)
                self.call("sync", "--global", "--force", rc=5)
                header = (target / "ship.md").read_text().split("---", 2)[1]
                self.assertNotIn("model:", header)

    def test_valid_project_override_cannot_bypass_malformed_global_scope(self):
        for harness in (None, "codex"):
            model = "sonnet" if harness is None else self.native_catalog(harness)
            other = (self.neutral if harness is None else self.legacy) / "config.yaml"
            other.unlink(missing_ok=True)
            for section in ("roles", "skills", "task_models", "harnesses", "harness"):
                for malformed in ("scalar", ["list"], None, True):
                    for skill_default in (False, True):
                        with self.subTest(harness=harness, section=section, malformed=malformed, skill_default=skill_default):
                            project = {"roles": {"developer": model}}
                            if skill_default:
                                project["default_model"] = "inherit"
                            bad = {section: malformed}
                            if section == "harness":
                                bad = {"harnesses": {harness or "claude": malformed}}
                            elif harness and section != "harnesses":
                                bad = {"harnesses": {harness: bad}}
                            self.global_config(bad, legacy=harness is None)
                            self.project_config({"harnesses": {harness: project}} if harness else project)
                            selector = ("--harness", harness) if harness else ()
                            self.role("role", "developer", *selector)
                            report = json.loads(self.call("diagnose", *selector).stdout)
                            self.assertTrue(report["selectionBlocked"])
                            selection = report["selections"]["role:developer"]
                            self.assertEqual(selection["configured"], model)
                            self.assertEqual(selection["source"], f"project.harnesses.{harness}.roles.developer" if harness else "project.roles.developer")
                            self.assertEqual(selection["effective"], "inherit")
                            self.assertIn("mapping", selection["error"])
                            self.assertEqual(len([key for key in report["selections"] if key.startswith("role:")]), 5)

    def test_skill_override_and_explicit_inherit_still_validate_lower_scope(self):
        for value in ("sonnet", "inherit"):
            self.global_config({"roles": ["bad"]}, legacy=True)
            self.project_config({"skills": {"ship": value}, "roles": {"developer": value}})
            self.role("role", "developer")
            self.call("show", "ship", rc=2)
            report = json.loads(self.call("diagnose").stdout)
            for key in ("skill:ship", "role:developer"):
                self.assertEqual(report["selections"][key]["configured"], value)
                self.assertEqual(report["selections"][key]["effective"], "inherit")
                self.assertIn("global.roles", report["selections"][key]["error"])

    def test_legacy_self_test_roundtrip(self):
        self.assertIn("all fixtures round-trip byte-identical", self.call("self-test").stdout)


if __name__ == "__main__":
    unittest.main()
