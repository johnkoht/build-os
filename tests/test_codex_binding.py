"""Actual installer/config CLI checks; native product scenarios are recorded separately."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tomllib
import unittest

import test_installation as installation

ROOT = Path(__file__).resolve().parents[1]


class CodexBindingTests(unittest.TestCase):
    setUp = installation.InstallationTests.setUp
    call = installation.InstallationTests.call
    write = installation.InstallationTests.write

    def native_agent(self, path, name='build_os_developer', model=None):
        data = {'name': name, 'description': 'authored agent', 'developer_instructions': 'Keep authored instructions.'}
        if model is not None:
            data['model'] = model
        self.write(path, '\n'.join(f'{k} = {json.dumps(v)}' for k, v in data.items()) + '\n')

    def test_owned_metadata_and_dynamic_roles_preserve_canonical_bodies_and_native_settings(self):
        native = Path(self.env['CODEX_HOME'])
        self.write(native / 'config.toml', 'model = "personal-model"\n')
        self.write(self.project / 'AGENTS.override.md', 'Authored override\n')
        self.call('--targets', 'codex,pi')
        for canonical in (self.source / 'commands').glob('*.md'):
            if not canonical.read_text().startswith('---\n'):
                continue
            skill = self.home / '.agents/skills' / ('build-os-' + canonical.stem) / 'SKILL.md'
            self.assertTrue(skill.read_text().endswith(canonical.read_text().split('\n---\n', 1)[1]))
            self.assertNotIn('Adapter selection:** codex', skill.read_text())
        policy = self.home / '.agents/skills/build-os-approve/agents/openai.yaml'
        self.assertEqual(policy.read_text(), 'policy:\n  allow_implicit_invocation: false\n')
        roles = list((native / 'agents').glob('*.toml'))
        self.assertEqual(len(roles), 5)
        for path in roles:
            data = tomllib.loads(path.read_text())
            self.assertEqual(set(data), {'name', 'description', 'developer_instructions'})
            self.assertRegex(data['name'], r'^build_os_[a-z_]+$')
            self.assertIn('.build/expertise', data['developer_instructions'])
            self.assertIn('.build/agents/<persona>.md', data['developer_instructions'])
            self.assertIn('build/agents/' + data['name'].removeprefix('build_os_').replace('_', '-') + '.md', data['developer_instructions'])
        before = installation.tree(self.home)
        self.call('--targets', 'codex,pi')
        self.assertEqual(installation.tree(self.home), before)
        self.call('remove')
        self.assertEqual((native / 'config.toml').read_text(), 'model = "personal-model"\n')
        self.assertEqual((self.project / 'AGENTS.override.md').read_text(), 'Authored override\n')
        self.assertFalse(policy.exists())
        self.assertFalse(any(p.exists() for p in roles))

    def test_global_project_generation_has_one_owned_discovery_and_role_binding(self):
        args = ('sync', '--all', '--harness', 'codex', '--targets', 'codex,pi')
        self.call(*args, cli='build-config')
        self.assertEqual(len(list((self.home / '.agents/skills').glob('*/SKILL.md'))), 14)
        self.assertFalse((self.project / '.agents/skills').exists())
        self.assertFalse((self.project / '.codex/agents').exists())
        before = installation.tree(self.home)
        self.call(*args, cli='build-config')
        self.assertEqual(installation.tree(self.home), before)
        self.call('sync', '--project', '--harness', 'codex', '--targets', 'codex,pi', cli='build-config')
        self.assertEqual(installation.tree(self.home), before)

    def test_authored_global_skill_cannot_silently_replace_project_discovery(self):
        skill = self.home / '.agents/skills/build-os-plan/SKILL.md'
        self.write(skill, 'Authored same-name skill\n')
        before = installation.tree(self.base)
        self.call('sync', '--project', '--harness', 'codex', cli='build-config', rc=2)
        self.assertEqual(installation.tree(self.base), before)
        self.call('--targets', 'codex', rc=2)
        self.assertEqual(installation.tree(self.base), before)

    def test_native_skill_duplicate_is_a_prepublication_conflict(self):
        for directory in (self.project / '.codex/skills', self.base / '.agents/skills'):
            path = directory / 'build-os-plan/SKILL.md'
            self.write(path, 'Authored duplicate\n')
            before = installation.tree(self.base)
            result = self.call('--targets', 'codex', rc=2)
            self.assertIn('duplicate skill discovery conflict', result.stderr)
            self.assertEqual(installation.tree(self.base), before)
            path.unlink()

    def assert_global_reuse_rejects_duplicate(self, directory):
        self.call('--targets', 'codex,pi')
        duplicate = directory / 'build-os-plan/SKILL.md'
        self.write(duplicate, '---\nname: build-os-plan\ndescription: Authored workflow\n---\nPreserve authored duplicate.\n')
        for targets in ('codex', 'codex,pi'):
            with self.subTest(targets=targets):
                before = installation.tree(self.base)
                result = subprocess.run([sys.executable, str(self.source / 'bin/build-config'),
                                         'sync', '--project', '--harness', 'codex', '--targets', targets],
                                        cwd=self.project, env=self.env, capture_output=True, text=True)
                self.assertEqual(installation.tree(self.base), before)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn('duplicate skill discovery conflict', result.stderr)
                self.assertIn(str(duplicate), result.stderr)

    def test_global_reuse_rejects_authored_project_native_duplicate(self):
        self.assert_global_reuse_rejects_duplicate(self.project / '.codex/skills')

    def test_global_reuse_rejects_authored_project_shared_duplicate(self):
        self.assert_global_reuse_rejects_duplicate(self.project / '.agents/skills')

    def test_global_reuse_rejects_authored_ancestor_shared_duplicate(self):
        self.assert_global_reuse_rejects_duplicate(self.base / '.agents/skills')

    def generate_global_outside_project(self):
        # Global publication does not scan descendants. The subsequent project
        # reconciliation must validate and retire its own recorded output.
        result = subprocess.run([sys.executable, str(self.source / 'bin/build-config'),
                                 'sync', '--global', '--harness', 'codex', '--targets', 'codex,pi'],
                                cwd=self.base, env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_owned_project_discovery_retires_safely_to_global_and_repeats_unchanged(self):
        args = ('sync', '--project', '--harness', 'codex', '--targets', 'codex,pi')
        self.call(*args, cli='build-config')
        local = self.project / '.agents/skills/build-os-plan/SKILL.md'
        original = local.read_bytes()
        self.generate_global_outside_project()
        local.write_bytes(original + b'Personal edit\n')
        before = installation.tree(self.base)
        self.call(*args, cli='build-config', rc=2)
        self.assertEqual(installation.tree(self.base), before)
        local.write_bytes(original)
        self.call(*args, cli='build-config')
        self.assertFalse(any((self.project / '.agents/skills').glob('*/SKILL.md')))
        self.assertFalse(any((self.project / '.codex/agents').glob('*.toml')))
        self.assertFalse((self.project / '.agents/skills/build-os-approve/agents/openai.yaml').exists())
        self.assertEqual(len(list((self.home / '.agents/skills').glob('*/SKILL.md'))), 14)
        state = json.loads((self.project / '.build/generated.json').read_text())
        self.assertEqual(state['owned'], {})
        before = installation.tree(self.base)
        self.assertIn('unchanged', self.call(*args, cli='build-config').stdout)
        self.assertEqual(installation.tree(self.base), before)

    def test_global_reuse_cannot_retire_project_output_that_would_restore_a_duplicate(self):
        local = self.project / '.agents/skills/build-os-plan/SKILL.md'
        self.write(local, 'Trusted prior generated workflow\n')
        installation.InstallationTests.manifest(self, local)
        args = ('sync', '--project', '--harness', 'codex', '--targets', 'codex,pi')
        self.call(*args, cli='build-config')
        self.generate_global_outside_project()
        before = installation.tree(self.base)
        result = self.call(*args, cli='build-config', rc=2)
        self.assertIn('duplicate skill discovery conflict', result.stderr)
        self.assertEqual(installation.tree(self.base), before)

    def test_native_agent_identity_uses_name_and_preserves_authored_agents(self):
        native = Path(self.env['CODEX_HOME'])
        custom = native / 'agents/different-file.toml'
        self.native_agent(custom)
        before = installation.tree(self.base)
        result = self.call('--targets', 'codex', rc=2)
        self.assertIn('duplicate native agent name conflict', result.stderr)
        self.assertEqual(installation.tree(self.base), before)
        custom.unlink()
        self.native_agent(custom, name='custom-reviewer', model='personal-model')
        self.call('--targets', 'codex')
        original = custom.read_bytes()
        role = native / 'agents/build_os_developer.toml'
        role.write_text(role.read_text() + '\nmodel = "personal-model"\n')
        before = installation.tree(self.home)
        self.call('--targets', 'codex', rc=2)
        self.assertEqual(installation.tree(self.home), before)
        self.assertEqual(custom.read_bytes(), original)

    def test_invalid_owned_bindings_and_native_toml_never_publish(self):
        binding = self.source / 'adapters/codex/entrypoints.json'
        original = binding.read_text()
        valid = json.loads(original)
        invalid = [[], {}, {**valid, 'skills': {}}, {**valid, 'roles': []}, {**valid, 'schemaVersion': True}]
        bad_name = json.loads(original)
        bad_name['roles']['developer']['name'] = 'worker'
        invalid.append(bad_name)
        bad_policy = json.loads(original)
        bad_policy['skills']['approve']['policy']['allow_implicit_invocation'] = 0
        invalid.append(bad_policy)
        for data in invalid:
            binding.write_text(json.dumps(data))
            before = installation.tree(self.home)
            self.call('--targets', 'pi,codex', rc=2)
            self.assertEqual(installation.tree(self.home), before)
        binding.write_text(original)
        path = self.project / '.codex/agents/authored.toml'
        for data in ('[broken', 'name = "build-os-developer"\n', 'name = 1\n'):
            self.write(path, data)
            before = installation.tree(self.home)
            self.call('--targets', 'codex', rc=2)
            self.assertEqual(installation.tree(self.home), before)

    def test_native_model_conflict_and_malformed_binding_diagnostics_are_read_only(self):
        self.write(self.config / 'config.yaml', 'harnesses:\n  codex:\n    roles:\n      developer: inherit\n')
        path = self.project / '.codex/agents/authored.toml'
        self.native_agent(path, model='gpt-6-luna')
        self.write(self.project / 'AGENTS.md', 'shared\n')
        self.write(self.project / 'AGENTS.override.md', 'authored override\n')
        before = installation.tree(self.base)
        report = json.loads(self.call('--harness', 'codex', 'diagnose', cli='build-config').stdout)
        self.assertIsNone(report['observedModel'])
        self.assertEqual(report['nativeAgents'][0]['configuredModel'], 'gpt-6-luna')
        self.assertTrue(any('native agent model conflict' in w for w in report['warnings']))
        self.assertTrue(any(g['state'] == 'shadowed' for g in report['guidance']))
        self.assertEqual(installation.tree(self.base), before)
        path.write_text('malformed = [\n')
        result = self.call('--harness', 'codex', 'role', 'developer', cli='build-config')
        self.assertEqual(result.stdout, 'inherit\n')
        self.assertIn('invalid native agent', result.stderr)
        report = json.loads(self.call('--harness', 'codex', 'diagnose', cli='build-config').stdout)
        self.assertTrue(report['nativeAgents'][0].get('error'))
        self.assertEqual(report['selections']['role:developer']['effective'], 'inherit')

    def test_codex_metadata_and_roles_share_snapshot_and_recovery(self):
        self.call('--targets', 'codex')
        role = Path(self.env['CODEX_HOME']) / 'agents/build_os_reviewer.toml'
        old = role.read_bytes()
        state = (self.config / 'installation.json').read_bytes()
        self.write(self.source / 'adapters/codex/role-instructions.md', (self.source / 'adapters/codex/role-instructions.md').read_text() + '\nCanonical update\n')
        self.call('--targets', 'codex', env={**self.env, 'BUILD_OS_INSTALL_INTERRUPT_AFTER': '3'}, rc=86)
        self.call('recover')
        self.assertEqual(role.read_bytes(), old)
        self.assertEqual((self.config / 'installation.json').read_bytes(), state)
        self.call('--targets', 'codex')
        self.assertIn('Canonical update', role.read_text())
        self.call('rollback')
        self.assertEqual(role.read_bytes(), old)
        role.chmod(0o600)
        before = installation.tree(self.home)
        self.call('--targets', 'codex', rc=2)
        self.assertEqual(installation.tree(self.home), before)

    def test_installed_launcher_retains_selected_python_for_normal_calls(self):
        self.call('--targets', 'codex')
        launcher = self.home / 'bin/build-config'
        self.assertFalse(launcher.is_symlink())
        env = dict(self.env)
        env.pop('BUILD_OS_PYTHON')
        env.pop('BUILD_OS_REPO')
        for args in (('--harness', 'codex', 'sync', '--global'), ('--harness', 'codex', 'role', 'developer'), ('--harness', 'codex', 'diagnose')):
            result = subprocess.run([str(launcher), *args], cwd=self.project, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn('needs pyyaml', result.stderr)
            self.assertNotIn('requires Python 3.11', result.stderr)
        override = self.base / 'override-python'
        self.write(override, '#!/bin/sh\nexit 73\n')
        override.chmod(0o755)
        result = subprocess.run([str(launcher), 'diagnose'], cwd=self.project, env={**env, 'BUILD_OS_PYTHON': str(override)}, capture_output=True)
        self.assertEqual(result.returncode, 73)

    def test_missing_tomllib_preserves_legacy_and_stops_codex_publication(self):
        bootstrap = '''import builtins,runpy,sys
original=builtins.__import__
def no_toml(name,*args,**kwargs):
 if name == 'tomllib': raise ImportError('fixture missing parser')
 return original(name,*args,**kwargs)
builtins.__import__=no_toml
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')
'''
        cli = str(self.source / 'bin/build-config')
        def run(*args):
            return subprocess.run([sys.executable, '-c', bootstrap, cli, *args], cwd=self.project, env=self.env, capture_output=True, text=True)
        before = installation.tree(self.base)
        result = run('--harness', 'codex', 'sync', '--project')
        self.assertEqual(result.returncode, 2)
        self.assertIn('Python 3.11+', result.stderr)
        self.assertEqual(installation.tree(self.base), before)
        result = run('--harness', 'codex', 'role', 'developer')
        self.assertEqual((result.returncode, result.stdout), (0, 'inherit\n'))
        self.assertIn('Python 3.11+', result.stderr)
        self.assertEqual(run('self-test').returncode, 0)
        result = run('sync', '--global')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.claude / 'commands/approve.md').exists())


if __name__ == '__main__':
    unittest.main()
