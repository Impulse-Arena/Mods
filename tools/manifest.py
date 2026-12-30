"""The list of mods the game reads.

    python tools/manifest.py build            checks manifest/*.json and writes manifest.json
    python tools/manifest.py check            the same checks, and that manifest.json is up to date (for CI)
    python tools/manifest.py add gungame --note "New shotgun"
                                              adds the zip tools/build.py made as this mod's newest version

One file for each mod, so two submissions never edit the same one. Nobody edits manifest.json by hand.
"""
import argparse, hashlib, json, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRIES, LIST = ROOT / 'manifest', ROOT / 'manifest.json'
FORMAT = 1
ID = re.compile(r'[a-z0-9][a-z0-9_-]{0,31}')
REPOSITORY = re.compile(r'[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9._-]+')
VERSION = re.compile(r'\d+\.\d+\.\d+')
SHA = re.compile(r'[0-9a-f]{64}')
DAY = re.compile(r'\d{4}-\d{2}-\d{2}')
MAX_BYTES = 256 << 20
FIELDS = {'id', 'kind', 'title', 'author', 'about', 'licence', 'repository', 'mature', 'approved', 'withdrawn', 'workshop', 'versions', 'category', 'maps'}
VERSION_FIELDS = {'version', 'released', 'api', 'url', 'bytes', 'sha256', 'note', 'withdrawn'}


def number(version): return tuple(map(int, version.split('.')))


def text(value, most): return isinstance(value, str) and 0 < len(value) <= most and value.isprintable()


def problems(name, e):
    if not isinstance(e, dict): return ['not an object']
    out = []
    def need(ok, words):
        if not ok: out.append(words)
    need(not (extra := set(e) - FIELDS), f'unknown fields {sorted(extra)}')
    need(ID.fullmatch(str(e.get('id', ''))) and e['id'] == name, 'id must be the file name: a-z 0-9 _ -')
    need(e.get('kind') in ('mod', 'map'), 'kind is mod or map')
    need('category' not in e or text(e['category'], 40), 'category: up to 40 characters')
    maps = e.get('maps', [])
    need(isinstance(maps, list) and len(maps) <= 64 and all(text(m, 80) for m in maps),
         'maps: up to 64 map names or search terms, each up to 80 characters')
    need(text(e.get('title'), 40), 'title: up to 40 characters')
    need(text(e.get('author'), 40), 'author: up to 40 characters')
    need(text(e.get('about'), 300), 'about: up to 300 characters')
    need('licence' not in e or text(e['licence'], 200), 'licence: who may do what with it, up to 200 characters')
    need(isinstance(e.get('mature'), bool), 'mature is true or false')
    need(DAY.fullmatch(str(e.get('approved', ''))), 'approved is a day, 2026-12-28')
    need('withdrawn' not in e or text(e['withdrawn'], 200), 'withdrawn is the reason, up to 200 characters')
    need(e.get('workshop') is None or (type(e['workshop']) is int and e['workshop'] > 0), 'workshop is an item number or left out')
    versions, repository = e.get('versions'), e.get('repository')
    if not isinstance(versions, list): return out + ['versions is a list']
    if repository is None:
        need(not versions, 'repository is needed before a version can be listed')
        return out
    if not (isinstance(repository, str) and REPOSITORY.fullmatch(repository)): return out + ['repository is owner/name on GitHub']
    seen = []
    for v in versions:
        if not isinstance(v, dict) or not VERSION.fullmatch(str(v.get('version', ''))):
            out.append('each version is numbered like 1.2.3'); continue
        at = v['version']
        need(not (extra := set(v) - VERSION_FIELDS), f'{at}: unknown fields {sorted(extra)}')
        need(DAY.fullmatch(str(v.get('released', ''))), f'{at}: released is a day')
        need(type(v.get('api')) is int and v['api'] > 0, f'{at}: api is the mod API it needs')
        need(type(v.get('bytes')) is int and 0 < v['bytes'] <= MAX_BYTES, f'{at}: bytes, at most 256 MiB')
        need(SHA.fullmatch(str(v.get('sha256', ''))), f'{at}: sha256 in lower case')
        need(text(v.get('note'), 200), f'{at}: note, up to 200 characters')
        need('withdrawn' not in v or text(v['withdrawn'], 200), f'{at}: withdrawn is the reason')
        # Only a release of the repository that was approved.
        prefix = f'https://github.com/{repository}/releases/download/'
        url = str(v.get('url', ''))
        need(url.startswith(prefix) and re.fullmatch(r'[A-Za-z0-9._-]+/[A-Za-z0-9._-]+\.zip', url[len(prefix):]) and '..' not in url,
             f'{at}: url must be a .zip under {prefix}')
        seen.append(number(at))
    need(seen == sorted(set(seen), reverse=True), 'versions run from newest to oldest, each once')
    return out


def combined(overrides=None):
    mods, bad = [], []
    for path in sorted(ENTRIES.glob('*.json')):
        try: entry = json.loads(path.read_text(encoding='utf-8'))
        except ValueError as exc: bad.append(f'{path.name}: {exc}'); continue
        entry = (overrides or {}).get(path.stem, entry)
        bad += [f'{path.name}: {p}' for p in problems(path.stem, entry)]
        mods.append(entry)
    if bad: raise SystemExit('\n'.join(bad))
    return json.dumps({'format': FORMAT, 'mods': mods}, indent=1, ensure_ascii=False) + '\n'


def release(mod, entry, info, file, note):
    version = info['version']
    entry = dict(entry, versions=list(entry['versions']))
    if not file.is_file(): raise SystemExit(f'No {file}: run tools/build.py {mod}')
    if any(v['version'] == version for v in entry['versions']): raise SystemExit(f'{mod} {version} is already listed: raise the version in mod.json')
    data = file.read_bytes()
    entry['versions'].insert(0, {
        'version': version, 'released': date.today().isoformat(), 'api': info.get('api', 1),
        'url': f'https://github.com/{entry["repository"]}/releases/download/{mod}-v{version}/{file.name}',
        'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(), 'note': note})
    if bad := problems(mod, entry): raise SystemExit('\n'.join(bad))
    return entry


def add(mod, note):
    path = ENTRIES / f'{mod}.json'
    entry = json.loads(path.read_text(encoding='utf-8'))
    if not entry.get('repository'): raise SystemExit(f'{path.name}: set "repository" (owner/name) first')
    info = json.loads((ROOT / 'mods' / mod / 'mod.json').read_text(encoding='utf-8-sig'))
    version, file = info['version'], ROOT / 'build' / f'{mod}-{info["version"]}.zip'
    entry = release(mod, entry, info, file, note)
    path.write_text(json.dumps(entry, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    print(f'LISTED {mod} {version}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='do', required=True)
    sub.add_parser('build'); sub.add_parser('check')
    adding = sub.add_parser('add'); adding.add_argument('mod'); adding.add_argument('--note', required=True)
    args = parser.parse_args()
    if args.do == 'add': add(args.mod, args.note)
    made = combined()
    if args.do == 'check':
        if not LIST.is_file() or LIST.read_text(encoding='utf-8') != made: raise SystemExit('manifest.json is out of date: run tools/manifest.py build')
        print('OK')
    else:
        LIST.write_text(made, encoding='utf-8', newline='\n'); print(f'WROTE {LIST}')
