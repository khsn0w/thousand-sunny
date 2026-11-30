"""README previews: the whole sea map, day and night, with ships at their islands and a battle in the lane.
Built from the baked art (art/monde) and the ship and foe sprites, the same files the mod draws.

  tools/.venv/bin/python tools/preview.py      -> docs/map-day.png, docs/map-night.png
"""
import json, os, re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'mods', 'thousand-sunny', 'art')
DOCS = os.path.join(ROOT, 'docs')

def data(name, var):
    s = open(os.path.join(ROOT, 'mods', 'thousand-sunny', name)).read()
    return json.loads(re.search(r'export const ' + var + r' = (\{.*?\});\n', s, re.S).group(1))

HEROES = data('heros-data.js', 'HEROES')
CREATURES = data('creatures-data.js', 'CREATURES')
SHIPS = [('luffy', 'walk_dr', 1760, 300), ('kaido', 'work', 1980, 250), ('law', 'idle', 1300, 362), ('shanks', 'walk_dl', 2150, 310),
         ('bigmom', 'rest', 260, 372), ('buggy', 'rest', 140, 330), ('whitebeard', 'idle', 2600, 335), ('blackbeard', 'walk_ur', 2380, 330),
         ('kid', 'work', 1580, 260), ('mihawk', 'idle', 2420, 245), ('marine', 'idle', 1000, 255)]
FOES = [('seaking', 'attaque', '', 1880, 300), ('warship', 'attaque', '-g', 2090, 250), ('kraken', 'pret', '', 1650, 255)]


def paste(img, path, info, x, y):
    im = Image.open(path).convert('RGBA')
    im = im.resize((info['w'], info['h']), Image.NEAREST)
    img.alpha_composite(im, (int(x - info['ax']), int(y - info['ay'])))


def main():
    os.makedirs(DOCS, exist_ok=True)
    for tag, sfx in (('jour', ''), ('nuit', '-n')):
        img = Image.new('RGBA', (3000, 400))
        for k in range(3):
            t = Image.open(os.path.join(ART, 'monde', f'{tag}-{k}.png')).convert('RGBA').resize((1000, 400), Image.NEAREST)
            img.alpha_composite(t, (k * 1000, 0))
        things = [(y, 'ship', s) for s in SHIPS for y in [s[3]]] + [(f[4], 'foe', f) for f in FOES]
        for _, kind, t in sorted(things, key=lambda x: x[0]):
            if kind == 'ship':
                key, an, x, y = t
                info = HEROES[key]['anims'][an]
                paste(img, os.path.join(ART, 'heros', key, an, f'00{sfx}.png'), info, x, y)
            else:
                name, pose, g, x, y = t
                paste(img, os.path.join(ART, 'creatures', name, f'{pose}{g}{sfx}.png'), CREATURES[name][pose], x, y)
        img = img.resize((3000, 400), Image.NEAREST)
        img.convert('RGB').save(os.path.join(DOCS, f"map-{'day' if tag == 'jour' else 'night'}.png"), optimize=True)
    print('ok')


if __name__ == '__main__':
    main()
