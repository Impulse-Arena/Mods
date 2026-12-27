"""Builds a mod and plays its tests: the scenarios in mods/<mod>/tests, by the game's own rules.

    python tools/test.py gungame

They run in the game's checkout (scripts/test.ps1 -Scenarios). What a scenario may contain is in the game's docs/MODS.md.
"""
import argparse, os, subprocess
import build

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mods', nargs='+')
    parser.add_argument('--game', help='the Impulse Arena checkout')
    args = parser.parse_args()
    game = build.game_folder(args.game)
    failed = False
    for mod in args.mods:
        folder = build.ROOT / 'mods' / mod / 'tests'
        if not folder.is_dir(): raise SystemExit(f'{mod} has no tests')
        build.build(mod, game)
        failed |= subprocess.run(['pwsh', '-NoProfile', '-File', str(game / 'scripts/test.ps1'),
            '-Scenarios', str(folder), '-Layers', str(build.BUILD / mod)]).returncode != 0
    raise SystemExit(failed)
