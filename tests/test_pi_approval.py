"""Execute the production extension command handler with controlled native API fixtures.

TypeBox is injected only for unrelated role schema construction; no approval
logic is copied. Real pinned TUI interaction remains separately required.
"""
import json
import os
from pathlib import Path
import subprocess
import unittest

import test_installation as installation


class PiApprovalTests(unittest.TestCase):
    setUp = installation.InstallationTests.setUp
    write = installation.InstallationTests.write

    def handler(self, mode='tui', has_ui=True, yes=True, slug='example', action=None, exists=True):
        plan = self.project / 'plans/example/plan.md'
        if exists:
            self.write(plan, '---\nstatus: draft\n---\nExact approved body π\n')
        schema = self.source / 'node_modules/typebox'
        self.write(schema / 'package.json', '{"type":"module","exports":"./index.js"}')
        self.write(schema / 'index.js', 'export const Type = new Proxy({}, {get:()=>()=>({})});\n')
        script = self.base / 'approval.mjs'
        script.write_text('''import buildOS from MODULE;
import {readFileSync,writeFileSync,unlinkSync,existsSync} from 'node:fs';
const commands=new Map(),tools=[],messages=[],notifications=[],dialogs=[];
const pi={registerCommand:(name,command)=>commands.set(name,command),registerTool:tool=>tools.push(tool.name),on:()=>{},sendUserMessage:text=>messages.push(text)};
buildOS(pi);
const plan=PLAN;
const before=existsSync(plan)?readFileSync(plan).toString('hex'):null;
const ctx={cwd:CWD,mode:MODE,hasUI:HAS_UI,ui:{notify:(...args)=>notifications.push(args),confirm:async(...args)=>{dialogs.push(args);if(ACTION==='change')writeFileSync(plan,'Changed during dialog\\n');if(ACTION==='remove')unlinkSync(plan);return YES;}}};
await commands.get('build-os-approve').handler(SLUG,ctx);
console.log(JSON.stringify({messages,notifications,dialogs,tools,before,after:existsSync(plan)?readFileSync(plan).toString('hex'):null}));
'''.replace('MODULE', json.dumps((self.source / 'adapters/pi/extension.ts').as_uri()))
            .replace('PLAN', json.dumps(str(plan))).replace('CWD', json.dumps(str(self.project)))
            .replace('MODE', json.dumps(mode)).replace('HAS_UI', json.dumps(has_ui))
            .replace('ACTION', json.dumps(action)).replace('YES', json.dumps(yes)).replace('SLUG', json.dumps(slug)))
        env = {**self.env, 'BUILD_OS_HOME': str(self.source)}
        env.pop('BUILD_OS_PI_ROLE_CHILD', None)
        result = subprocess.run(['node', str(script)], cwd=self.project, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_actual_tui_confirmation_context_is_forwarded_with_exact_target(self):
        result = self.handler()
        self.assertEqual(len(result['dialogs']), 1)
        self.assertEqual(len(result['messages']), 1)
        self.assertEqual(result['before'], result['after'])  # Canonical workflow owns status edits.
        self.assertNotIn('build-os-approve', result['tools'])
        message = result['messages'][0]
        for value in ('"mode":"tui"', '"hasUI":true', '"confirmed":true',
                      '/build-os-approve example', str(self.project / 'plans/example/plan.md'),
                      'Exact approved body π', str(self.source / 'commands/approve.md')):
            self.assertIn(value, message)
        self.assertIn('shell', message.lower())
        self.assertIn('tty', message.lower())
        self.assertIn('status/menu only', message)

    def test_non_tui_no_ui_no_invalid_slug_and_missing_plan_never_forward(self):
        cases = [dict(mode='print'), dict(mode='json'), dict(mode='rpc'), dict(has_ui=False),
                 dict(yes=False), dict(slug='../example'), dict(slug='bad slug'), dict(exists=False)]
        for case in cases:
            with self.subTest(case=case):
                fixture = PiApprovalTests()
                fixture.setUp()
                try:
                    result = fixture.handler(**case)
                    self.assertEqual(result['messages'], [])
                    self.assertEqual(result['before'], result['after'])
                    self.assertEqual(len(result['dialogs']), 1 if case == {'yes': False} else 0)
                finally:
                    fixture.doCleanups()

    def test_changed_or_removed_plan_during_confirm_never_forwards_stale_approval(self):
        for action in ('change', 'remove'):
            with self.subTest(action=action):
                fixture = PiApprovalTests()
                fixture.setUp()
                try:
                    result = fixture.handler(action=action)
                    self.assertEqual(len(result['dialogs']), 1)
                    self.assertEqual(result['messages'], [])
                    self.assertTrue(result['notifications'])
                finally:
                    fixture.doCleanups()


if __name__ == '__main__':
    unittest.main()
