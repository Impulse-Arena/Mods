"""Offline release tests. No GitHub login or game checkout required."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import build
import manifest
import release


class Releases(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for module, key, value in [
            (build, 'BUILD', self.root / 'build'), (build, 'ROOT', self.root),
            (release, 'ROOT', self.root), (manifest, 'ENTRIES', self.root / 'manifest'),
            (manifest, 'LIST', self.root / 'manifest.json'),
        ]:
            change = patch.object(module, key, value)
            change.start()
            self.addCleanup(change.stop)
        manifest.ENTRIES.mkdir()
        self.listing = manifest.ENTRIES / 'demo.json'
        self.listing.write_text(json.dumps(dict(id='demo', title='Demo', kind='mod',
            author='Test', about='Example', approved='2026-12-30', repository=release.REPO,
            mature=False, versions=[])))
        self.source = self.root / 'mods/demo/mod.json'
        self.source.parent.mkdir(parents=True)
        self.source.write_text('{"id":"demo","version":"1.0.0","api":1}')
        tools = self.root / 'tools'
        tools.mkdir()
        (tools / 'pack-mods.py').touch()

    def test_preview_and_failed_rebuild(self):
        release.prepare('demo', self.source, self.root, 'Test', False)
        preview = build.BUILD / '.preview/demo-v1.0.0/manifest.json'
        archive = build.BUILD / 'demo-1.0.0.zip'
        version = release.read(preview)['mods'][0]['versions'][0]
        self.assertEqual(version['sha256'], hashlib.sha256(archive.read_bytes()).hexdigest())
        self.assertEqual(version['bytes'], archive.stat().st_size)
        self.assertEqual(release.read(self.listing)['versions'], [])
        self.assertFalse(manifest.LIST.exists())
        (self.source.parent / 'bad.dll').touch()
        with self.assertRaises(SystemExit):
            build.build('demo', self.root)
        self.assertFalse((build.BUILD / 'demo/bad.dll').exists())
        self.assertEqual(version['sha256'], hashlib.sha256(archive.read_bytes()).hexdigest())

    def test_map_archive(self):
        folder = self.root / 'maps/arena'
        folder.mkdir(parents=True)
        (folder / 'map.rivetscene').touch()
        (folder / 'release.json').write_text('{"id":"arena","version":"1.2.3"}')
        (self.root / 'tools/pack-maps.py').write_text(
            "import sys,pathlib\n(pathlib.Path(sys.argv[sys.argv.index('--out')+1])/'arena.rivetpak').write_bytes(b'pak')")
        archive = release.cook(release.sources()['arena'], self.root)
        with zipfile.ZipFile(archive) as z:
            self.assertEqual(z.namelist(), ['arena.rivetpak'])

    def test_watch_builds_once_per_stable_change(self):
        with patch.object(release, 'snapshot', side_effect=[1, 1, 1, 2, 3, 3, KeyboardInterrupt]), \
             patch.object(release.time, 'sleep'), patch.object(release, 'cook') as cook, \
             self.assertRaises(KeyboardInterrupt):
            release.watch(release.sources(), self.root)
        self.assertEqual(cook.call_count, 2)

    def test_verified_upload_before_manifest_commit(self):
        archive = build.build('demo', self.root)
        commands = []

        def fake(args, **kwargs):
            if args[1] == 'release':
                commands.append(args[2])
                if args[2] == 'view':
                    return subprocess.CompletedProcess(args, 1)
                if args[2] == 'create':
                    self.assertEqual(args[args.index('--title') + 1], 'Demo v1.0.0')
                if args[2] == 'download':
                    dest = Path(args[args.index('--dir')+1]) / archive.name
                    dest.write_bytes(archive.read_bytes() if valid else b'wrong')
            return subprocess.CompletedProcess(args, 0)

        def git(*args):
            if args[0] in ('commit', 'push'):
                self.assertEqual(manifest.combined(), manifest.LIST.read_text())
                commands.append(args[0])
            return ''

        with patch.object(release, 'ready', return_value='source'), patch.object(release, 'git', git), \
             patch.object(release, 'github_cli', return_value='gh'), patch.object(subprocess, 'run', fake):
            valid = False
            with self.assertRaisesRegex(SystemExit, 'asset differs'):
                release.prepare('demo', self.source, self.root, 'Test', True)
            self.assertFalse(manifest.LIST.exists())
            self.assertEqual(release.read(self.listing)['versions'], [])
            commands.clear()
            valid = True
            release.prepare('demo', self.source, self.root, 'Test', True)
            self.assertEqual(commands, ['view', 'create', 'download', 'commit', 'push'])
            with self.assertRaisesRegex(SystemExit, 'increase'):
                release.prepare('demo', self.source, self.root, 'Test', True)


if __name__ == '__main__':
    unittest.main()
