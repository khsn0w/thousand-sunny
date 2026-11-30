#!/bin/sh
# Rebuild every piece of Thousand Sunny's art into mods/thousand-sunny/ (a few minutes).
# Needs Python 3 with numpy, scipy and pillow:  python3 -m venv tools/.venv && tools/.venv/bin/pip install numpy scipy pillow
set -eu
cd "$(dirname "$0")"
PY=${PY:-"$PWD/.venv/bin/python"}
"$PY" ui.py                                  # interface: rope frames, planks, wanted posters, title
cd village-art
rm -rf assets && mkdir -p assets && echo '{}' > assets/meta.json
"$PY" islands.py                             # voxel islands and the Red Line
"$PY" sea.py                                 # the sea map: tiles, cut-outs, minimap, immersive bands
"$PY" ships.py                               # the crews' ships, 4 headings
"$PY" foes.py                                # sea foes, buoy, gulls, News Coo, sea life
"$PY" busts.py                               # the captains as voxel busts (posters, cards, headers)
cd ..
"$PY" art/crew.py                            # heros-data.js (ship sprite index, crew names)
echo "art rebuilt"
