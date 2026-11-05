import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ContractTests(unittest.TestCase):
    def test_inventory_covers_each_canonical_workflow(self):
        expected = {p.stem for p in (ROOT / 'commands').glob('*.md') if p.read_text().startswith('---\n')}
        inventory = (ROOT / 'adapters/workflow-inventory.md').read_text()
        actual = set(re.findall(r'^\| `([a-z-]+)` \|', inventory, re.MULTILINE))
        self.assertEqual(actual, expected)

    def test_capability_manifests_are_separate_and_evidenced(self):
        required = {'discovery', 'independent_review', 'model_overrides', 'workspace', 'user_intent', 'tool_interception'}
        for harness, surfaces in {'claude': {'cli'}, 'codex': {'cli', 'app'}, 'pi': {'interactive', 'print'}}.items():
            with self.subTest(harness=harness):
                data = json.loads((ROOT / 'adapters' / harness / 'capabilities.json').read_text())
                self.assertEqual(data['schemaVersion'], 1)
                self.assertEqual(data['harness'], harness)
                self.assertEqual(set(data['surfaces']), surfaces)
                for surface in data['surfaces'].values():
                    self.assertEqual(set(surface['capabilities']), required)
                    self.assertIsInstance(surface['shippingVerified'], bool)
                    for capability in surface['capabilities'].values():
                        self.assertIn(capability['state'], {'verified', 'procedural', 'unavailable', 'experimental'})
                        self.assertTrue(isinstance(capability['evidence'], str) and capability['evidence'].strip())

    def test_ship_invokes_checker_at_both_boundaries(self):
        ship = (ROOT / 'commands/ship.md').read_text()
        self.assertIn('build-boundary" inspect --plan', ship)
        self.assertIn('build-boundary" capture --plan', ship)
        self.assertIn('Skip Phases 0–5.3', ship)
        self.assertIn('Do not perform Phase 6 cleanup until inclusion is confirmed', ship)


if __name__ == '__main__':
    unittest.main()
