"""Watch local content, preview pending versions, or explicitly publish one release."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import build
import manifest

REPO = 'Impulse-Arena/Mods'
ROOT = build.ROOT


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sources():
    items = {}
    for folder, metadata in [('mods', 'mod.json'), ('maps', 'release.json')]:
        for path in sorted((ROOT / folder).glob(f'*/{metadata}')):
            name = path.parent.name
            if not build.ID.fullmatch(name) or name in items:
                raise SystemExit(f'Invalid or duplicate item: {name}')
            items[name] = path
    return items


def metadata(path):
    name = path.parent.name
    info = read(path)
    if info.get('id') != name or not build.VERSION.fullmatch(str(info.get('version', ''))):
        raise SystemExit(f'{path}: expected matching id and version like 1.2.3')
    return info


def cook(path, game):
    info = metadata(path)
    if path.name == 'mod.json':
        return build.build(info['id'], game)
    return build.build_map(info['id'], game, info['version'])


def snapshot(folder):
    return sorted((p.relative_to(folder), st.st_size, st.st_mtime_ns)
                  for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts
                  for st in [p.stat()])


def watch(items, game):
    # Wait for two identical scans so an editor saving multiple files causes one build.
    previous, attempted = {}, {}
    while True:
        for name, path in items.items():
            try:
                state = snapshot(path.parent)
                if state == previous.get(name) and state != attempted.get(name):
                    attempted[name] = state
                    cook(path, game)
                previous[name] = state
            except (OSError, ValueError, SystemExit, subprocess.CalledProcessError) as exc:
                print(f'{name}: {exc}', file=sys.stderr)
        time.sleep(1)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def ready():
    if git('branch', '--show-current') != 'main' or git('status', '--porcelain'):
        raise SystemExit('Commit your sources on main and push them before publishing.')
    if git('remote', 'get-url', 'origin').removesuffix('.git').lower() not in (
            f'https://github.com/{REPO}'.lower(), f'git@github.com:{REPO}'.lower()):
        raise SystemExit(f'Expected origin to be {REPO}')
    head = git('rev-parse', 'HEAD')
    if git('ls-remote', 'origin', 'refs/heads/main').split()[0] != head:
        raise SystemExit('Local main and origin/main must match before publishing.')
    return head


def github_cli():
    if gh := shutil.which('gh'):
        return gh
    if os.name == 'nt':
        installed = Path(os.environ['ProgramFiles']) / 'GitHub CLI/gh.exe'
        if installed.is_file():
            return str(installed)
        copies = sorted(Path(os.environ['LOCALAPPDATA']).glob('copilot-desktop-gh-*/gh.exe'))
        if copies:
            return str(copies[-1])
    raise SystemExit('Install GitHub CLI and run gh auth login to publish.')


def upload(tag, archive, release, head, title):
    gh = github_cli()
    def run(*args, **kwargs):
        return subprocess.run([gh, 'release', *args, '--repo', REPO], cwd=ROOT, **kwargs)

    view = run('view', tag, '--json', 'isDraft,isPrerelease', capture_output=True)
    if view.returncode:
        if git('ls-remote', 'origin', f'refs/tags/{tag}'):
            raise SystemExit(f'{tag} already exists. Inspect the release before retrying.')
        run('create', tag, str(archive), '--target', head, '--title', f'{title} v{release["version"]}',
            '--notes', release['note'], check=True)
    elif any(json.loads(view.stdout).values()):
        raise SystemExit(f'{tag} is a draft or prerelease')
    # A retry can reuse a published asset, but never replace different bytes.
    with tempfile.TemporaryDirectory() as tmp:
        run('download', tag, '--pattern', archive.name, '--dir', tmp, check=True)
        actual = Path(tmp) / archive.name
        if hashlib.sha256(actual.read_bytes()).hexdigest() != release['sha256']:
            raise SystemExit(f'GitHub asset differs for {tag}. Manifest left unchanged.')


def prepare(name, path, game, note, publish):
    listing = manifest.ENTRIES / f'{name}.json'
    entry = read(listing)
    info = metadata(path)
    kind = 'mod' if path.name == 'mod.json' else 'map'
    if (entry.get('repository') != REPO or entry.get('kind') != kind
            or entry.get('id') != name or 'withdrawn' in entry):
        raise SystemExit(f'{listing}: expected an active official {kind} listing')
    version = info['version']
    if (bad := manifest.problems(name, entry)):
        raise SystemExit('\n'.join(bad))
    if entry['versions'] and manifest.number(version) <= manifest.number(entry['versions'][0]['version']):
        if publish:
            raise SystemExit(f'{name}: increase the source version before publishing')
        print(f'SKIP {name} {version} (no newer version)')
        return
    if not manifest.text(note, 200):
        raise SystemExit('Release note must contain 1 to 200 printable characters')
    if publish:
        head = ready()
        ignored = git('ls-files', '--others', '--ignored', '--exclude-standard', '--',
                      str(path.parent.relative_to(ROOT)))
        if ignored:
            raise SystemExit(f'Remove ignored files from the release source first: {ignored}')
        subprocess.run([github_cli(), 'auth', 'status', '--hostname', 'github.com'],
                       stdout=subprocess.DEVNULL, check=True)
    archive = cook(path, game)
    updated = manifest.release(name, entry, info, archive, note)
    combined = manifest.combined({name: updated})
    tag = f'{name}-v{version}'
    release = updated['versions'][0]
    print(f'{tag}: {release["bytes"]} bytes, SHA-256 {release["sha256"]}')
    if not publish:
        preview = build.BUILD / '.preview' / tag
        (preview / 'manifest').mkdir(parents=True, exist_ok=True)
        (preview / 'manifest' / listing.name).write_text(json.dumps(updated, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
        (preview / 'manifest.json').write_text(combined, encoding='utf-8', newline='\n')
        print(f'PREVIEW {preview}')
        return
    if ready() != head:
        raise SystemExit('Sources changed while cooking')
    upload(tag, archive, release, head, entry['title'])
    if ready() != head:
        raise SystemExit('Checkout changed during upload. Retry from a clean, synced main.')
    listing.write_text(json.dumps(updated, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    manifest.LIST.write_text(combined, encoding='utf-8', newline='\n')
    if manifest.combined() != combined:
        raise SystemExit('Manifest changed during publication')
    git('commit', '--only', '-m', f'Publish {tag}', '--', str(listing), str(manifest.LIST))
    commit = git('rev-parse', 'HEAD')
    git('push', 'origin', f'{commit}:refs/heads/main')
    print(f'PUBLISHED {tag}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['watch', 'preview', 'publish'])
    parser.add_argument('item', nargs='?')
    parser.add_argument('--game')
    parser.add_argument('--note')
    args = parser.parse_args()
    items = sources()
    if args.item:
        if args.item not in items:
            parser.error('Unknown local item')
        items = {args.item: items[args.item]}
    game = build.game_folder(args.game)
    if args.action == 'watch':
        return watch(items, game)
    if args.action == 'publish' and not (args.item and args.note and args.note.strip()):
        parser.error('publish requires one item and --note')
    if manifest.combined() != manifest.LIST.read_text(encoding='utf-8'):
        raise SystemExit('Fix the existing manifest before preparing a release')
    for name, path in items.items():
        prepare(name, path, game, args.note or 'Local preview', args.action == 'publish')


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc))
