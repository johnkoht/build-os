"""Actual old install/materialization, then source-only upgrade (no installer).

This is automated entrypoint/bootstrap conformance, not native Claude inference.
"""
import io
import json
import os
from pathlib import Path
import shutil
import shlex
import subprocess
import sys
import tarfile
import tempfile
import unittest

from test_installation import baseline, tree

ROOT = Path(__file__).resolve().parents[1]


class LegacySourceUpgradeTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix='legacy source upgrade ')
        self.addCleanup(scratch.cleanup)
        self.base = Path(scratch.name).resolve()
        self.source = self.base / 'source'
        self.source.mkdir()
        archive = subprocess.check_output(['git', '-C', str(ROOT), 'archive', '9bb1d00'])
        with tarfile.open(fileobj=io.BytesIO(archive)) as tracked:
            tracked.extractall(self.source, filter='data') if sys.version_info >= (3, 12) else tracked.extractall(self.source)
        self.home = self.base / 'home'
        (self.home / '.claude').mkdir(parents=True)
        self.project = self.base / 'project'
        self.project.mkdir()
        interpreter = self.base / 'interpreter'
        interpreter.mkdir()
        (interpreter / 'python3').write_text('#!/bin/sh\nexec ' + shlex.quote(sys.executable) + ' \"$@\"\n')
        (interpreter / 'python3').chmod(0o755)
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith(('BUILD_OS_', 'CODEX_', 'PI_'))}
        self.env.update(HOME=str(self.home), PATH=str(interpreter) + os.pathsep + os.environ['PATH'],
                        PYTHONDONTWRITEBYTECODE='1', GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
        self.call('bash', str(self.source / 'install.sh'))
        self.personal = self.source / 'build/config.yaml'
        self.personal.write_text('default_model: sonnet\nroles:\n  developer: haiku\n')
        self.preferences = self.source / 'build/memory/collaboration.md'
        self.preferences.write_text('PERSONAL preferences: preserve exact bytes\n')
        self.personal.chmod(0o600)
        self.preferences.chmod(0o600)
        self.cli = self.home / '.local/bin/build-config'
        self.scaffold = self.home / '.local/bin/new-project'
        self.call(str(self.cli), 'sync', '--global')
        self.assertFalse((self.home / '.claude/commands').is_symlink())
        # A baseline is legitimate here: these bytes were just emitted by the
        # known old production generator, before the source upgrade.
        paths = list((self.home / '.claude/commands').glob('*.md'))
        self.manifest = self.base / 'prior-generated.json'
        self.manifest.write_text(json.dumps({'schemaVersion': 1, 'outputs': {str(p): baseline(p) for p in paths}}))
        self.old_commands = tree(self.home / '.claude/commands')
        self.saved_personal = [(p, p.read_bytes(), p.stat().st_mode & 0o777) for p in (self.personal, self.preferences)]
        # Upgrade tracked source only. Leave old generated commands, personal
        # untracked files and source-linked support/CLI exactly as installed.
        for name in subprocess.check_output(['git', '-C', str(ROOT), 'ls-files'], text=True).splitlines():
            current = ROOT / name
            if current.is_file():
                target = self.source / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(current, target)
        subprocess.run(['git', 'init', '-q', str(self.source)], env=self.env, check=True)
        subprocess.run(['git', '-C', str(self.source), 'add', '.'], env=self.env, check=True)

    def call(self, *command, rc=0, env=None):
        result = subprocess.run(command, cwd=self.project, env=env or self.env, input='\n', text=True, capture_output=True)
        self.assertEqual(result.returncode, rc, result.stdout + result.stderr)
        return result

    def preserved(self):
        for path, content, mode in self.saved_personal:
            self.assertEqual(path.read_bytes(), content)
            self.assertEqual(path.stat().st_mode & 0o777, mode)
        self.assertFalse((self.home / '.local/share/build-os').exists())

    def test_source_link_upgrade_resolves_only_known_claude_bootstrap(self):
        report = json.loads(self.call(str(self.cli), 'diagnose').stdout)
        self.assertEqual(report['coreRoot'], str(self.source))
        self.assertEqual(self.call(str(self.cli), 'role', 'developer').stdout, 'haiku\n')
        self.assertIn('sonnet', self.call(str(self.cli), 'show', 'plan').stdout)
        self.assertEqual(tree(self.home / '.claude/commands'), self.old_commands)
        selected = json.loads(self.call(str(self.cli), '--harness', 'claude', 'diagnose').stdout)
        self.assertEqual(selected['coreRoot'], str(self.source))
        self.assertEqual(selected['globalConfig'], str(self.home / '.config/build-os/config.yaml'))
        for guidance in ('build/AGENTS.md', 'build/runtime.md', 'CLAUDE.md', 'templates/project-agents.md'):
            self.assertIn('legacy Claude', (self.source / guidance).read_text())
        for role in ('developer', 'reviewer', 'orchestrator', 'gitboss', 'product-manager'):
            self.assertTrue((Path(report['coreRoot']) / f'build/agents/{role}.md').is_file())
        for harness in ('codex', 'pi'):
            other = json.loads(self.call(str(self.cli), '--harness', harness, 'diagnose').stdout)
            self.assertEqual(other['coreRoot'], str(self.home / '.local/share/build-os'))
        explicit = {**self.env, 'BUILD_OS_HOME': str(self.base / 'missing explicit core')}
        selected = json.loads(self.call(str(self.cli), 'diagnose', env=explicit).stdout)
        self.assertEqual(selected['coreRoot'], explicit['BUILD_OS_HOME'])
        self.preserved()

    def test_old_materialized_sync_conflicts_without_provenance_then_updates_with_prior_record(self):
        before = tree(self.home)
        failure = self.call(str(self.cli), 'sync', '--global', rc=2)
        self.assertIn('conflict', failure.stderr)
        self.assertEqual(tree(self.home), before)
        self.call(str(self.cli), 'sync', '--global', '--legacy-manifest', str(self.manifest))
        generated = (self.home / '.claude/commands/plan.md').read_text()
        self.assertIn('**Adapter selection:** claude', generated)
        self.assertIn('build/runtime.md', generated)
        self.assertIn('unchanged', self.call(str(self.cli), 'sync', '--global').stdout)
        self.call(str(self.cli), 'sync', '--project')
        self.preserved()

    def test_fallback_does_not_replace_existing_broken_or_invalid_core(self):
        neutral = self.home / '.local/share/build-os'
        neutral.mkdir(parents=True)
        self.assertEqual(json.loads(self.call(str(self.cli), 'diagnose').stdout)['coreRoot'], str(neutral))
        neutral.rmdir()
        neutral.symlink_to(self.base / 'absent snapshot')
        self.assertEqual(json.loads(self.call(str(self.cli), 'diagnose').stdout)['coreRoot'], str(neutral.resolve()))
        neutral.unlink()
        compatibility = self.home / '.claude/build'
        compatibility.unlink()
        # A directory with plausible files is not the known source-link layout.
        compatibility.mkdir()
        (compatibility / 'runtime.md').write_text('authored content\n')
        self.assertEqual(json.loads(self.call(str(self.cli), 'diagnose').stdout)['coreRoot'], str(neutral))
        self.preserved()

    def test_source_linked_scaffold_preserves_custom_project_and_emits_bootstrap(self):
        custom = {'AGENTS.md': '# Authored gates\n', 'CLAUDE.md': '# Authored Claude\n',
                  'memory/MEMORY.md': '# Existing memory\n', '.build/config.yaml': 'roles: {}\n'}
        for name, text in custom.items():
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.call(str(self.scaffold), 'Existing', '--dir', str(self.project), '--yes', '--no-git')
        for name, text in custom.items():
            self.assertEqual((self.project / name).read_text(), text)
        fresh = self.base / 'fresh'
        self.call(str(self.scaffold), 'Fresh', '--dir', str(fresh), '--lang', 'python', '--yes', '--no-git')
        self.assertIn('legacy Claude', (fresh / 'AGENTS.md').read_text())
        self.assertIn('ruff check . && pytest', (fresh / 'AGENTS.md').read_text())
        self.preserved()
