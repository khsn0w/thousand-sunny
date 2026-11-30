"""Thousand Sunny: the crew, drawn by code (chibi pixel sprites, original drawings).

One body rig, traits per character. Canvas 30 x 48 art px, feet at (15, 46); 1 art px = 2 logical px,
saved at 4x (2x display). Writes, in mods/thousand-sunny:
  art/heros/<key>/stand.png (+ -n night), <anim>/NN.png (+ -n) for idle, walk_dl/dr/ul/ur, work, rest
  art/ui/heros/<key>-p22.png, -p26.png, -carte.png   portraits for the board, pane headers, unit card
  heros-data.js                                       sizes, anchors, frame counts, fps, walk speed

Run: tools/.venv/bin/python tools/art/crew.py
"""
import json, math, os, shutil
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..', 'mods', 'thousand-sunny')
OUT = os.path.join(MOD, 'art', 'heros')
UI = os.path.join(MOD, 'art', 'ui', 'heros')
CW, CH = 30, 48
FX, FY = 15, 46  # feet
UP = 4
LOG = 2
OUTLINE = (26, 20, 16, 255)


def hx(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def shade(h, k):
    r, g, b, _ = hx(h)
    return '#%02x%02x%02x' % tuple(int(max(0, min(255, c * k))) for c in (r, g, b))


class S:
    """A sprite canvas with pixel helpers (coordinates in art px)."""

    def __init__(self):
        self.im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def r(self, x0, y0, x1, y1, c):
        if x1 > x0 and y1 > y0: self.d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=hx(c))

    def e(self, x0, y0, x1, y1, c):
        self.d.ellipse([x0, y0, x1 - 1, y1 - 1], fill=hx(c))

    def p(self, x, y, c):
        if 0 <= x < CW and 0 <= y < CH: self.im.putpixel((int(x), int(y)), hx(c))

    def l(self, a, b, c, w=1):
        self.d.line([a, b], fill=hx(c), width=w)

    def poly(self, pts, c):
        self.d.polygon(pts, fill=hx(c))


SKIN = '#f6c79a'
INK = '#1a1410'


# ------------------------------------------------------------------ the crew
CREW = {
    'luffy': dict(name='Luffy', role='Straw Hat Pirates', home='mer', skin=SKIN, hair='#1c1a22', top='#d8282e', bottom='#2f5fb0', shoes='#c89a5a',
                  bare_legs=True, hairstyle='spiky', hat='straw', open_top=True, prop='stretch', scar=True),
    'shanks': dict(name='Shanks', role='Red Hair Pirates', home='mer', skin=SKIN, hair='#c8262e', top='#f2efe6', bottom='#6a4a2a', shoes='#2a2a2a',
                   hairstyle='short', cape='#1c1a22', eyescar=True, open_top=True, prop='sword'),
    'bigmom': dict(name='Big Mom', role='Big Mom Pirates', home='mer', skin='#f6c79a', hair='#f08ab8', top='#f6f0f4', bottom='#d84a7a', shoes='#2a2a2a',
                   hairstyle='afro', big=True, hat='tricorn', lips=True, skirt=True, prop='punch'),
    'kaido': dict(name='Kaido', role='Beasts Pirates', home='mer', skin='#e8b88a', hair='#1c1a22', top='#6a3a8a', bottom='#4a3a6a', shoes='#2a2a2a',
                  hairstyle='long', big=True, horns=True, beard='#1c1a22', sash='#c8a040', prop='punch'),
    'blackbeard': dict(name='Blackbeard', role='Blackbeard Pirates', home='mer', skin='#d8a070', hair='#1c1a22', top='#f2efe6', bottom='#2a2a3a', shoes='#2a2a2a',
                       hairstyle='curly', bandana='#2a2a3a', big=True, beard='#1c1a22', cape='#1c1a22', prop='punch'),
    'whitebeard': dict(name='Whitebeard', role='Whitebeard Pirates', home='mer', skin='#e8b88a', hair='#e8e2d0', top='#3a5a3a', bottom='#2a2a3a', shoes='#2a2a2a',
                       hairstyle='none', bandana='#1c1a22', big=True, mustache='#f2efe6', cape='#f2efe6', prop='sword'),
    'law': dict(name='Law', role='Heart Pirates', home='mer', skin='#e8b88a', hair='#1c1a22', top='#f2c230', bottom='#6a5a4a', shoes='#2a2a2a',
                hairstyle='short', hat='spotted', goatee=True, prop='sword'),
    'kid': dict(name='Kid', role='Kid Pirates', home='mer', skin=SKIN, hair='#d8282e', top='#3a2a2a', bottom='#2a2a3a', shoes='#2a2a2a',
                hairstyle='spiky', goggles=True, cape='#a8302a', lips=True, prop='punch'),
    'buggy': dict(name='Buggy', role='Buggy Pirates', home='mer', skin='#f2e6da', hair='#3a6ad8', top='#d8282e', bottom='#3a2a5a', shoes='#2a2a2a',
                  hairstyle='long', hat='tricorn', clownnose=True, cape='#d8282e', prop='sword'),
    'mihawk': dict(name='Mihawk', role='Hawk-Eye', home='mer', skin='#e8b88a', hair='#1c1a22', top='#1c1a22', bottom='#1c1a22', shoes='#2a2a2a',
                   hairstyle='short', hat='plume', mustache='#1c1a22', yelloweyes=True, prop='sword'),
    'marine': dict(name='Marine', role='Marine patrol', home='marine', skin=SKIN, hair='#5a3a1e', top='#f2efe6', bottom='#2e5fa8', shoes='#2a2a2a',
                   hairstyle='short', hat='cap', capcol='#f2efe6', capband='#2e5fa8', stripes='#2e5fa8', prop='sword'),
}


# ------------------------------------------------------------------ the rig
class Pose:
    def __init__(self, bob=0, lleg=0, rleg=0, larm=0, rarm=None, blink=False, look=0, sit=False, work=0.0):
        self.bob, self.lleg, self.rleg, self.larm, self.rarm = bob, lleg, rleg, larm, rarm
        self.blink, self.look, self.sit, self.work = blink, look, sit, work


def geom(c):
    """Key y lines and widths for the body variant."""
    if c.get('small'):
        return dict(head=(8, 18, 22, 31), torso=(11, 31, 19, 39), legs=(39, 46), lx=(12, 14), rx=(16, 18), arm=2)
    if c.get('big'):
        return dict(head=(8, 6, 22, 21), torso=(8, 21, 22, 34), legs=(34, 46), lx=(10, 13), rx=(17, 20), arm=3)
    return dict(head=(8, 6, 22, 21), torso=(10, 21, 20, 33), legs=(33, 46), lx=(11, 13), rx=(17, 19), arm=2)


def draw(key, pose):
    c = CREW[key]
    g = geom(c)
    s = S()
    dy = pose.bob + (7 if pose.sit else 0)
    hx0, hy0, hx1, hy1 = g['head']; hy0 += dy; hy1 += dy
    tx0, ty0, tx1, ty1 = g['torso']; ty0 += dy; ty1 += dy
    cx = (hx0 + hx1) // 2

    # behind the body: long hair, afro
    if c['hairstyle'] == 'long':
        s.r(hx0 - 1, hy0 + 2, hx1 + 1, hy1 + 7, c['hair'])
    if c['hairstyle'] == 'afro':
        s.e(hx0 - 5, hy0 - 9, hx1 + 5, hy0 + 11, c['hair'])
        s.e(hx0 - 3, hy0 - 8, hx1 + 2, hy0 + 6, shade(c['hair'], 1.6))
        s.e(hx0 - 4, hy0 - 8, hx1 + 4, hy0 + 9, c['hair'])

    if c.get('cape'):
        s.poly([(tx0 - 3, ty0), (tx1 + 3, ty0), (tx1 + 6, FY - 2), (tx0 - 6, FY - 2)], c['cape'])
        s.r(tx0 - 3, ty0, tx0 + 1, ty0 + 2, '#ffd23f'); s.r(tx1 - 1, ty0, tx1 + 3, ty0 + 2, '#ffd23f')
    # legs
    if pose.sit:
        s.r(tx0 - 2, FY - 6, tx1 + 2, FY - 1, c['bottom'])
        s.r(tx0 - 3, FY - 3, tx0, FY, c['shoes']); s.r(tx1, FY - 3, tx1 + 3, FY, c['shoes'])
    else:
        ly0 = g['legs'][0] + pose.bob
        for (x0, x1), lift in ((g['lx'], pose.lleg), (g['rx'], pose.rleg)):
            top = ly0
            bot = FY - lift
            if c.get('bare_legs') or c.get('briefs'):
                cut = top + (4 if c.get('briefs') or c.get('skirt') else 6)
                s.r(x0, top, x1, cut, c['bottom']); s.r(x0, cut, x1, bot, c['skin'])
            else:
                s.r(x0, top, x1, bot, c['bottom'])
            s.r(x0 - (1 if x0 < cx else 0), bot - 1, x1 + (1 if x1 > cx else 0), bot + 1, c['shoes'])
    if c.get('skirt') and not pose.sit:
        s.poly([(tx0 - 1, ty1 + 3), (tx1 + 1, ty1 + 3), (tx1 - 1, ty1 - 1), (tx0 + 1, ty1 - 1)], c['bottom'])

    # torso
    s.r(tx0, ty0, tx1, ty1 + (0 if pose.sit else 1), c['top'])
    if c.get('open_top'):
        s.r(cx - 2, ty0, cx + 2, ty0 + 7, c['skin'])
    if c.get('stripes'):
        for y in range(ty0 + 1, ty1, 3): s.r(tx0, y, tx1, y + 1, c['stripes'])
    if c.get('flowers'):
        for (fx, fy) in ((tx0 + 1, ty0 + 3), (tx1 - 2, ty0 + 6), (tx0 + 2, ty0 + 9)): s.p(fx, fy, '#ffd23f')
    if c.get('overalls'):
        s.r(tx0 + 1, ty0 + 5, tx1 - 1, ty1 + 1, c['bottom']); s.r(tx0 + 2, ty0, tx0 + 3, ty0 + 5, c['bottom']); s.r(tx1 - 3, ty0, tx1 - 2, ty0 + 5, c['bottom'])
    if c.get('tie'):
        s.r(cx - 1, ty0, cx + 1, ty0 + 3, '#3a6ad8'); s.r(cx - 1, ty0, cx + 1, ty0 + 7, c['tie'])
    if c.get('sash'):
        s.r(tx0, ty1 - 4, tx1, ty1 - 1, c['sash'])
    if c.get('swords'):
        for i, col in enumerate(('#f2efe6', '#c8262e', '#1a1410')):
            s.l((tx0 - 1 + i, ty1 - 5), (tx0 - 4 + i, ty1 + 5), col)

    # arms: left swings, right swings or works
    a = g['arm']
    s.r(tx0 - a, ty0 + 1 + pose.larm, tx0, ty0 + 9 + pose.larm, c['top'] if not c.get('big') else c['skin'])
    s.r(tx0 - a, ty0 + 9 + pose.larm, tx0, ty0 + 11 + pose.larm, c['skin'])
    if pose.rarm is None:
        s.r(tx1, ty0 + 1 - pose.larm, tx1 + a, ty0 + 9 - pose.larm, c['top'] if not c.get('big') else c['skin'])
        s.r(tx1, ty0 + 9 - pose.larm, tx1 + a, ty0 + 11 - pose.larm, c['skin'])
    else:
        work_arm(s, c, (tx1 + a // 2, ty0 + 2), pose.rarm, pose.work, a)
    if c.get('big'):
        s.p(tx0 - 2, ty0 + 5, '#3a6ad8'); s.p(tx1 + 1, ty0 + 5, '#3a6ad8')

    # head
    s.e(hx0, hy0, hx1, hy1, c['skin'])
    if c.get('skull'):
        s.r(cx - 3, hy1 - 3, cx + 3, hy1, c['skin'])
    face(s, c, cx + pose.look, hy0, hy1, pose)
    hair(s, c, hx0, hy0, hx1, hy1, cx)
    if c.get('horns'):
        s.poly([(hx0 + 1, hy0 + 2), (hx0 + 4, hy0 + 2), (hx0 - 2, hy0 - 8)], '#f2ead6'); s.poly([(hx1 - 4, hy0 + 2), (hx1 - 1, hy0 + 2), (hx1 + 2, hy0 - 8)], '#f2ead6')
    hats(s, c, hx0, hy0, hx1, hy1, cx)
    return outline(s.im)


def face(s, c, cx, hy0, hy1, pose):
    ey = hy0 + 8
    if c.get('muzzle'):
        s.e(cx - 4, ey + 1, cx + 4, ey + 7, c['muzzle'])
    if c.get('skull'):
        s.r(cx - 5, ey - 1, cx - 1, ey + 3, INK); s.r(cx + 1, ey - 1, cx + 5, ey + 3, INK)
        s.p(cx - 1, ey + 4, INK); s.p(cx, ey + 4, INK)
        for x in range(cx - 3, cx + 3): s.p(x, ey + 6, INK if x % 2 else c['skin'])
        return
    if pose.blink:
        s.r(cx - 4, ey + 1, cx - 2, ey + 2, INK); s.r(cx + 2, ey + 1, cx + 4, ey + 2, INK)
    elif c.get('glasses'):
        s.r(cx - 6, ey - 1, cx + 6, ey + 2, INK); s.p(cx - 4, ey - 1, '#7cc8f4')
    else:
        s.r(cx - 4, ey, cx - 2, ey + 2, INK); s.r(cx + 2, ey, cx + 4, ey + 2, INK)
        s.p(cx - 4, ey, '#ffffff'); s.p(cx + 2, ey, '#ffffff')
    if c.get('hairstyle') == 'fringe':
        s.r(cx + 1, ey - 2, cx + 6, ey + 3, c['hair'])
    if c.get('brow'):
        s.p(cx - 4, ey - 2, INK); s.p(cx - 2, ey - 3, INK); s.p(cx - 3, ey - 3, INK)
    if c.get('scar'):
        s.p(cx - 4, ey + 3, '#c8262e')
    if c.get('eyescar'):
        for k in range(3): s.p(cx - 5 + k, ey - 2 + k * 2, '#c8262e')
    if c.get('yelloweyes'):
        s.p(cx - 3, ey + 1, '#ffd23f'); s.p(cx + 3, ey + 1, '#ffd23f')
    if c.get('clownnose'):
        s.e(cx - 2, ey + 2, cx + 2, ey + 6, '#e8262e')
    if c.get('lips'):
        s.r(cx - 2, ey + 6, cx + 3, ey + 7, '#c8264e')
    if c.get('beard'):
        s.poly([(cx - 6, ey + 4), (cx + 6, ey + 4), (cx + 3, ey + 11), (cx - 3, ey + 11)], c['beard'])
        s.r(cx - 2, ey + 6, cx + 2, ey + 7, '#c8264e' if c.get('lips') else shade(c['skin'], 0.5))
    if c.get('mustache'):
        s.poly([(cx - 1, ey + 5), (cx - 9, ey + 1), (cx - 6, ey + 6)], c['mustache']); s.poly([(cx + 1, ey + 5), (cx + 9, ey + 1), (cx + 6, ey + 6)], c['mustache'])
    if c.get('goatee'):
        s.r(cx - 1, ey + 7, cx + 2, ey + 10, '#1c1a22')
    if c.get('nose'):
        s.r(cx - 9, ey + 3, cx - 1, ey + 5, c['skin']); s.p(cx - 9, ey + 4, shade(c['skin'], 0.7))
    if c.get('bluenose'):
        s.r(cx - 1, ey + 3, cx + 1, ey + 5, '#3a6ad8')
    if c.get('tusks'):
        s.p(cx - 3, ey + 6, '#ffffff'); s.p(cx + 3, ey + 6, '#ffffff')
    s.r(cx - 1, ey + 6, cx + 2, ey + 7, shade(c['skin'], 0.55))
    if c.get('nose') is None and not c.get('muzzle'):
        s.p(cx - 3, ey + 4, shade(c['skin'], 0.88)); s.p(cx + 3, ey + 4, shade(c['skin'], 0.88))


def hair(s, c, hx0, hy0, hx1, hy1, cx):
    h = c['hair']; st = c['hairstyle']
    if st == 'spiky':
        s.r(hx0, hy0, hx1, hy0 + 5, h)
        for x in range(hx0, hx1, 3): s.poly([(x, hy0 + 5), (x + 3, hy0 + 5), (x + 1, hy0 + 8)], h)
    elif st == 'short':
        s.e(hx0, hy0 - 1, hx1, hy0 + 9, h); s.r(hx0, hy0 + 3, hx0 + 2, hy0 + 8, h); s.r(hx1 - 2, hy0 + 3, hx1, hy0 + 8, h)
        for x in range(hx0 + 1, hx1 - 1, 3): s.p(x, hy0 - 2, h)
    elif st == 'long':
        s.e(hx0 - 1, hy0 - 2, hx1 + 1, hy0 + 8, h); s.r(hx0 - 1, hy0 + 3, hx0 + 2, hy1 + 5, h); s.r(hx1 - 2, hy0 + 3, hx1 + 1, hy1 + 5, h)
        s.r(hx0 + 1, hy0 + 2, cx + 1, hy0 + 5, h)
    elif st == 'curly':
        for (x, y) in ((hx0 - 1, hy0 - 2), (hx0 + 4, hy0 - 4), (hx0 + 9, hy0 - 4), (hx1 - 3, hy0 - 2), (hx0 - 2, hy0 + 3), (hx1 - 1, hy0 + 3)):
            s.e(x, y, x + 7, y + 7, h)
    elif st == 'fringe':
        s.e(hx0, hy0 - 1, hx1, hy0 + 9, h); s.r(cx - 1, hy0 + 3, hx1, hy0 + 9, h); s.r(hx0, hy0 + 3, hx0 + 2, hy0 + 8, h)
    elif st == 'pompadour':
        s.r(hx0 - 1, hy0 - 6, hx1 + 1, hy0 + 4, h); s.r(hx0 - 3, hy0 - 6, hx0 + 4, hy0 - 2, h); s.r(hx0, hy0 + 2, hx0 + 2, hy0 + 7, h)
        s.r(hx0 - 1, hy0 - 6, hx1 + 1, hy0 - 5, shade(h, 1.3))
    elif st == 'bun':
        s.e(hx0, hy0 - 1, hx1, hy0 + 8, h); s.e(cx - 3, hy0 - 6, cx + 3, hy0 + 1, h); s.r(hx0, hy0 + 3, hx0 + 2, hy1 - 2, h); s.r(hx1 - 2, hy0 + 3, hx1, hy1 - 2, h)
    if c.get('bandana'):
        s.r(hx0, hy0 + 1, hx1, hy0 + 4, c['bandana']); s.r(hx1 - 1, hy0 + 2, hx1 + 3, hy0 + 4, c['bandana'])
    if c.get('goggles'):
        s.e(cx - 5, hy0 - 1, cx - 1, hy0 + 3, '#d39a34'); s.e(cx + 1, hy0 - 1, cx + 5, hy0 + 3, '#d39a34')
        s.p(cx - 3, hy0 + 1, '#7cc8f4'); s.p(cx + 3, hy0 + 1, '#7cc8f4')


def hats(s, c, hx0, hy0, hx1, hy1, cx):
    hat = c.get('hat')
    if hat == 'straw':
        s.e(hx0 - 5, hy0 + 1, hx1 + 5, hy0 + 6, '#f0c64a')
        s.e(cx - 6, hy0 - 6, cx + 6, hy0 + 6, '#f0c64a')
        s.r(cx - 6, hy0 - 1, cx + 6, hy0 + 2, '#c8262e')
        s.p(hx0 - 3, hy0 + 3, '#d8a830'); s.p(hx1 + 2, hy0 + 3, '#d8a830')
    elif hat == 'tophat':
        if c.get('antlers'):
            s.l((hx0 + 1, hy0 + 1), (hx0 - 4, hy0 - 5), '#7a4a26'); s.l((hx0 - 2, hy0 - 2), (hx0 - 4, hy0 + 1), '#7a4a26')
            s.l((hx1 - 2, hy0 + 1), (hx1 + 3, hy0 - 5), '#7a4a26'); s.l((hx1 + 1, hy0 - 2), (hx1 + 3, hy0 + 1), '#7a4a26')
        s.r(hx0 - 1, hy0 + 2, hx1 + 1, hy0 + 4, '#e86a9a')
        s.r(cx - 5, hy0 - 6, cx + 5, hy0 + 3, '#e86a9a')
        s.r(cx - 1, hy0 - 4, cx + 1, hy0 + 1, '#ffffff'); s.r(cx - 3, hy0 - 3, cx + 3, hy0 - 1, '#ffffff')
    elif hat == 'tricorn':
        s.poly([(hx0 - 5, hy0 + 4), (hx1 + 5, hy0 + 4), (cx + 4, hy0 - 6), (cx - 4, hy0 - 6)], '#1c1a22')
        s.r(hx0 - 4, hy0 + 2, hx1 + 4, hy0 + 4, '#c8a040')
        s.p(cx, hy0 - 2, '#efe2c0'); s.p(cx - 1, hy0 - 1, '#efe2c0'); s.p(cx + 1, hy0 - 1, '#efe2c0')
    elif hat == 'spotted':
        s.e(hx0 - 1, hy0 - 4, hx1 + 1, hy0 + 7, '#f2efe6'); s.r(hx0 - 1, hy0 + 3, hx1 + 1, hy0 + 6, '#f2efe6')
        for (x, y) in ((cx - 4, hy0 - 1), (cx + 2, hy0), (cx - 1, hy0 + 3), (cx + 5, hy0 + 4), (cx - 6, hy0 + 4)): s.r(x, y, x + 2, y + 2, '#7a5a3a')
    elif hat == 'plume':
        s.e(hx0 - 6, hy0 + 1, hx1 + 6, hy0 + 6, '#1c1a22'); s.r(cx - 5, hy0 - 4, cx + 5, hy0 + 3, '#1c1a22')
        s.l((cx + 4, hy0 - 2), (cx + 11, hy0 - 9), '#f2efe6', 2)
    elif hat == 'cap':
        s.r(hx0, hy0 - 1, hx1, hy0 + 4, c['capcol']); s.r(hx0 - 2, hy0 + 3, cx, hy0 + 5, c['capcol'])
        s.r(hx0, hy0 + 2, hx1, hy0 + 4, c.get('capband', c['capcol']))
    elif hat == 'mini':
        s.r(cx - 4, hy0 - 11, cx + 4, hy0 - 4, '#1f1f2a'); s.r(cx - 6, hy0 - 5, cx + 6, hy0 - 3, '#1f1f2a')
        s.r(cx - 4, hy0 - 7, cx + 4, hy0 - 6, '#c8262e')


def work_arm(s, c, sh, angle, k, a):
    """Right arm at `angle` (deg, 0 = straight right, 90 = down) with the character's prop."""
    prop = c['prop']
    L = 8
    if prop == 'stretch':
        L = int(8 + 14 * k)  # rubber arm reaching out
    rad = math.radians(angle)
    hand = (sh[0] + math.cos(rad) * L, sh[1] + math.sin(rad) * L)
    sleeve = c['skin'] if c.get('big') or prop == 'stretch' else c['top']
    s.l(sh, hand, sleeve, a)
    s.e(hand[0] - 1.5, hand[1] - 1.5, hand[0] + 2.5, hand[1] + 2.5, c['skin'])
    tip = lambda n: (hand[0] + math.cos(rad - 1.2) * n, hand[1] + math.sin(rad - 1.2) * n)
    if prop == 'sword':
        s.l(hand, tip(13), '#d8dde6', 1); s.p(*map(int, hand), '#1a1410')
    elif prop == 'staff':
        s.l((hand[0] - 3, hand[1] + 6), (hand[0] + 3, hand[1] - 10), '#5ab0e8', 1)
    elif prop == 'hammer':
        e = tip(7); s.l(hand, e, '#7a4a26', 1); s.r(e[0] - 2, e[1] - 2, e[0] + 2, e[1] + 2, '#6b7684')
    elif prop == 'pan':
        e = tip(5); s.l(hand, e, '#3a3a3a', 1); s.e(e[0] - 3, e[1] - 2, e[0] + 3, e[1] + 2, '#2a2a2a')
    elif prop in ('book', 'book2'):
        s.r(hand[0] - 4, hand[1] - 3, hand[0] + 1, hand[1] + 2, '#c8262e' if prop == 'book' else '#6b3a8a')
        s.r(hand[0] - 3, hand[1] - 2, hand[0], hand[1] + 1, '#f2ead6')
    elif prop == 'wrench':
        e = tip(7); s.l(hand, e, '#8a96a6', 2); s.r(e[0] - 2, e[1] - 2, e[0] + 1, e[1] + 1, '#8a96a6')
    elif prop == 'violin':
        s.e(sh[0] - 6, sh[1] - 1, sh[0], sh[1] + 5, '#a8602a'); s.l(hand, tip(9), '#e8dcc0', 1)
    elif prop == 'mop':
        s.l((hand[0], hand[1] - 8), (hand[0], hand[1] + 9), '#a87a46', 1); s.r(hand[0] - 2, hand[1] + 8, hand[0] + 3, hand[1] + 11, '#e8e2d0')


def outline(im):
    a = np.asarray(im).copy()
    m = a[..., 3] > 0
    ring = ndimage.binary_dilation(m) & ~m
    a[ring] = OUTLINE
    return Image.fromarray(a, 'RGBA')


# ------------------------------------------------------------------ animations
WORK_ANGLE = {'stretch': (0, 0, 0, 0), 'sword': (-60, -20, 30, 10), 'staff': (-40, -30, -40, -50), 'hammer': (-70, -30, 20, -30),
              'pan': (-30, 0, 20, 0), 'book': (100, 95, 100, 105), 'book2': (100, 95, 100, 105), 'wrench': (-50, -10, 30, -10),
              'violin': (150, 160, 150, 140), 'punch': (0, -5, 0, 5), 'mop': (80, 70, 80, 90)}


def anims(key):
    c = CREW[key]
    out = {}
    out['stand'] = [draw(key, Pose())]
    out['idle'] = [draw(key, Pose(bob=b, blink=(i == 3))) for i, b in enumerate((0, 0, 1, 0))]
    walk = []
    for i in range(8):
        ph = i / 8 * 2 * math.pi
        walk.append(draw(key, Pose(bob=-1 if i in (2, 6) else 0, lleg=2 if i in (1, 2) else 0, rleg=2 if i in (5, 6) else 0, larm=1 if i < 4 else -1, look=-1)))
    out['walk_dl'] = walk
    out['walk_ur'] = walk
    angs = WORK_ANGLE[c['prop']]
    if c['prop'] == 'stretch':
        out['work'] = [draw(key, Pose(rarm=0, work=k)) for k in (0.0, 0.5, 1.0, 0.5)]
    elif c['prop'] == 'punch':
        out['work'] = [draw(key, Pose(rarm=0, work=0, larm=x)) for x in (0, 1, 0, -1)]
    else:
        out['work'] = [draw(key, Pose(rarm=a_, bob=(1 if i == 2 else 0))) for i, a_ in enumerate(angs)]
    out['rest'] = [draw(key, Pose(sit=True, blink=True, bob=b)) for b in (0, 0, 1, 1)]
    return out


FPS = {'idle': 4, 'walk_dl': 10, 'walk_ur': 10, 'work': 8, 'rest': 3}
MIRROR = {'walk_dr': 'walk_dl', 'walk_ul': 'walk_ur'}


def night(im):
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    rgb = a[..., :3]
    lum = rgb @ np.array([0.3, 0.55, 0.15], np.float32)
    nc = rgb * np.array([0.20, 0.25, 0.46]) + lum[..., None] * np.array([0.05, 0.07, 0.16]) + np.array([6, 9, 26])
    out = nc * 0.62 + rgb * np.array([0.42, 0.46, 0.62]) * 0.38
    a[..., :3] = np.clip(out, 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def up(im, k=UP):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def put(im, path):
    big = up(im)
    big.save(path + '.png', optimize=True)
    night(big).save(path + '-n.png', optimize=True)


def portraits(key, stand):
    bg = (22, 36, 58, 255); rim = (211, 154, 52, 255); rimDk = (138, 99, 52, 255)
    for size in (22, 26):
        crop = stand.crop((15 - size // 2, 0, 15 - size // 2 + size, size)) if not CREW[key].get('small') else stand.crop((15 - size // 2, 10, 15 - size // 2 + size, 10 + size))
        tile = Image.new('RGBA', (size, size), bg)
        tile.alpha_composite(crop)
        d = ImageDraw.Draw(tile)
        d.rectangle([0, 0, size - 1, size - 1], outline=rim); d.line([(1, size - 2), (size - 2, size - 2)], fill=rimDk)
        up(tile, 2).save(os.path.join(UI, f'{key}-p{size}.png'), optimize=True)
    # wanted-poster photo, 92 x 62 logical: the bust at 3 logical px per art px on a warm wash
    photo = Image.new('RGBA', (92, 62), (214, 190, 140, 255))
    pd = ImageDraw.Draw(photo)
    for y in range(62):
        pd.line([(0, y), (91, y)], fill=(214 - y // 3, 190 - y // 3, 140 - y // 4, 255))
    top = 12 if CREW[key].get('small') else 0
    bust = stand.crop((1, top, 29, top + 31))
    photo.alpha_composite(bust.resize((56, 62), Image.NEAREST), (18, 0))
    up(photo, 2).save(os.path.join(UI, f'{key}-affiche.png'), optimize=True)
    card = Image.new('RGBA', (66, 98), bg)
    card.alpha_composite(up(stand, 2), (3, 1))
    d = ImageDraw.Draw(card)
    d.rectangle([0, 0, 65, 97], outline=rim); d.rectangle([1, 1, 64, 96], outline=rimDk)
    up(card, 2).save(os.path.join(UI, f'{key}-carte.png'), optimize=True)


def main():
    """Portraits of every captain, then heros-data.js: the ships' sprite index (tools/village-art/ships.py) and CREW."""
    if os.path.isdir(UI): shutil.rmtree(UI)
    os.makedirs(UI)
    for key in CREW:
        portraits(key, draw(key, Pose()))
    ships = os.path.join(HERE, '..', 'village-art', 'assets', 'ships.json')
    index = json.load(open(ships)) if os.path.exists(ships) else {}
    with open(os.path.join(MOD, 'heros-data.js'), 'w') as f:
        f.write('// Generated by tools/art/crew.py from tools/village-art/ships.py\'s index: the ships in art/heros/. Re-run both to update.\n')
        f.write('// Per crew: stand {w,h,ax,ay} (logical px, waterline anchor); anims {name: {n, fps, w, h, ax, ay}}; speed (px/s).\n')
        f.write('export const HEROES = {\n' + ',\n'.join(f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in index.items()) + '\n};\n')
        meta = {k: {kk: v[kk] for kk in ('name', 'role', 'home')} for k, v in CREW.items()}
        f.write('/** Who each crew is: its captain\'s name, the crew name and its home (lieux.js SPOTS key). */\n')
        f.write('export const CREW = ' + json.dumps(meta, indent=1) + ';\n')
    sheet()
    print('ok', len(CREW), 'captains,', len(index), 'ships')


def sheet():
    """A contact sheet for review: every crew member's stand, a walk, a work and a rest frame."""
    keys = list(CREW)
    rows = []
    for key in keys:
        fr = anims(key)
        rows.append([fr['stand'][0], fr['walk_dl'][2], fr['work'][1], fr['work'][2], fr['rest'][0]])
    sh = Image.new('RGBA', (len(rows[0]) * (CW + 4), len(rows) * (CH + 4)), (120, 170, 220, 255))
    for r, row in enumerate(rows):
        for c, im in enumerate(row): sh.alpha_composite(im, (c * (CW + 4), r * (CH + 4)))
    up(sh, 3).save(os.path.join(HERE, 'crew-sheet.png'))


if __name__ == '__main__':
    main()
