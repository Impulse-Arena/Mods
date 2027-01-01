"""Offline tests of tools/submit.py: what an outside author runs."""
import contextlib, io, json, sys, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch

import build, manifest, submit

STARTER = Path(__file__).resolve().parents[1] / 'examples/heavyboots'


class Submissions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.root = Path(tmp.name)
        for module, key, value in [(build, 'BUILD', self.root / 'build'), (manifest, 'ENTRIES', self.root / 'manifest'), (manifest, 'LIST', self.root / 'manifest.json')]:
            change = patch.object(module, key, value); change.start(); self.addCleanup(change.stop)
        manifest.ENTRIES.mkdir()
        self.mod = self.root / 'heavyboots'; self.mod.mkdir()
        for file in STARTER.iterdir(): (self.mod / file.name).write_bytes(file.read_bytes())

    def run_it(self, item, *more, repository='you/heavyboots'):
        with patch.object(sys, 'argv', ['submit.py', str(item), '--repository', repository, '--note', 'New', *more]), contextlib.redirect_stdout(io.StringIO()): submit.main()

    def entry(self, name='heavyboots'): return json.loads((manifest.ENTRIES / f'{name}.json').read_text(encoding='utf-8'))

    def test_the_starter_and_an_update(self):
        self.run_it(self.mod); self.run_it(self.mod, '--version', '1.1.0')
        self.assertEqual([v['version'] for v in self.entry()['versions']], ['1.1.0', '1.0.0'])
        self.assertEqual(manifest.LIST.read_text(encoding='utf-8'), manifest.combined())

    def test_the_zip_holds_no_folders(self):
        (self.mod / 'lang').mkdir(); (self.mod / 'lang/de.json').write_text('{}'); self.run_it(self.mod)
        with zipfile.ZipFile(build.BUILD / 'heavyboots-1.0.0.zip') as z: self.assertEqual(z.namelist(), ['lang/de.json', 'mod.json', 'modifiers.json'])

    def test_optional_game_minimums_are_validated_and_packed(self):
        path = self.mod / 'mod.json'
        info = json.loads(path.read_text())
        info.update(minGameVersion='0.1.0', minGameBuild=157)
        path.write_text(json.dumps(info))
        self.run_it(self.mod)
        with zipfile.ZipFile(build.BUILD / 'heavyboots-1.0.0.zip') as archive:
            self.assertEqual(json.loads(archive.read('mod.json'))['minGameBuild'], 157)
        for field, value in [('minGameVersion', '1.2'), ('minGameVersion', '4294967296.0.0'), ('minGameBuild', True), ('minGameBuild', 0)]:
            bad = dict(info, **{field: value})
            path.write_text(json.dumps(bad))
            with self.subTest(field=field, value=value), self.assertRaises(SystemExit): self.run_it(self.mod, '--version', '2.0.0')

    def test_a_map(self):
        packed = self.root / 'courtyard.rivetpak'; packed.write_bytes(b'map')
        self.run_it(packed, '--version', '1.0.0', '--title', 'Courtyard', '--author', 'You', '--about', 'Small.', repository='you/courtyard')
        self.assertEqual(self.entry('courtyard')['kind'], 'map')

    def test_refusals(self):
        self.run_it(self.mod)
        for more, repository in [((), 'you/heavyboots'), (('--version', '2.0.0'), 'other/one'), (('--version', '2.0.0'), 'Impulse-Arena/Mods'), (('--version', '2'), 'you/heavyboots')]:
            with self.subTest(more=more, repository=repository), self.assertRaises(SystemExit): self.run_it(self.mod, *more, repository=repository)
        for name in 'run.exe', '.hidden', 'rules/mine/rule.luau':
            path = self.mod / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_text('x')
            with self.subTest(name=name), self.assertRaises(SystemExit): self.run_it(self.mod, '--version', '2.0.0')
            path.unlink()
        self.assertEqual(len(self.entry()['versions']), 1)


if __name__ == '__main__': unittest.main()
