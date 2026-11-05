"""Automatic reconciliation matrix through real CLI; explicit removal remains restorative."""
from contextlib import contextmanager
import json
from pathlib import Path
import subprocess
import sys
import unittest

import test_codex_binding as codex
import test_installation as installation

TARGETS = ('codex', 'codex,pi')
ROLE_NAMES = ('build_os_developer', 'build_os_reviewer', 'build_os_orchestrator',
              'build_os_gitboss', 'build_os_product_manager')


class RetirementMatrixTests(unittest.TestCase):
    @contextmanager
    def fixture(self):
        fixture = codex.CodexBindingTests()
        fixture.setUp()
        try:
            yield fixture
        finally:
            fixture.doCleanups()

    def sync(self, f, targets, scope='project', *extra):
        return subprocess.run([sys.executable, str(f.source / 'bin/build-config'), 'sync',
                               '--' + scope, '--harness', 'codex', '--targets', targets, *extra],
                              cwd=f.project if scope == 'project' else f.base,
                              env=f.env, capture_output=True, text=True)

    def setup_outputs(self, f, targets, project=True):
        if project:
            result = self.sync(f, targets)
            self.assertEqual(result.returncode, 0, result.stderr)
        result = self.sync(f, targets, 'global')
        self.assertEqual(result.returncode, 0, result.stderr)

    def conflict(self, f, targets):
        for extra in (('--dry-run',), ()):
            before = installation.tree(f.base)
            result = self.sync(f, targets, 'project', *extra)
            self.assertEqual((result.returncode, installation.tree(f.base) == before),
                             (2, True), result.stdout + result.stderr)
            self.assertTrue('conflict' in result.stderr or 'invalid native agent binding' in result.stderr, result.stderr)

    def paths(self, f, family):
        if family == 'native':
            relative = Path('.codex/agents/build_os_developer.toml')
            return f.project / relative, Path(f.env['CODEX_HOME']) / 'agents' / relative.name
        relative = Path('.agents/skills/build-os-plan/SKILL.md' if family == 'skill' else
                        '.agents/skills/build-os-approve/agents/openai.yaml')
        return f.project / relative, f.home / relative

    def record_edit(self, path, output, change):
        state = json.loads(path.read_text())
        change(state['owned'], str(output))
        path.write_text(json.dumps(state, indent=2) + '\n')

    def test_all_five_trusted_prior_native_names_conflict_before_restoration(self):
        for targets in TARGETS:
            for name in ROLE_NAMES:
                with self.subTest(targets=targets, name=name), self.fixture() as f:
                    local = f.project / '.codex/agents' / (name + '.toml')
                    f.native_agent(local, name=name)
                    local.chmod(0o640)
                    installation.InstallationTests.manifest(f, local)
                    self.setup_outputs(f, targets)
                    before = installation.tree(f.base)
                    result = self.sync(f, targets)
                    after = installation.tree(f.base)
                    diagnostic = f.call('--harness', 'codex', 'diagnose', cli='build-config')
                    agents = json.loads(diagnostic.stdout)['nativeAgents']
                    self.assertGreaterEqual(sum(a.get('name') == name for a in agents), 2)
                    self.assertEqual((result.returncode, after == before), (2, True), result.stdout + result.stderr)

    def test_absent_prior_skill_policy_and_roles_retire_and_repeat_for_both_targets(self):
        for targets in TARGETS:
            with self.subTest(targets=targets), self.fixture() as f:
                self.setup_outputs(f, targets)
                original = json.loads((f.project / '.build/generated.json').read_text())
                before = installation.tree(f.base)
                result = self.sync(f, targets, 'project', '--dry-run')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(installation.tree(f.base), before)
                self.assertEqual(self.sync(f, targets).returncode, 0)
                self.assertEqual(json.loads((f.project / '.build/generated.json').read_text())['owned'], {})
                self.assertFalse(list((f.project / '.agents/skills').glob('*/SKILL.md')))
                self.assertFalse(list((f.project / '.codex/agents').glob('*.toml')))
                self.assertFalse((f.project / '.agents/skills/build-os-approve/agents/openai.yaml').exists())
                before = installation.tree(f.base)
                self.assertIn('unchanged', self.sync(f, targets).stdout)
                self.assertEqual(installation.tree(f.base), before)
                # Explicit rollback intentionally restores recorded project output.
                f.call('--harness', 'codex', 'rollback', '--project', cli='build-config')
                self.assertEqual(json.loads((f.project / '.build/generated.json').read_text()), original)
                for path, record in original['owned'].items():
                    self.assertEqual(installation.descriptor(Path(path)), record['generated'])

    def test_project_family_provenance_and_current_state_conflicts_preserve_whole_tree(self):
        for targets in TARGETS:
            for family in ('skill', 'policy', 'native'):
                for mutation in ('authored', 'missing-ownership', 'origin', 'edited', 'mode'):
                    with self.subTest(targets=targets, family=family, mutation=mutation), self.fixture() as f:
                        self.setup_outputs(f, targets, project=mutation != 'authored')
                        local, global_path = self.paths(f, family)
                        if mutation == 'authored':
                            local.parent.mkdir(parents=True, exist_ok=True)
                            local.write_bytes(global_path.read_bytes())  # Identical bytes are not ownership.
                        elif mutation == 'missing-ownership':
                            self.record_edit(f.project / '.build/generated.json', local,
                                             lambda owned, key: owned.pop(key))
                        elif mutation == 'origin':
                            self.record_edit(f.project / '.build/generated.json', local,
                                             lambda owned, key: owned[key].update(origin='unexpected/origin'))
                        elif mutation == 'edited':
                            local.write_text(local.read_text() + '\n# Authored edit\n')
                        else:
                            local.chmod(0o600)
                        self.conflict(f, targets)

    def test_global_family_provenance_and_invalid_state_conflicts_preserve_whole_tree(self):
        for targets in TARGETS:
            for family in ('skill', 'policy', 'native'):
                for mutation in ('unknown', 'origin', 'edited', 'malformed'):
                    with self.subTest(targets=targets, family=family, mutation=mutation), self.fixture() as f:
                        self.setup_outputs(f, targets)
                        _, global_path = self.paths(f, family)
                        if mutation == 'unknown':
                            self.record_edit(f.config / 'installation.json', global_path,
                                             lambda owned, key: owned.pop(key))
                        elif mutation == 'origin':
                            self.record_edit(f.config / 'installation.json', global_path,
                                             lambda owned, key: owned[key].update(origin='unexpected/origin'))
                        else:
                            global_path.write_text('[broken = [\n' if mutation == 'malformed' else
                                                   global_path.read_text() + '\n# Edited global\n')
                        self.conflict(f, targets)

    def test_prior_files_links_and_ambiguous_content_conflict_for_all_neutral_families(self):
        for targets in TARGETS:
            for family in ('skill', 'policy', 'native'):
                for prior in ('same-name', 'symlink', 'malformed', 'different-name'):
                    with self.subTest(targets=targets, family=family, prior=prior), self.fixture() as f:
                        self.setup_outputs(f, targets)
                        local, _ = self.paths(f, family)
                        prior_file = f.base / 'preserved-prior.toml'
                        if prior == 'malformed':
                            prior_file.write_text('[malformed = [\n')
                        else:
                            f.native_agent(prior_file, name='different_name' if prior == 'different-name' else 'build_os_developer')
                        prior_file.chmod(0o640)
                        prior_state = installation.descriptor(prior_file)
                        if prior == 'symlink':
                            link = f.base / 'preserved-prior-link'
                            link.symlink_to(prior_file)
                            prior_state = installation.descriptor(link)
                        # Valid versioned legacy fixture state, not real-file adoption.
                        self.record_edit(f.project / '.build/generated.json', local,
                                         lambda owned, key: owned[key].update(previous=prior_state))
                        self.conflict(f, targets)

    def test_native_identity_collision_under_alternate_filename_preserves_everything(self):
        for targets in TARGETS:
            with self.subTest(targets=targets), self.fixture() as f:
                self.setup_outputs(f, targets)
                f.native_agent(f.project / '.codex/agents/authored-alternate.toml')
                self.conflict(f, targets)

    def test_late_common_retirement_conflict_does_not_publish_earlier_updates(self):
        for mutation in ('previous', 'origin'):
            with self.subTest(mutation=mutation), self.fixture() as f:
                self.assertEqual(self.sync(f, 'codex,pi').returncode, 0)
                local, _ = self.paths(f, 'skill')
                if mutation == 'previous':
                    prior = f.base / 'prior-skill'
                    prior.write_text('Preserved prior workflow\n')
                    descriptor = installation.descriptor(prior)
                    change = lambda owned, key: owned[key].update(previous=descriptor)
                else:
                    change = lambda owned, key: owned[key].update(origin='commands/wrong-workflow.md')
                self.record_edit(f.project / '.build/generated.json', local, change)
                (f.source / 'commands/plan.md').unlink()
                build = f.source / 'commands/build.md'
                build.write_text(build.read_text() + '\nEarlier queued source update\n')
                self.conflict(f, 'codex,pi')

    def test_late_native_and_policy_retirement_check_origin_from_actual_family(self):
        for family in ('native', 'policy'):
            with self.subTest(family=family), self.fixture() as f:
                self.assertEqual(self.sync(f, 'codex,pi').returncode, 0)
                state_path = f.project / '.build/generated.json'
                state = json.loads(state_path.read_text())
                if family == 'native':
                    # Stale owned native output is absent from current projection.
                    stale = f.project / '.codex/agents/retired.toml'
                    f.native_agent(stale, name='retired_native')
                    current, _ = self.paths(f, 'native')
                    record = dict(state['owned'][str(current)])
                    record.update(generated=installation.descriptor(stale),
                                  digest=installation.baseline(stale),
                                  origin='adapters/codex/entrypoints.json')
                    state['owned'][str(stale)] = record
                else:
                    stale, _ = self.paths(f, 'policy')
                    state['owned'][str(stale)]['origin'] = 'adapters/codex/role-instructions.md'
                    (f.source / 'commands/approve.md').unlink()
                state_path.write_text(json.dumps(state, indent=2) + '\n')
                build = f.source / 'commands/build.md'
                build.write_text(build.read_text() + '\nQueued update before stale retirement\n')
                self.conflict(f, 'codex,pi')

    def test_claude_equal_model_retirement_keeps_recorded_previous_restoration(self):
        with self.fixture() as f:
            local = f.project / '.claude/commands/plan.md'
            f.write(local, 'Trusted prior Claude command\n')
            local.chmod(0o640)
            prior = installation.descriptor(local)
            installation.InstallationTests.manifest(f, local)
            f.write(f.project / '.build/config.yaml', 'default_model: sonnet\n')
            f.call('sync', '--project', cli='build-config')
            generated = local.read_bytes()
            f.write(f.project / '.build/config.yaml', '{}\n')
            local.write_bytes(generated + b'Personal edit\n')
            before = installation.tree(f.base)
            f.call('sync', '--project', cli='build-config', rc=2)
            self.assertEqual(installation.tree(f.base), before)
            local.write_bytes(generated)
            f.call('sync', '--project', cli='build-config')
            self.assertEqual(installation.descriptor(local), prior)
            before = installation.tree(f.base)
            self.assertIn('unchanged', f.call('sync', '--project', cli='build-config').stdout)
            self.assertEqual(installation.tree(f.base), before)
