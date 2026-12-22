#!/usr/bin/env python3
"""Adds (or updates) NoMemory in an Arcade launcher checkout.

  deploy/arcade/add-to-arcade.py ../arcadelauncher

Writes the entry to configs/arcade.json and the cover to web/covers (or
wherever the launcher keeps its covers). Run it again after an update.
"""
import json, pathlib, re, shutil, sys

if len(sys.argv) != 2:
    sys.exit(__doc__)
here, arcade = pathlib.Path(__file__).resolve().parent, pathlib.Path(sys.argv[1])
conf = arcade / 'configs' / 'arcade.json'
if not conf.is_file():
    sys.exit(f'{conf} not found: is {arcade} an arcadelauncher checkout?')
text = conf.read_text('utf-8')
data = json.loads(text)
entry = json.loads((here / 'nomemory.json').read_text('utf-8'))
cover = here / entry['cover']
old = [g for g in data['games'] if g['id'] == entry['id']]
if old and old[0] == entry:
    print('the entry is already there')
elif old:
    data['games'][data['games'].index(old[0])] = entry
    conf.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', 'utf-8')
    print(f'updated the entry in {conf}')
else:
    # insert as text, so that the rest of the file keeps its formatting
    block = json.dumps(entry, indent=2, ensure_ascii=False).replace('\n', '\n    ')
    new, n = re.subn(r'("games": \[\n)', lambda m: m.group(1) + '    ' + block + ',\n', text, count=1)
    if not n or json.loads(new)['games'][1:] != data['games']:
        data['games'].insert(0, entry)
        new = json.dumps(data, indent=2, ensure_ascii=False) + '\n'
    conf.write_text(new, 'utf-8')
    print(f'added the entry to {conf}')
covers = next((p.parent for p in arcade.glob('web/**/crishcrash.jpg')), None) or next((p.parent for p in arcade.glob('web/**/covers/*.jpg')), None)
if covers and cover.is_file():
    shutil.copy(cover, covers / cover.name)
    print(f'copied the cover to {covers}')
