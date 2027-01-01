"""Builds a mod into the folder the game loads, and the zip that is released.

    python tools/build.py gungame              build/gungame/ and build/gungame-<version>.zip
    python tools/build.py gungame --install    and put it in the game's community/mods, ready to play

Loose files (mod.json, guns, sounds, shaders...) are copied as they are. rules/ and maps/ are cooked by the game's own
tools/pack-mods.py. A mod's tools/ folder makes its content and is left out. The game's folder is ../ImpluseArena, or
--game, or IMPULSE_ARENA.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build'
SOURCE_ONLY = {'rules', 'maps', 'tools', 'tests', '__pycache__'}
# What the game accepts in a downloaded mod is checked again by the game. This stops a mistake before it is released.
FORBIDDEN = {'.exe', '.dll', '.bat', '.cmd', '.ps1', '.py', '.js', '.vbs', '.msi', '.com', '.scr', '.so', '.dylib', '.lnk'}
TEXT = {'.json', '.luau', '.js', '.rivetui', '.rivetstyle', '.wgsl', '.obj', '.mtl', '.md', '.txt'}
MAX_BYTES = 256 << 20
ID = re.compile(r'[a-z0-9][a-z0-9_-]{0,31}')
VERSION = re.compile(r'\d+\.\d+\.\d+')


def game_requirements(data):
    if 'minGameVersion' in data and (not isinstance(data['minGameVersion'], str) or not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', data['minGameVersion']) or any(int(n) > 4294967295 for n in data['minGameVersion'].split('.'))):
        raise SystemExit('minGameVersion must be three numeric components, for example 0.1.0')
    if 'minGameBuild' in data and (type(data['minGameBuild']) is not int or not 0 < data['minGameBuild'] <= 18446744073709551615):
        raise SystemExit('minGameBuild must be a positive integer')


def info(mod):
    if not ID.fullmatch(mod): raise SystemExit(f'Invalid mod id {mod}')
    path = ROOT / 'mods' / mod / 'mod.json'
    if not path.is_file(): raise SystemExit(f'No mod at {path}')
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    game_requirements(data)
    if data.get('id') != mod: raise SystemExit(f'{path}: id must be {mod}')
    if not VERSION.fullmatch(data.get('version', '')): raise SystemExit(f'{path}: version must be like 1.2.3')
    return data


def unmade_materials(folder):
    """Models that ask for a material their .mtl does not have: they would be drawn grey."""
    for model in sorted(folder.rglob('*.obj')):
        text = model.read_text(encoding='utf8')
        made = set()
        for name in re.findall(r'(?m)^mtllib (\S+)', text):
            if (model.parent / name).is_file():
                made |= set(re.findall(r'(?m)^newmtl (\S+)', (model.parent / name).read_text(encoding='utf8')))
        for material in sorted(set(re.findall(r'(?m)^usemtl (\S+)', text)) - made):
            yield f'{model.relative_to(folder).as_posix()}: {material}'


def staged(name, cook):
    BUILD.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
        stage = Path(tmp)
        archive_path = cook(stage)
        target = BUILD / archive_path.name
        previous, current = stage / '.previous', BUILD / name
        if current.exists():
            current.rename(previous)
        try:
            (stage / name).rename(current)
            archive_path.replace(target)
        except OSError:
            if current.exists():
                current.rename(stage / name)
            if previous.exists():
                previous.rename(current)
            raise
        print(f'BUILT {target} ({target.stat().st_size / 1e6:.1f} MB)')
        return target


def build(mod, game):
    return staged(mod, lambda stage: cook_mod(mod, game, stage))


def cook_mod(mod, game, stage):
    data = info(mod)
    source, out = ROOT / 'mods' / mod, stage / mod
    packer = game / 'tools' / 'pack-mods.py'
    if not packer.is_file(): raise SystemExit(f'No Impulse Arena checkout at {game}: give --game')
    out.mkdir(parents=True)
    for item in sorted(source.iterdir()):
        if item.name in SOURCE_ONLY: continue
        if item.is_dir(): shutil.copytree(item, out / item.name)
        else: shutil.copy2(item, out / item.name)
    # The same bytes whatever line endings this checkout has.
    for path in out.rglob('*'):
        if path.suffix.lower() in TEXT: path.write_bytes(path.read_bytes().replace(b'\r\n', b'\n'))
    subprocess.run([sys.executable, str(packer), '--source', str(ROOT / 'mods'), '--out', str(stage), mod], check=True)
    files = sorted(p for p in out.rglob('*') if p.is_file())
    # A mod's own page in the menu has a script. The game runs it shut in, and nothing else ever runs one.
    page = lambda p: p.suffix == '.js' and p.relative_to(out).parts[0] == 'menu'
    bad = [p for p in files if p.suffix.lower() in FORBIDDEN and not page(p)]
    if bad: raise SystemExit(f'Not allowed in a mod: {", ".join(str(p.relative_to(out)) for p in bad)}')
    grey = list(unmade_materials(out))
    if grey: raise SystemExit('Models without their material:\n  ' + '\n  '.join(grey))
    if sum(p.stat().st_size for p in files) > MAX_BYTES: raise SystemExit('The game takes at most 256 MiB a mod')
    target = stage / f'{mod}-{data["version"]}.zip'
    return archive(out, files, target)


def archive(out, files, target):
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path in files:
            # Fixed date and mode: the same content is the same file, and so the same hash.
            entry = zipfile.ZipInfo(path.relative_to(out).as_posix(), (1980, 1, 1, 0, 0, 0))
            entry.compress_type, entry.external_attr, entry.create_system = zipfile.ZIP_DEFLATED, 0o644 << 16, 3
            z.writestr(entry, path.read_bytes())
    return target


def build_map(name, game, version):
    if not ID.fullmatch(name) or not VERSION.fullmatch(version):
        raise SystemExit('Invalid map name or version')
    return staged(name, lambda stage: cook_map(name, game, version, stage))


def cook_map(name, game, version, stage):
    source = ROOT / 'maps'
    if not (source / name / 'map.rivetscene').is_file():
        raise SystemExit(f'Missing maps/{name}/map.rivetscene')
    out = stage / name
    out.mkdir(parents=True, exist_ok=True)
    package = out / f'{name}.rivetpak'
    subprocess.run([sys.executable, str(game / 'tools/pack-maps.py'), '--force', '--work', str(stage / '.work'),
                    '--source', str(source), '--out', str(out), name], check=True)
    if not 0 < package.stat().st_size <= MAX_BYTES:
        raise SystemExit('Invalid map package size')
    return archive(out, [package], stage / f'{name}-{version}.zip')


def install(mod, game):
    target = game / 'community' / 'mods' / mod
    if target.exists():
        installed = target / 'mod.json'
        if not installed.is_file() or json.loads(installed.read_text(encoding='utf-8-sig')).get('id') != mod:
            raise SystemExit(f'{target} is not this mod: left alone')
        shutil.rmtree(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(BUILD / mod, target)
    print(f'INSTALLED {target}')


def game_folder(given):
    return Path(given or os.environ.get('IMPULSE_ARENA') or ROOT.parent / 'ImpluseArena').resolve()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mods', nargs='+')
    parser.add_argument('--game', help='the Impulse Arena checkout whose tools cook the mod')
    parser.add_argument('--install', action='store_true', help="copy the build into the game's community/mods")
    parser.add_argument('--into', action='append', type=Path, default=[], help='another game folder to install into, such as a package')
    args = parser.parse_args()
    game = game_folder(args.game)
    for mod in args.mods:
        build(mod, game)
        for folder in ([game] if args.install else []) + args.into: install(mod, folder.resolve())
