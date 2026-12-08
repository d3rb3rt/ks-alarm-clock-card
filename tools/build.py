#!/usr/bin/env python3
"""Package the plugin: manifest, license and assets in a ZIP. The plugin has no code, so no Android SDK is needed.

Usage: python3 tools/build.py [--version X.Y.Z]
Writes dist/<id>-<version>.zip, its .sha256 and the manifest for the release.
"""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_PACKAGE_BYTES = 4 * 1024 * 1024
MAX_PACKAGE_FILES = 512

parser = argparse.ArgumentParser()
parser.add_argument('--version')
args = parser.parse_args()

manifest = json.loads((ROOT / 'kiosk-satellite-plugin.json').read_text())
if args.version:
    manifest['version'] = args.version
if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+(?:-[a-zA-Z0-9.-]+)?', manifest['version']):
    raise SystemExit('Plugin version must be major.minor.patch with an optional prerelease suffix.')
manifest_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False) + '\n').encode('utf-8')

assets = []
for file in sorted((ROOT / 'assets').rglob('*')):
    if file.is_symlink():
        raise SystemExit('Assets cannot be symbolic links')
    if not file.is_file():
        continue
    path = file.relative_to(ROOT / 'assets').as_posix()
    if len(path) > 240 or not all(re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}', part) for part in path.split('/')):
        raise SystemExit(f'Invalid asset path: {path}')
    assets.append(('assets/' + path, file))
if len(assets) + 2 > MAX_PACKAGE_FILES:
    raise SystemExit('At most 512 package files are supported')


def add(archive, name, data):
    info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    archive.writestr(info, data)


out = ROOT / 'dist'
out.mkdir(exist_ok=True)
package = out / f"{manifest['id']}-{manifest['version']}.zip"
with zipfile.ZipFile(package, 'w', zipfile.ZIP_DEFLATED) as archive:
    add(archive, 'kiosk-satellite-plugin.json', manifest_bytes)
    add(archive, 'LICENSE', (ROOT / 'LICENSE').read_bytes())
    for name, file in assets:
        add(archive, name, file.read_bytes())
if package.stat().st_size > MAX_PACKAGE_BYTES:
    package.unlink()
    raise SystemExit('Plugin ZIP must be at most 4 MB')
digest = hashlib.sha256(package.read_bytes()).hexdigest()
package.with_suffix('.zip.sha256').write_text(f'{digest}  {package.name}\n')
(out / 'kiosk-satellite-plugin.json').write_bytes(manifest_bytes)
print(f'Package: {package}\nSHA-256: {digest}')
