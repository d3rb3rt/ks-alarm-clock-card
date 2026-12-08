#!/usr/bin/env python3
"""Check the manifest and the assets, and that the card is up to date with tools/build_card.py."""
import json
import re
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / 'kiosk-satellite-plugin.json').read_text())
assert 'entryClass' not in manifest, 'this plugin has no code'
assert not (root / 'src').exists(), 'this plugin has no code'
for capability in manifest['capabilities']:
    assert capability in {'dashboard.card', 'dashboard.template'}, capability

dash = manifest['dashboard']
for card in dash['cards']:
    assert re.fullmatch(r'[a-z][a-z0-9-]*', card['key']), card['key']
    assert len(card['name']) <= 40 and len(card.get('description', '')) <= 120, card['key']
    keys = [s['key'] for s in card.get('settings', [])]
    assert len(keys) == len(set(keys)) and len(keys) <= 24, f'settings of {card["key"]}'
for kind, limit in (('cards', 64), ('templates', 128)):
    for item in dash.get(kind, []):
        f = root / 'assets' / item['template']
        assert f.is_file(), f'missing asset {f}'
        assert isinstance(json.loads(f.read_text()), dict), f'{f} is not a JSON object'
        assert f.stat().st_size <= limit * 1024, f'{f} too large'

card = (root / 'assets/cards/alarm-clock.json').read_text()
# Entity IDs the card builds must never end in "_" or contain "__": Home Assistant rejects the whole subscription then.
assert not re.search(r"'[a-z_]+\.[a-z0-9_]*_'\s*\)", card), 'an entity ID can end in "_"'
assert 'albert' not in card and 'natascha' not in card and 'schlafzimmer' not in card, 'names of one setup in the card'
plugin_id = manifest['id']
for t in dash.get('templates', []):
    text = (root / 'assets' / t['template']).read_text()
    for card_type in re.findall(r'"type":\s*"(plugin:[^"]+)"', text):
        assert card_type.startswith(f'plugin:{plugin_id}/'), card_type

before = card
subprocess.run([sys.executable, str(root / 'tools/build_card.py')], check=True, cwd='/')
assert (root / 'assets/cards/alarm-clock.json').read_text() == before, 'assets/cards/alarm-clock.json is not up to date: run tools/build_card.py'
print('ok')
