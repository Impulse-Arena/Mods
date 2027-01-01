"""Packs your finished mod or map as the game accepts it, and writes its listing for a pull request.

    python tools/submit.py my-mod --repository you/my-mod --note "First release"
    python tools/submit.py courtyard.rivetpak --repository you/courtyard --version 1.0.0 --title "Courtyard" --author "You"
                           --about "A small duel map." --note "First release"

Writes build/<id>-<version>.zip, manifest/<id>.json and manifest.json. Uploads nothing: put the zip on a GitHub release of
your own repository, under the tag this prints. Run it again with a higher version for an update. See CONTRIBUTING.md.
"""
import argparse, json
from datetime import date
from pathlib import Path

import build, manifest

# What the game takes in a downloaded mod; menu/ may also hold its page's script and layout.
ALLOWED = set('.json .rivetpak .obj .mtl .png .jpg .jpeg .ktx2 .ogg .wav .mp3 .flac .glb .gltf .bin .luau .wgsl .md .txt .csv'.split())
MENU = {'.js', '.rivetui', '.rivetstyle'}
OFFICIAL = 'Impulse-Arena/Mods'


def contents(folder):
    files = sorted(p for p in folder.rglob('*') if p.is_file())
    bad = []
    for path in files:
        parts = path.relative_to(folder).parts
        if any(p.startswith('.') for p in parts) or path.suffix.lower() not in ALLOWED | (MENU if parts[0] == 'menu' else set()):
            bad.append('/'.join(parts))
    if bad: raise SystemExit('The game does not take these files. Move them out of the folder:\n  ' + '\n  '.join(bad))
    if len(files) > 4096 or sum(p.stat().st_size for p in files) > build.MAX_BYTES: raise SystemExit('At most 4096 files and 256 MiB')
    for name in 'rules', 'maps':
        if any(p.relative_to(folder).parts[0] == name and p.suffix.lower() != '.rivetpak' for p in files):
            raise SystemExit(f'{name}/ holds source. A release needs the packed .rivetpak files only')
    if grey := list(build.unmade_materials(folder)): raise SystemExit('Models without their material:\n  ' + '\n  '.join(grey))
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('item', type=Path, help="your mod's folder, or a map's .rivetpak")
    parser.add_argument('--repository', required=True, help='owner/name on GitHub, where the release will be')
    parser.add_argument('--note', required=True, help='what is new, up to 200 characters')
    for name in 'version', 'title', 'author', 'about', 'licence': parser.add_argument(f'--{name}')
    args = parser.parse_args()
    item = args.item.resolve()
    if item.is_dir():
        path = item / 'mod.json'
        if not path.is_file(): raise SystemExit(f'No mod.json in {item}')
        info, kind, files, base = json.loads(path.read_text(encoding='utf-8-sig')), 'mod', contents(item), item
        build.game_requirements(info)
        name = str(info.get('id', ''))
    elif item.suffix == '.rivetpak' and item.is_file():
        info, kind, files, base, name = {'api': 1}, 'map', [item], item.parent, item.stem
    else: raise SystemExit(f'{item} is neither a mod folder nor a .rivetpak')
    info.update({k: v for k in ('version', 'title', 'author', 'about') if (v := getattr(args, k))})
    if not build.ID.fullmatch(name): raise SystemExit('The id is up to 32 of a-z 0-9 _ -, starting with a letter or number')
    if not build.VERSION.fullmatch(str(info.get('version', ''))): raise SystemExit('The version is numbered like 1.0.0')
    if args.repository.lower() == OFFICIAL.lower(): raise SystemExit('--repository is your own repository, where you publish the release')
    listing = manifest.ENTRIES / f'{name}.json'
    old = json.loads(listing.read_text(encoding='utf-8')) if listing.is_file() else None
    if old and (old['repository'] != args.repository or old['kind'] != kind): raise SystemExit(f'The id {name} is taken by {old["repository"]}. Choose another')
    entry = dict(old or {'id': name, 'kind': kind, 'approved': date.today().isoformat(), 'versions': []})
    entry.update({k: info.get(k, entry.get(k)) for k in ('title', 'author', 'about')}, repository=args.repository,
                 mature=bool(info.get('mature', entry.get('mature', False))))
    if entry['mature']: print('The game does not offer adult content from a list yet. Players would have to unpack it by hand.')
    if info.get('category'): entry['category'] = info['category']
    if args.licence: entry['licence'] = args.licence
    build.BUILD.mkdir(exist_ok=True)
    file = build.archive(base, files, build.BUILD / f'{name}-{info["version"]}.zip')
    entry = manifest.release(name, entry, info, file, args.note)
    entry['versions'] = entry.pop('versions')
    listing.write_text(json.dumps(entry, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    manifest.LIST.write_text(manifest.combined(), encoding='utf-8', newline='\n')
    tag = f'{name}-v{info["version"]}'
    print(f'PACKED {file}\nLISTED {listing}\n\nNext: on https://github.com/{args.repository}/releases/new create the tag {tag}, attach that zip and publish it.\n'
          f'Then commit manifest/{name}.json and manifest.json here and open a pull request.')


if __name__ == '__main__': main()
