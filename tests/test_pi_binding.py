"""Production native subprocess bridge and actual installer; no credentials/models."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

import test_installation as installation

ROOT = Path(__file__).resolve().parents[1]


class PiBindingTests(unittest.TestCase):
    setUp = installation.InstallationTests.setUp
    call = installation.InstallationTests.call
    write = installation.InstallationTests.write

    def fixture(self):
        self.env['BUILD_OS_HOME'] = str(self.source)
        self.env['BUILD_OS_PYTHON'] = sys.executable
        self.env['BUILD_OS_PI_EXECUTABLE'] = str(self.base / 'pi')
        self.env['PATH'] = str(self.base) + os.pathsep + self.env['PATH']
        self.write(self.base / 'pi', '''#!/usr/bin/env python3
import json,os,sys,time
from pathlib import Path
Path(os.environ['PI_ARGUMENT_LOG']).write_text(json.dumps(sys.argv[1:]))
mode=os.environ.get('PI_FIXTURE_MODE','complete')
if mode=='crash': sys.exit(17)
if mode=='cancel':
 Path(os.environ['PI_PID_LOG']).write_text(str(os.getpid()))
 time.sleep(30)
r=json.loads(os.environ['PI_REPORT'])
if mode=='wrong-task': r['task']='other'
if mode=='wrong-workspace': r['workspace']='/other'
if mode=='empty-checks': r['checks']=[]
if mode=='malformed': print('invalid-json');sys.exit(0)
print(json.dumps({'type':'session','id':'native-fixture-session','cwd':os.getcwd()}))
if mode=='missing': sys.exit(0)
selection=sys.argv[sys.argv.index('--model')+1] if '--model' in sys.argv else sys.argv[sys.argv.index('--models')+1]
provider,model=selection.split('/',1)
if mode=='wrong-model': model='wrong'
print(json.dumps({'type':'message_end','message':{'role':'assistant','provider':provider,'model':model,'stopReason':'stop','content':[{'type':'text','text':json.dumps(r)}]}}))
print(json.dumps({'type':'agent_settled','aborted':False}))
''')
        (self.base / 'pi').chmod(0o755)
        for name in ('plan.md', 'prd.json', 'pre-mortem.md', 'working-memory.md'):
            self.write(self.project / 'plans/example' / name,
                       json.dumps({'userStories': [{'id': 'one'}]}) if name == 'prd.json' else 'Committed planning context\n')
        self.write(self.project / 'src/value.txt', 'BASE\n')
        def git(*args):
            r = subprocess.run(['git', '-C', str(self.project), *args], env=self.env, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            return r.stdout.strip()
        git('init', '-b', 'main')
        git('config', 'user.name', 'Fixture')
        git('config', 'user.email', 'fixture@example.invalid')
        git('add', '.')
        git('commit', '-m', 'committed plan')
        base = git('rev-parse', 'HEAD')
        self.workspace = self.base / 'isolated'
        git('worktree', 'add', '-b', 'task/pi', str(self.workspace), base)
        self.request = {'task': 'one', 'phase': 'execution', 'role': 'developer', 'workspace': str(self.workspace),
                        'base': base, 'branch': 'task/pi', 'prompt': 'Preserve "quoted args"\nsecond line',
                        'readFiles': [str(self.workspace / 'plans/example' / n) for n in ('plan.md', 'prd.json', 'pre-mortem.md', 'working-memory.md')]}
        report = {k: self.request[k] for k in ('task', 'phase', 'role', 'workspace', 'base', 'branch')}
        report.update(state='COMPLETE', checks=['actual fixture check'], summary='Fixture completion')
        self.env.update(PI_REPORT=json.dumps(report), PI_ARGUMENT_LOG=str(self.base / 'args.json'), PI_PID_LOG=str(self.base / 'pid'))

    def bridge(self, request=None, mode='complete', cancel=False, parent='fixture/parent'):
        self.env['PI_FIXTURE_MODE'] = mode
        script = self.base / 'run.mjs'
        script.write_text('import {runRole} from ' + json.dumps((self.source / 'adapters/pi/role-bridge.ts').as_uri()) + ';\n'
                          'const controller=new AbortController();\n' +
                          ('setTimeout(()=>controller.abort(),300);\n' if cancel else '') +
                          'console.log(JSON.stringify(await runRole(' + json.dumps(request if request is not None else self.request) + ',' +
                          json.dumps(str(self.workspace)) + ',' + json.dumps(str(self.source)) + ',' + json.dumps(parent) + ',controller.signal)));\n')
        result = subprocess.run(['node', str(script)], cwd=self.workspace, env=self.env, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_separate_native_header_and_report_arguments_and_inherit(self):
        self.fixture()
        result = self.bridge()
        self.assertEqual(result['state'], 'COMPLETE', result)
        self.assertEqual(result['session'], 'native-fixture-session')
        self.assertEqual(result['observedModel'], 'fixture/parent')
        args = json.loads((self.base / 'args.json').read_text())
        self.assertNotIn('--model', args)
        self.assertEqual(args[args.index('--models') + 1], 'fixture/parent')
        self.assertIn(self.request['prompt'], args[-1])
        self.assertIn('--no-session', args)
        self.assertIn('--no-mcp', args)
        self.assertIn('build/agents/developer.md', args[-1])
        self.assertIn('.build/expertise', args[-1])

    def test_exact_role_model_uses_role_chain(self):
        self.fixture()
        self.write(self.config / 'config.yaml', 'harnesses:\n  pi:\n    default_model: wrong\n    roles:\n      developer: fixture/exact\n')
        catalog = self.base / 'catalog.json'
        catalog.write_text(json.dumps({'providers': {'fixture': {'models': [{'id': 'exact'}]}}}))
        self.env['BUILD_OS_PI_MODEL_CATALOG'] = str(catalog)
        result = self.bridge()
        self.assertEqual(result['configuredModel'], 'fixture/exact')
        args = json.loads((self.base / 'args.json').read_text())
        self.assertEqual(args[args.index('--model') + 1], 'fixture/exact')

    def test_wrong_task_workspace_missing_malformed_crash_and_checks_block(self):
        self.fixture()
        for mode in ('wrong-task', 'wrong-workspace', 'missing', 'malformed', 'crash', 'empty-checks', 'wrong-model'):
            with self.subTest(mode=mode):
                result = self.bridge(mode=mode)
                self.assertEqual(result['state'], 'INCOMPLETE')
                self.assertTrue(result['error'])

    def test_cancellation_stops_child(self):
        self.fixture()
        result = self.bridge(mode='cancel', cancel=True)
        self.assertEqual(result['state'], 'INCOMPLETE')
        self.assertIn('Cancelled', result['error'])
        if (self.base / 'pid').exists():
            with self.assertRaises(ProcessLookupError):
                os.kill(int((self.base / 'pid').read_text()), 0)

    def test_invalid_input_and_identity_stop_before_spawn(self):
        self.fixture()
        for change in ({'workspace': str(self.project)}, {'task': 'absent'}, {'branch': 'main'}, {'base': 'bad'}, {'readFiles': []}, {'role': 'unknown'}, {'phase': 'unknown'}, {'unknown': True}):
            with self.subTest(change=change):
                result = self.bridge({**self.request, **change})
                self.assertEqual(result['state'], 'INCOMPLETE')
                self.assertFalse((self.base / 'args.json').exists())

    def test_missing_parent_model_stops_inherit_before_spawn(self):
        self.fixture()
        result = self.bridge(parent=None)
        self.assertEqual(result['state'], 'INCOMPLETE')
        self.assertIn('Parent native model identity unavailable', result['error'])
        self.assertFalse((self.base / 'args.json').exists())

    def test_unavailable_runtime_is_actionable(self):
        self.fixture()
        self.env['BUILD_OS_PI_EXECUTABLE'] = str(self.base / 'missing-pi')
        result = self.bridge()
        self.assertEqual(result['state'], 'INCOMPLETE')
        self.assertIn('Pi unavailable', result['error'])

    def test_all_roles_workflow_identity_and_coordinator_context(self):
        self.fixture()
        for role in ('developer', 'reviewer', 'orchestrator', 'gitboss', 'product-manager'):
            request = {**self.request, 'role': role}
            if role not in ('developer', 'reviewer'):
                request['task'] = 'plan:example'
            report = {k: request[k] for k in ('task', 'phase', 'role', 'workspace', 'base', 'branch')}
            report.update(state='COMPLETE', checks=['fixture'], summary='Independent role fixture')
            self.env['PI_REPORT'] = json.dumps(report)
            result = self.bridge(request)
            self.assertEqual(result['state'], 'COMPLETE', result)
            prompt = json.loads((self.base / 'args.json').read_text())[-1]
            self.assertIn('build/agents/' + role + '.md', prompt)
            self.assertEqual('no coordinator fanout' in prompt, role == 'orchestrator')
        request = {**self.request, 'role': 'product-manager', 'task': 'plan:example',
                   'readFiles': [self.request['readFiles'][0]]}
        report = {k: request[k] for k in ('task', 'phase', 'role', 'workspace', 'base', 'branch')}
        report.update(state='COMPLETE', checks=['fixture'], summary='Plan-stage role fixture')
        self.env['PI_REPORT'] = json.dumps(report)
        self.assertEqual(self.bridge(request)['state'], 'COMPLETE')
        hotfix = {**self.request, 'role': 'reviewer', 'task': 'hotfix:opaque-id',
                  'readFiles': [str(self.workspace / 'src/value.txt')]}
        # No PRD is supplied or required by a lighter hotfix review.
        report = {k: hotfix[k] for k in ('task', 'phase', 'role', 'workspace', 'base', 'branch')}
        report.update(state='COMPLETE', checks=['fixture'], summary='Hotfix review proposal')
        self.env['PI_REPORT'] = json.dumps(report)
        self.assertEqual(self.bridge(hotfix)['state'], 'COMPLETE')
        self.env['BUILD_OS_PI_ROLE_CHILD'] = 'orchestrator'
        (self.base / 'args.json').unlink()
        self.assertEqual(self.bridge({**self.request, 'role': 'orchestrator', 'task': 'plan:example'})['state'], 'INCOMPLETE')
        self.assertFalse((self.base / 'args.json').exists())

    def test_planning_roles_run_read_only_before_prd_on_main(self):
        self.fixture()
        # Exercise the same actual main Git repository before committed PRD
        # context is required; each planning role receives a draft-only readlist.
        (self.project / 'plans/example/prd.json').unlink()
        (self.project / 'plans/example/plan.md').write_text('Uncommitted draft planning context\n')
        script = self.base / 'planning.mjs'
        for role in ('reviewer', 'orchestrator', 'gitboss', 'product-manager'):
            request = {**self.request, 'phase': 'planning', 'task': 'projects:all' if role == 'reviewer' else 'draft-review', 'role': role,
                       'workspace': str(self.project), 'branch': 'main',
                       'readFiles': [str(self.project / 'plans/example/plan.md')]}
            report = {k: request[k] for k in ('task', 'phase', 'role', 'workspace', 'base', 'branch')}
            report.update(state='COMPLETE', checks=['planning fixture'], summary='Read-only proposal')
            self.env['PI_REPORT'] = json.dumps(report)
            script.write_text('import {runRole} from ' + json.dumps((self.source / 'adapters/pi/role-bridge.ts').as_uri()) +
                              ';console.log(JSON.stringify(await runRole(' + json.dumps(request) + ',' +
                              json.dumps(str(self.project)) + ',' + json.dumps(str(self.source)) + ',"fixture/parent")));')
            result = subprocess.run(['node', str(script)], cwd=self.project, env=self.env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)['state'], 'COMPLETE')
            args = json.loads((self.base / 'args.json').read_text())
            self.assertEqual(args[args.index('--tools') + 1], 'read,grep,find,ls')
            self.assertIn('Planning is READ-ONLY', args[-1])
        request = {**request, 'role': 'developer'}
        (self.base / 'args.json').unlink()
        self.assertEqual(self.bridge(request)['state'], 'INCOMPLETE')
        self.assertFalse((self.base / 'args.json').exists())

    def test_policy_decoder_calls_shared_guards_and_keeps_ambiguity(self):
        self.fixture()
        (self.project / '.build').mkdir(exist_ok=True)
        (self.project / 'src').mkdir(exist_ok=True)
        script = self.base / 'policy.mjs'
        calls = [('write', {'path': 'src/value.txt'}, self.project),
                 ('edit', {'path': 'plans/example/plan.md'}, self.project),
                 ('bash', {'command': 'git switch other'}, self.project),
                 ('write', {'path': 'value.txt'}, self.workspace),
                 ('write', {'path': None}, self.project)]
        script.write_text('import {policyDecision} from ' + json.dumps((self.source / 'adapters/pi/role-bridge.ts').as_uri()) + ';\n' +
                          'console.log(JSON.stringify(' + json.dumps([[a,b,str(c)] for a,b,c in calls]) +
                          '.map(([name,input,cwd])=>policyDecision(name,input,cwd,' + json.dumps(str(self.source)) + ')??null)));')
        result = subprocess.run(['node', str(script)], env=self.env, cwd=self.project, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        values = json.loads(result.stdout)
        self.assertEqual(values[0]['decision'], 'ask')
        self.assertIsNone(values[1])
        self.assertEqual(values[2]['decision'], 'deny')
        self.assertIsNone(values[3])
        self.assertIsNone(values[4])

    def test_pi_only_and_mixed_approve_discovery_remains_neutral(self):
        for targets in ('pi', 'codex,pi'):
            with self.subTest(targets=targets):
                self.call('--targets', targets)
                skill = self.home / '.agents/skills/build-os-approve/SKILL.md'
                self.assertIn('disable-model-invocation: true', skill.read_text())
                self.assertNotIn('Adapter selection:** codex', skill.read_text())
                before = installation.tree(self.home)
                self.call('--targets', targets)
                self.assertEqual(installation.tree(self.home), before)

    def test_pi_native_skill_duplicate_rejected_before_publication(self):
        for location in (self.project / '.pi/skills', Path(self.env['PI_CODING_AGENT_DIR']) / 'skills'):
            path = location / 'build-os-plan/SKILL.md'
            self.write(path, 'Authored Pi skill\n')
            before = installation.tree(self.base)
            self.call('--targets', 'pi', rc=2)
            self.assertEqual(installation.tree(self.base), before)
            path.unlink()


if __name__ == '__main__':
    unittest.main()
