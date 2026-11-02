"""Production installer/sync/scaffold integration. Every target is disposable."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def descriptor(path):
    import base64
    if path.is_symlink():
        return {'kind': 'link', 'target': os.readlink(path)}
    return {'kind': 'file', 'data': base64.b64encode(path.read_bytes()).decode(), 'mode': path.stat().st_mode & 0o777}


def baseline(path):
    return hashlib.sha256(json.dumps(descriptor(path), sort_keys=True).encode()).hexdigest()


def tree(root):
    return {str(p.relative_to(root)): descriptor(p) if not p.is_dir() or p.is_symlink() else {'kind': 'directory'}
            for p in root.rglob('*')}


class InstallationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='build install spaces ')
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.source = self.base / 'source checkout'
        self.source.mkdir()
        for directory in ('bin', 'build', 'commands', 'templates', 'adapters'):
            shutil.copytree(ROOT / directory, self.source / directory, ignore=shutil.ignore_patterns('__pycache__'))
        for name in ('install.sh', 'AGENTS.md', 'CLAUDE.md'):
            shutil.copy2(ROOT / name, self.source / name)
        self.home = self.base / 'home'
        self.core = self.home / 'active core'
        self.config = self.home / 'preferences'
        self.claude = self.home / 'claude'
        self.project = self.base / 'consumer project'
        self.project.mkdir()
        self.env = {**os.environ, 'HOME': str(self.home), 'BUILD_OS_HOME': str(self.core),
                    'BUILD_OS_CONFIG_HOME': str(self.config), 'BUILD_OS_CLAUDE_HOME': str(self.claude),
                    'BUILD_OS_BIN_HOME': str(self.home / 'bin'), 'BUILD_OS_REPO': str(self.source),
                    'BUILD_OS_PYTHON': sys.executable, 'PYTHONDONTWRITEBYTECODE': '1',
                    'CODEX_HOME': str(self.home / 'codex'), 'PI_CODING_AGENT_DIR': str(self.home / 'pi'),
                    'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_NOSYSTEM': '1'}
        for key in ('BUILD_OS_LEGACY_MANIFEST', 'BUILD_OS_INSTALL_FAIL_AFTER', 'BUILD_OS_INSTALL_INTERRUPT_AFTER', 'BUILD_OS_INSTALL_FAIL_VALIDATION'):
            self.env.pop(key, None)
        subprocess.run(['git', 'init', '-q', str(self.source)], check=True, env=self.env)
        subprocess.run(['git', '-C', str(self.source), 'add', '.'], check=True, env=self.env)

    def call(self, *args, rc=0, cli='install', env=None):
        executable = ['bash', str(self.source / 'install.sh')] if cli == 'install' else [sys.executable, str(self.source / 'bin' / cli)]
        result = subprocess.run([*executable, *args], cwd=self.project, env=env or self.env, text=True, capture_output=True)
        self.assertEqual(result.returncode, rc, result.stdout + result.stderr)
        return result

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def manifest(self, *paths):
        path = self.base / 'trusted prior baseline.json'
        recorded = list(paths)
        for candidate in paths:
            if candidate.name == 'commands' and candidate.is_symlink():
                recorded.extend(candidate.glob('*.md'))
        path.write_text(json.dumps({'schemaVersion': 1, 'outputs': {str(p): baseline(p) for p in recorded}}))
        self.env['BUILD_OS_LEGACY_MANIFEST'] = str(path)
        return path

    def installed(self):
        state = json.loads((self.config / 'installation.json').read_text())
        for path, record in state['owned'].items():
            self.assertEqual(descriptor(Path(path)), record['generated'], path)
        self.assertTrue((self.core / 'bin/build-boundary').exists())
        self.assertTrue((self.claude / 'commands/approve.md').exists())
        self.assertIn('disable-model-invocation: true', (self.claude / 'commands/approve.md').read_text())
        return state

    def test_correction_inventory_excludes_untracked_commands_and_build_children(self):
        self.write(self.source / 'commands/private-local.md', '---\nname: private-local\ndescription: Private local workflow\nbucket: execution\n---\nPRIVATE UNTRACKED USER CONTENT\n')
        self.write(self.source / 'build/local-user.txt', 'PRIVATE UNTRACKED SUPPORT\n')
        self.write(self.source / 'build/local-user-dir/private.txt', 'PRIVATE UNTRACKED DIRECTORY\n')
        before = tree(self.source)
        self.call('--targets', 'claude,codex,pi')
        self.assertFalse((self.claude / 'commands/private-local.md').exists())
        self.assertFalse((self.home / '.agents/skills/build-os-private-local').exists())
        state = self.installed()
        for name in ('local-user.txt', 'local-user-dir'):
            alias = self.claude / 'build' / name
            self.assertFalse(alias.exists() or alias.is_symlink())
            self.assertNotIn(str(alias), state['owned'])
        self.assertFalse((self.core / 'commands/private-local.md').exists())
        self.assertEqual(tree(self.source), before)
        env = dict(self.env)
        env.pop('BUILD_OS_REPO')
        result = subprocess.run([sys.executable, str(self.core / 'bin/build-config'), 'sync', '--global', '--targets', 'claude,codex,pi'],
                                cwd=self.project, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('unchanged', result.stdout)
        self.assertEqual(tree(self.source), before)

    def test_correction_existing_settings_mode_survives_merge_and_lifecycle(self):
        settings = self.claude / 'settings.json'
        original = '{"permissions":{"deny":["preserve"]},"custom":7}\n'
        self.write(settings, original)
        settings.chmod(0o600)
        self.call()
        self.assertEqual(settings.stat().st_mode & 0o777, 0o600)
        self.assertEqual(json.loads(settings.read_text())['permissions'], {'deny': ['preserve']})
        before = tree(self.home)
        self.call()
        self.assertEqual(tree(self.home), before)
        self.write(self.source / 'commands/ship.md', (self.source / 'commands/ship.md').read_text() + '\nUpgrade\n')
        self.call(env={**self.env, 'BUILD_OS_INSTALL_INTERRUPT_AFTER': '2'}, rc=86)
        self.call('recover')
        self.assertEqual(settings.stat().st_mode & 0o777, 0o600)
        settings.chmod(0o640)
        changed = tree(self.home)
        self.call(rc=2)
        self.assertEqual(tree(self.home), changed)
        settings.chmod(0o600)
        self.call('rollback')
        self.assertEqual(settings.read_text(), original)
        self.assertEqual(settings.stat().st_mode & 0o777, 0o600)
        self.call()
        self.call('remove')
        self.assertEqual(settings.read_text(), original)
        self.assertEqual(settings.stat().st_mode & 0o777, 0o600)

    def test_correction_legacy_personal_modes_survive_migration_and_lifecycle(self):
        config = self.claude / 'build/config.yaml'
        preferences = self.claude / 'build/memory/collaboration.md'
        self.write(config, '{}\n')
        self.write(preferences, 'Private collaboration preferences\n')
        for path in (config, preferences):
            path.chmod(0o600)
        self.manifest(config, preferences)
        self.call()
        for path in (self.config / 'config.yaml', self.config / 'collaboration.md', config, preferences):
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        before = tree(self.home)
        self.call()
        self.assertEqual(tree(self.home), before)
        self.write(self.source / 'commands/ship.md', (self.source / 'commands/ship.md').read_text() + '\nUpgrade\n')
        self.call(env={**self.env, 'BUILD_OS_INSTALL_INTERRUPT_AFTER': '2'}, rc=86)
        self.call('recover')
        for path in (config, preferences):
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.call('rollback')
        self.assertFalse(config.is_symlink())
        self.assertFalse(preferences.is_symlink())
        for path in (config, preferences):
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.call()
        self.call('remove')
        for path in (self.config / 'config.yaml', self.config / 'collaboration.md', config, preferences):
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_correction_new_personal_files_have_private_defaults(self):
        self.call()
        for path in (self.config / 'config.yaml', self.config / 'collaboration.md', self.claude / 'settings.json'):
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_claude_legacy_hook_transport_migrates_without_duplicate_execution(self):
        import shlex
        bindings = (("isolation-guard", "Edit|Write|MultiEdit|NotebookEdit"),
                    ("plan-redirect", "EnterPlanMode"), ("worktree-guard", "Bash"))
        entries = [{"matcher": matcher, "hooks": [{"type": "command", "command": shlex.quote(str(self.claude / f"build/hooks/{name}.sh"))}]}
                   for name, matcher in bindings]
        unrelated = {"matcher": "Bash", "hooks": [{"type": "command", "command": "/user/hooks/worktree-guard.sh"}]}
        # Same basename and extra shell syntax never establish transport identity.
        composite = {"matcher": "Bash", "hooks": [{"type": "command", "command": shlex.quote(str(self.claude / "build/hooks/worktree-guard.sh")) + " --custom"}]}
        entries += [unrelated, composite]
        original = json.dumps({"hooks": {"PreToolUse": entries}, "custom": 7}) + "\n"
        settings = self.claude / "settings.json"
        self.write(settings, original)
        settings.chmod(0o600)
        self.call()
        merged = json.loads(settings.read_text())
        hooks = merged["hooks"]["PreToolUse"]
        for name, matcher in bindings:
            canonical = shlex.quote(str(self.core / f"build/hooks/{name}.sh"))
            active = [h for e in hooks if e.get("matcher") == matcher for h in e["hooks"]
                      if h.get("command") in (canonical, shlex.quote(str(self.claude / f"build/hooks/{name}.sh")))]
            self.assertEqual(active, [{"type": "command", "command": canonical}])
        self.assertIn(unrelated, hooks)
        self.assertIn(composite, hooks)
        self.assertEqual(merged["custom"], 7)
        self.assertEqual(settings.stat().st_mode & 0o777, 0o600)
        before = tree(self.home)
        self.call()
        self.assertEqual(tree(self.home), before)
        self.call("rollback")
        self.assertEqual(settings.read_text(), original)
        self.assertEqual(settings.stat().st_mode & 0o777, 0o600)
        self.call()
        self.call("remove")
        self.assertEqual(settings.read_text(), original)

    def test_claude_hook_migration_consolidates_exact_transports_preserves_custom_hooks(self):
        import shlex
        canonical = shlex.quote(str(self.core / "build/hooks/worktree-guard.sh"))
        legacy = shlex.quote(str(self.claude / "build/hooks/worktree-guard.sh"))
        custom = {"type": "command", "command": "/user/hooks/worktree-guard.sh", "timeout": 17}
        wrong_matcher = {"matcher": "Read", "hooks": [{"type": "command", "command": legacy}]}
        custom_options = {"matcher": "Bash", "hooks": [{"type": "command", "command": "/user/alternate/worktree-guard.sh", "timeout": 19}]}
        entries = [{"matcher": "Bash", "hooks": [{"type": "command", "command": canonical}]},
                   {"matcher": "Bash", "hooks": [{"type": "command", "command": legacy}]},
                   {"matcher": "Bash", "hooks": [{"type": "command", "command": legacy}, custom]},
                   wrong_matcher, custom_options]
        settings = self.claude / "settings.json"
        original = json.dumps({"hooks": {"PreToolUse": entries}}) + "\n"
        self.write(settings, original)
        before = tree(self.home)
        self.call("--dry-run")
        self.assertEqual(tree(self.home), before)
        self.call()
        hooks = json.loads(settings.read_text())["hooks"]["PreToolUse"]
        exact = [h for e in hooks if e.get("matcher") == "Bash" for h in e["hooks"]
                 if h == {"type": "command", "command": canonical} or h == {"type": "command", "command": legacy}]
        self.assertEqual(exact, [{"type": "command", "command": canonical}])
        self.assertTrue(all(e["hooks"] for e in hooks))
        self.assertIn({"matcher": "Bash", "hooks": [custom]}, hooks)
        self.assertIn(wrong_matcher, hooks)
        self.assertIn(custom_options, hooks)
        self.call("remove")
        self.assertEqual(settings.read_text(), original)

    def test_customized_known_claude_hook_conflicts_before_any_publication(self):
        import shlex
        for root in (self.claude, self.core):
            command = shlex.quote(str(root / "build/hooks/worktree-guard.sh"))
            for customize_entry in (False, True):
                hook = {"type": "command", "command": command}
                entry = {"matcher": "Bash", "hooks": [hook]}
                (entry if customize_entry else hook)["timeout"] = 19
                settings = {"hooks": {"PreToolUse": [entry]}}
                self.write(self.claude / "settings.json", json.dumps(settings) + "\n")
                before = tree(self.home)
                result = self.call(rc=2)
                self.assertIn("customized Build OS hook conflict", result.stderr)
                self.assertEqual(tree(self.home), before)

    def test_fresh_mixed_snapshot_preferences_settings_and_idempotence(self):
        self.write(self.claude / 'settings.json', '{"permissions":{"deny":["secret"]},"custom":7}\n')
        self.call('--targets', 'claude,codex,pi', '--source-root', str(self.source))
        self.installed()
        skills = list((self.home / '.agents/skills').glob('*/SKILL.md'))
        self.assertEqual(len(skills), 14)
        self.assertTrue(all('Select the harness and surface explicitly' in p.read_text() for p in skills))
        settings = json.loads((self.claude / 'settings.json').read_text())
        self.assertEqual(settings['permissions'], {'deny': ['secret']})
        self.assertEqual(settings['custom'], 7)
        self.assertTrue((self.claude / 'build/config.yaml').is_symlink())
        self.assertEqual((self.claude / 'build/config.yaml').resolve(), self.config / 'config.yaml')
        before = tree(self.home)
        self.assertIn('unchanged', self.call('--targets', 'claude,codex,pi').stdout)
        self.assertEqual(tree(self.home), before)
        self.assertFalse((self.source / 'build/config.yaml').exists())
        self.assertFalse((self.source / 'build/memory/collaboration.md').exists())

    def test_dry_run_fresh_and_existing_write_nothing(self):
        before = tree(self.base)
        self.call('--dry-run', '--targets', 'pi,codex,claude')
        self.assertEqual(tree(self.base), before)
        self.assertFalse(self.home.exists())
        self.call()
        before = tree(self.base)
        self.call('--dry-run')
        self.assertEqual(tree(self.base), before)

    def test_source_immutability_canonical_propagation_and_edited_target(self):
        self.call()
        old = (self.core / 'commands/ship.md').read_bytes()
        with (self.source / 'commands/ship.md').open('a') as stream:
            stream.write('\nCanonical source update\n')
        self.assertEqual((self.core / 'commands/ship.md').read_bytes(), old)
        self.call('sync', '--global', '--source-root', str(self.source), cli='build-config')
        self.assertIn('Canonical source update', (self.claude / 'commands/ship.md').read_text())
        self.installed()
        target = self.claude / 'commands/ship.md'
        target.write_text(target.read_text() + '\nPersonal edit\n')
        before = tree(self.home)
        self.call(rc=2)
        self.assertEqual(tree(self.home), before)
        self.call('sync', '--global', '--force', cli='build-config', rc=2)
        self.assertEqual(tree(self.home), before)
        self.call('remove', rc=2)
        self.assertEqual(tree(self.home), before)
        self.call('rollback', rc=2)
        self.assertEqual(tree(self.home), before)

    def test_unknown_same_name_marker_and_custom_guidance_are_preserved(self):
        for path in (self.claude / 'CLAUDE.md', self.home / 'AGENTS.md'):
            self.write(path, 'Custom instructions and QUALITY_GATES=original\n')
        self.write(self.claude / 'commands/ship.md', '---\nmanaged: build-os\n---\nUnrelated personalized command\n')
        before = tree(self.home)
        result = self.call(rc=2)
        self.assertIn('unowned conflict', result.stderr)
        self.assertEqual(tree(self.home), before)
        (self.claude / 'commands/ship.md').unlink()
        self.call()
        self.assertEqual((self.claude / 'CLAUDE.md').read_text(), 'Custom instructions and QUALITY_GATES=original\n')
        self.installed()

    def test_materialized_legacy_requires_prior_digest_and_updates_stale_body(self):
        target = self.claude / 'commands/ship.md'
        self.write(target, '---\nname: ship\n---\nStale previously generated body\n')
        self.call(rc=2)
        self.manifest(target)
        self.call()
        self.assertNotIn('Stale previously', target.read_text())
        self.installed()
        self.call('remove')
        self.assertEqual(target.read_text(), '---\nname: ship\n---\nStale previously generated body\n')
        self.assertFalse(self.core.exists())
        self.assertTrue((self.config / 'config.yaml').exists())

    def test_trusted_symlink_migration_preserves_source_and_external_preferences(self):
        self.claude.mkdir(parents=True)
        commands = self.claude / 'commands'
        build = self.claude / 'build'
        commands.symlink_to(self.source / 'commands')
        build.symlink_to(self.source / 'build')
        self.write(self.source / 'build/config.yaml', 'default_model: inherit\n')
        self.write(self.source / 'build/memory/collaboration.md', 'Personal preference bytes\n')
        before = tree(self.source)
        self.call(rc=2)
        self.assertEqual(tree(self.source), before)
        self.manifest(commands, build)
        self.call()
        self.installed()
        self.assertFalse(commands.is_symlink())
        self.assertEqual(tree(self.source), before)
        self.assertEqual((self.config / 'collaboration.md').read_text(), 'Personal preference bytes\n')
        self.assertEqual((build / 'memory/collaboration.md').resolve(), self.config / 'collaboration.md')
        self.call()
        self.call('rollback')  # Last successful transaction is migration (repeat is no-op).
        self.assertTrue(commands.is_symlink())
        self.assertEqual(build.resolve(), self.source / 'build')
        self.assertEqual(tree(self.source), before)

    def test_trusted_parent_cannot_adopt_unknown_or_edited_linked_workflow(self):
        self.claude.mkdir(parents=True)
        commands = self.claude / 'commands'
        commands.symlink_to(self.source / 'commands')
        manifest = self.manifest(commands)
        recorded = json.loads(manifest.read_text())
        # A parent record without child output provenance is insufficient.
        del recorded['outputs'][str(commands / 'ship.md')]
        manifest.write_text(json.dumps(recorded))
        before = tree(self.home)
        self.call(rc=2)
        self.assertEqual(tree(self.home), before)
        manifest = self.manifest(commands)
        self.write(self.source / 'commands/ship.md', (self.source / 'commands/ship.md').read_text() + '\nPersonal legacy child\n')
        before = tree(self.home)
        source_before = tree(self.source)
        self.call(rc=2)
        self.assertEqual(tree(self.home), before)
        self.assertEqual(tree(self.source), source_before)

    def test_differing_config_preferences_and_invalid_settings_never_reset(self):
        cases = [('config.yaml', 'config.yaml'), ('collaboration.md', 'memory/collaboration.md')]
        for neutral, legacy in cases:
            self.write(self.config / neutral, 'one\n')
            self.write(self.claude / 'build' / legacy, 'two\n')
            before = tree(self.home)
            self.call(rc=2)
            self.assertEqual(tree(self.home), before)
            (self.config / neutral).unlink()
            (self.claude / 'build' / legacy).unlink()
        for content in ('{', '[]', '{"hooks":[]}', '{"worktree":{"baseRef":"main"}}'):
            self.write(self.claude / 'settings.json', content)
            before = tree(self.home)
            self.call(rc=2)
            self.assertEqual(tree(self.home), before)

    def test_validation_failure_preserves_all_bytes(self):
        self.call()
        self.write(self.source / 'adapters/claude/entrypoints.json', '{"schemaVersion":1,"commands":{}}')
        before = tree(self.home)
        self.call('--targets', 'pi,claude,codex', rc=2)
        self.assertEqual(tree(self.home), before)

    def test_real_activation_failures_reverse_snapshot_entrypoint_compat_settings_state(self):
        self.call()
        self.write(self.source / 'commands/ship.md', (self.source / 'commands/ship.md').read_text() + '\nUpdated\n')
        original_core = os.readlink(self.core)
        original_state = (self.config / 'installation.json').read_bytes()
        original_command = (self.claude / 'commands/ship.md').read_bytes()
        original_settings = (self.claude / 'settings.json').read_bytes()
        for index in (1, 2, 3):
            result = self.call(env={**self.env, 'BUILD_OS_INSTALL_FAIL_AFTER': str(index)}, rc=2)
            self.assertIn('injected activation failure', result.stderr)
            self.assertEqual(os.readlink(self.core), original_core)
            self.assertEqual((self.config / 'installation.json').read_bytes(), original_state)
            self.assertEqual((self.claude / 'commands/ship.md').read_bytes(), original_command)
            self.assertEqual((self.claude / 'settings.json').read_bytes(), original_settings)
            self.installed()
            self.assertFalse((self.config / 'pending-transaction.json').exists())

    def test_hard_interruption_and_recover_every_fresh_publication_boundary(self):
        # A dry-run reports the real operation count. Interrupt the actual process
        # at every publication boundary, including settings and ownership commit.
        count = int(self.call('--dry-run').stdout.split('dry-run: ')[1].split()[0])
        for index in range(1, count + 1):
            with self.subTest(index=index):
                self.call(env={**self.env, 'BUILD_OS_INSTALL_INTERRUPT_AFTER': str(index)}, rc=86)
                self.call(rc=2)  # Pending journal blocks further publication.
                self.call('recover')
                self.assertFalse(self.core.exists())
                self.assertFalse((self.config / 'installation.json').exists())
                self.assertFalse((self.claude / 'settings.json').exists())
                self.assertFalse((self.claude / 'commands/approve.md').exists())
        self.call()
        self.installed()

    def test_partially_started_publication_preserves_old_file_and_recovers_link_gap(self):
        self.call()
        target = self.claude / 'commands/ship.md'
        prior = target.read_bytes()
        state = (self.config / 'installation.json').read_bytes()
        self.write(self.source / 'commands/ship.md', (self.source / 'commands/ship.md').read_text() + '\nUpdate\n')
        self.call(env={**self.env, 'BUILD_OS_INSTALL_FAIL_PUBLISH_PATH': str(target)}, rc=2)
        self.assertEqual(target.read_bytes(), prior)
        self.assertEqual((self.config / 'installation.json').read_bytes(), state)
        self.installed()
        self.call('remove')
        # A known link->directory intermediate is recorded in the persisted journal.
        commands = self.claude / 'commands'
        commands.rmdir()
        commands.symlink_to(self.source / 'commands')
        self.manifest(commands)
        self.call(env={**self.env, 'BUILD_OS_INSTALL_INTERRUPT_DIRECTORY_PATH': str(commands)}, rc=87)
        self.assertFalse(commands.exists())
        self.call('recover')
        self.assertTrue(commands.is_symlink())

    def test_interrupted_upgrade_restores_prior_usable_install_at_every_boundary(self):
        self.call()
        prior = (self.config / 'installation.json').read_bytes()
        prior_core = os.readlink(self.core)
        self.write(self.source / 'commands/ship.md', (self.source / 'commands/ship.md').read_text() + '\nUpgrade\n')
        count = int(self.call('--dry-run').stdout.split('dry-run: ')[1].split()[0])
        for index in range(1, count + 1):
            self.call(env={**self.env, 'BUILD_OS_INSTALL_INTERRUPT_AFTER': str(index)}, rc=86)
            self.call('recover')
            self.assertEqual((self.config / 'installation.json').read_bytes(), prior)
            self.assertEqual(os.readlink(self.core), prior_core)
            self.installed()
            result = subprocess.run([sys.executable, str(self.core / 'bin/build-config'), 'self-test'],
                                    env=self.env, cwd=self.project, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_interrupted_legacy_directory_links_recover_all_publication_boundaries(self):
        self.claude.mkdir(parents=True)
        commands, build = self.claude / 'commands', self.claude / 'build'
        commands.symlink_to(self.source / 'commands')
        build.symlink_to(self.source / 'build')
        self.write(self.source / 'build/config.yaml', '{}\n')
        self.write(self.source / 'build/memory/collaboration.md', 'Legacy preferences\n')
        self.manifest(commands, build)
        before = tree(self.source)
        self.write(self.claude / 'settings.json', '{"custom":7,"permissions":{"deny":["preserve"]}}\n')
        prior_settings = (self.claude / 'settings.json').read_bytes()
        count = int(self.call('--dry-run').stdout.split('dry-run: ')[1].split()[0])
        for index in range(1, count + 1):
            with self.subTest(index=index):
                self.call(env={**self.env, 'BUILD_OS_INSTALL_INTERRUPT_AFTER': str(index)}, rc=86)
                self.call('recover')
                self.assertTrue(commands.is_symlink())
                self.assertEqual(build.resolve(), self.source / 'build')
                self.assertEqual(tree(self.source), before)
                self.assertEqual((self.claude / 'settings.json').read_bytes(), prior_settings)
                self.assertFalse((self.config / 'installation.json').exists())
        self.call()
        self.installed()

    def test_pending_recovery_protects_later_user_edit_before_any_reversal(self):
        self.call()
        self.write(self.source / 'commands/ship.md', (self.source / 'commands/ship.md').read_text() + '\nUpgrade\n')
        self.call(env={**self.env, 'BUILD_OS_INSTALL_INTERRUPT_AFTER': '2'}, rc=86)
        target = self.claude / 'commands/ship.md'
        original = target.read_bytes()
        target.write_text(target.read_text() + '\nUser edit during interruption\n')
        before = tree(self.home)
        self.call('rollback', rc=2)
        self.assertEqual(tree(self.home), before)
        self.call('recover', rc=2)
        self.assertEqual(tree(self.home), before)
        target.write_bytes(original)
        self.call('recover')
        self.installed()

    def test_legacy_recovery_preserves_unrecorded_added_child(self):
        self.claude.mkdir(parents=True)
        commands = self.claude / 'commands'
        commands.symlink_to(self.source / 'commands')
        self.manifest(commands)
        self.call(env={**self.env, 'BUILD_OS_INSTALL_INTERRUPT_AFTER': '2'}, rc=86)
        self.write(commands / 'user-added.md', 'User content after interruption\n')
        before = tree(self.home)
        self.call('recover', rc=2)
        self.assertEqual(tree(self.home), before)
        (commands / 'user-added.md').unlink()
        self.call('recover')
        self.assertTrue(commands.is_symlink())

    def test_rollback_restores_prior_coherent_install_and_preserves_custom_files(self):
        self.call()
        first = json.loads((self.config / 'installation.json').read_text())
        original = os.readlink(self.core)
        self.write(self.claude / 'commands/custom.md', 'User command\n')
        self.write(self.source / 'commands/ship.md', (self.source / 'commands/ship.md').read_text() + '\nUpdated\n')
        self.call()
        self.call('rollback')
        self.assertEqual(os.readlink(self.core), original)
        self.assertEqual(json.loads((self.config / 'installation.json').read_text()), first)
        self.assertEqual((self.claude / 'commands/custom.md').read_text(), 'User command\n')
        self.installed()
        self.call('remove')
        self.assertEqual((self.claude / 'commands/custom.md').read_text(), 'User command\n')

    def test_scaffold_missing_only_neutral_and_preview(self):
        self.write(self.project / 'AGENTS.md', 'custom QUALITY_GATES=original')
        self.write(self.project / 'CLAUDE.md', 'custom native bridge')
        self.write(self.project / 'memory/MEMORY.md', 'custom memory')
        self.write(self.project / '.build/config.yaml', 'custom configuration')
        before = tree(self.project)
        self.env['BUILD_OS_HOME'] = str(self.source)
        args = ('Test [name]', '--dir', str(self.project), '--lang', 'python', '--no-git', '--yes')
        self.call(*args, '--dry-run', cli='new-project')
        self.assertEqual(tree(self.project), before)
        self.call(*args, cli='new-project')
        for path, value in before.items():
            self.assertEqual(tree(self.project)[path], value)
        after = tree(self.project)
        self.call(*args, cli='new-project')
        self.assertEqual(tree(self.project), after)
        fresh = self.base / 'fresh project'
        self.call('Fresh', '--dir', str(fresh), '--lang', 'python', '--no-git', '--yes', cli='new-project')
        self.assertIn('QUALITY_GATES="ruff check . && pytest"', (fresh / 'AGENTS.md').read_text())
        self.assertIn('Read `AGENTS.md`', (fresh / 'CLAUDE.md').read_text())

    def test_installed_cli_sync_uses_snapshot_without_checkout_or_git(self):
        self.call()
        env = dict(self.env)
        env.pop('BUILD_OS_REPO')
        self.write(self.config / 'config.yaml', 'default_model: inherit\n')
        # Invoke the installed utility; installed snapshots have no .git directory.
        result = subprocess.run([sys.executable, str(self.core / 'bin/build-config'), 'sync', '--global'],
                                cwd=self.project, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.installed()
        before = tree(self.home)
        result = subprocess.run([sys.executable, str(self.core / 'bin/build-config'), 'sync', '--global'],
                                cwd=self.project, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(tree(self.home), before)

    def test_selected_sync_native_shared_and_project_owned_deletion(self):
        self.call('sync', '--global', '--targets', 'codex,pi', '--harness', 'codex', cli='build-config')
        self.assertEqual(len(list((self.home / '.agents/skills').glob('*/SKILL.md'))), 14)
        self.assertFalse(self.claude.exists())
        self.call('sync', '--all', '--targets', 'codex,pi', '--harness', 'codex', cli='build-config')
        self.assertFalse((self.project / '.agents/skills').exists())
        self.write(self.project / '.build/config.yaml', 'default_model: sonnet\n')
        self.call('sync', '--project', cli='build-config')
        target = self.project / '.claude/commands/ship.md'
        target.write_text(target.read_text() + '\nUser edit\n')
        self.write(self.project / '.build/config.yaml', '{}\n')
        before = tree(self.project)
        self.call('sync', '--project', '--force', cli='build-config', rc=2)
        self.assertEqual(tree(self.project), before)


if __name__ == '__main__':
    unittest.main()
