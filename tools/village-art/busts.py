"""Thousand Sunny: the captains as voxel busts (head and shoulders), in the same engine and light as the ships,
for the wanted posters, the crew card and the pane headers.

The face looks at the viewer: in the iso view the viewer sits on the +x+y diagonal, so every part is placed in a
local frame where `a` runs to the screen's right ((x - y)/sqrt 2), `b` towards the viewer ((x + y)/sqrt 2), z up.

  ../.venv/bin/python busts.py [captain ...]   -> mods/thousand-sunny/art/ui/heros/<key>-buste.png
"""
import json, os, sys
import numpy as np
from PIL import Image
from engine import Vol
from gi import render, trim
import engine
from kit3d import *
from tex import M, PAL, t_noise, t_cloth, t_plaster

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'mods', 'thousand-sunny', 'art', 'ui', 'heros')
Q = np.sqrt(0.5)

def flat(i, c, **k):
    return M(i, c, t_noise, params={'amp': 0.25}, **k)

SKIN = flat(130, '#f2c49a', hs=16, light=1.15)
SKIN_D = flat(131, '#c98e62', hs=16)
SKIN_B = flat(132, '#6a96d6', hs=16)  # unused: kept for a future fish-man captain
BLACK = flat(133, '#26232c', hs=10)
WHITE = flat(134, '#f4f1ea', hs=8, light=1.05)
RED = flat(135, '#d0322c', hs=18)
STRAW = M(136, '#f0c64a', t_cloth, hs=18, light=1.2)
PINK = flat(137, '#f08ab8', hs=18, light=1.15)
GREEN = flat(138, '#3f7a4a', hs=18)
YELLOW = flat(139, '#f2c230', hs=16)
BLUE = flat(140, '#3a6ad8', hs=18)
PURPLE = flat(141, '#5a3a7a', hs=18)
BROWN = flat(142, '#7a5a3a', hs=16)
GOLD_ = flat(143, '#e0a32a', hs=18, light=1.3)
BONE = flat(144, '#f2ead6', hs=8)
EYE = flat(145, '#1a1820', hs=4)
EYE_Y = flat(146, '#ffd23f', hs=8, light=1.2)
LIP = flat(147, '#b8343e', hs=12)
COAT_W = M(148, '#f2efe6', t_cloth, light=1.05, hs=10)
COAT_B = M(149, '#24222c', t_cloth, hs=10)
SCAR = flat(150, '#a83030', hs=10)


class Bust:
    """A voxel volume with primitives in the viewer-facing frame (a right, b towards the viewer, z up)."""

    def __init__(self):
        engine.VS_DEFAULT[0] = 1 / 3.0
        self.v = Vol(-20, 20, -20, 20, 0, 46)

    @staticmethod
    def ab(X, Y):
        return (X - Y) * Q, (X + Y) * Q

    def ell(self, a, b, z, ra, rb, rz, mat, cut=None):
        def f(X, Y, Z):
            A, B = self.ab(X, Y)
            m = ((A - a) / ra) ** 2 + ((B - b) / rb) ** 2 + ((Z - z) / rz) ** 2 <= 1
            if cut is not None: m &= cut(A, B, Z)
            return m
        r = max(ra, rb) + 1
        x, y = (a + b) * Q, (b - a) * Q
        self.v.put((x - r * 1.5, x + r * 1.5, y - r * 1.5, y + r * 1.5, z - rz - 1, z + rz + 1), f, mat)

    def box(self, a0, a1, b0, b1, z0, z1, mat):
        def f(X, Y, Z):
            A, B = self.ab(X, Y)
            return (A >= a0) & (A < a1) & (B >= b0) & (B < b1) & (Z >= z0) & (Z < z1)
        self.v.put((-20, 20, -20, 20, z0, z1), f, mat)

    def cyl(self, a, b, r, z0, z1, mat):
        def f(X, Y, Z):
            A, B = self.ab(X, Y)
            return ((A - a) ** 2 + (B - b) ** 2 <= r * r) & (Z >= z0) & (Z < z1)
        self.v.put((-20, 20, -20, 20, z0, z1), f, mat)

    def fn(self, mat, f, z0=0, z1=46):
        self.v.put((-20, 20, -20, 20, z0, z1), lambda X, Y, Z: f(*self.ab(X, Y), Z), mat)


HZ = 26  # head centre height


def base(c, shirt, skin=SKIN, collar=None, coat=None):
    """Shoulders, neck and head; returns the bust to dress."""
    s = Bust()
    s.ell(0, 0, 4, 14, 8, 9, shirt, cut=lambda A, B, Z: Z < 13)  # shoulders and chest
    if coat:
        s.ell(0, -1, 5, 15.5, 9, 10, coat, cut=lambda A, B, Z: (Z < 14) & ((np.abs(A) > 5) | (B < 0)))
    s.cyl(0, 0, 3, 10, 18, skin)
    s.ell(0, 0, HZ, 8.5, 8, 9.5, skin)  # head
    if collar:
        s.box(-3, 3, 4, 8.5, 6, 12, collar)
    return s


def eyes(s, mat=EYE, dz=0, gap=3.2, size=1.4, brows=None):
    for k in (-1, 1):
        s.ell(k * gap, 7.4, HZ + 1 + dz, size, 1.2, size * 1.25, mat)
        if brows:
            s.box(k * gap - 1.8, k * gap + 1.8, 7.0, 8.4, HZ + 3.4 + dz, HZ + 4.2 + dz, brows)


def mouth(s, mat=EYE, w=2.6, dz=0, smile=False):
    if smile:
        s.fn(mat, lambda A, B, Z: (np.abs(A) < w + 1) & (B > 6.6) & (B < 8.2) & (np.abs(Z - (HZ - 4.6 + dz) - 0.12 * A * A) < 0.55))
    else:
        s.box(-w / 2, w / 2, 6.6, 8.2, HZ - 4.6 + dz, HZ - 4 + dz, mat)


def hair_cap(s, mat, low=HZ - 1, back=-1):
    s.ell(0, back, HZ + 2.5, 9.3, 8.6, 9, mat, cut=lambda A, B, Z: (Z > low) & ((B < 5) | (Z > HZ + 5)))


CAPTAINS = {}
def cap(key):
    def deco(f):
        CAPTAINS[key] = f
        return f
    return deco


@cap('luffy')
def luffy():
    s = base(None, RED)
    s.box(-2.5, 2.5, 6, 9, 0, 12, SKIN)  # open vest
    hair_cap(s, BLACK)
    for a in (-6, -2, 2, 6):
        s.ell(a, 6.8, HZ + 4.5, 1.6, 1.2, 1.8, BLACK)  # fringe tufts
    eyes(s); mouth(s, smile=True, w=3.2)
    s.box(-4.6, -2, 7.2, 8.4, HZ - 1.3, HZ - 0.8, SCAR)  # the scar under his eye
    s.ell(0, 0, HZ + 7, 15, 15, 1.6, STRAW)  # the straw hat
    s.ell(0, -0.5, HZ + 9.5, 8.6, 8.2, 4.8, STRAW, cut=lambda A, B, Z: Z > HZ + 7)
    s.ell(0, -0.5, HZ + 8.6, 8.9, 8.5, 1.3, RED)
    return s


@cap('shanks')
def shanks():
    s = base(None, WHITE, coat=COAT_B)
    hair_cap(s, RED, low=HZ - 5)
    s.ell(-7, 1, HZ - 1, 2.6, 4, 6, RED); s.ell(7, 1, HZ - 1, 2.6, 4, 6, RED)
    eyes(s, brows=RED); mouth(s, w=3)
    for k in range(3):
        s.box(-5.2 + k * 0.9, -4.4 + k * 0.9, 7.6, 8.6, HZ + 3.6 - k * 2.4, HZ + 4.6 - k * 2.4, SCAR)
    return s


@cap('bigmom')
def bigmom():
    s = base(None, WHITE, collar=PINK)
    s.ell(0, -2, HZ + 4, 13, 11, 10, PINK, cut=lambda A, B, Z: (Z > HZ) & (B < 5))
    s.ell(-11, -1, HZ - 3, 4, 5, 7, PINK); s.ell(11, -1, HZ - 3, 4, 5, 7, PINK)
    eyes(s, size=1.6); mouth(s, LIP, w=4.2, smile=True)
    s.ell(0, 0, HZ + 11, 11, 6, 2.2, BLACK)  # a pirate hat
    s.ell(0, 0, HZ + 14, 6, 4.5, 3.4, BLACK, cut=lambda A, B, Z: Z > HZ + 11)
    s.box(-1.5, 1.5, 4.5, 6.4, HZ + 11.5, HZ + 14, BONE)
    return s


@cap('kaido')
def kaido():
    s = base(None, PURPLE, skin=SKIN_D)
    hair_cap(s, BLACK, low=HZ - 9, back=-2)
    s.ell(0, -4, HZ - 8, 10, 5, 10, BLACK)  # long hair down the back
    for k in (-1, 1):  # two great horns
        s.fn(BONE, lambda A, B, Z, k=k: ((A - k * (5 + (Z - HZ - 7) * 0.45)) ** 2 + (B - 1) ** 2 < (1.8 - (Z - HZ - 7) * 0.12) ** 2) & (Z > HZ + 6), HZ + 6, HZ + 20)
    eyes(s, brows=BLACK)
    s.fn(BLACK, lambda A, B, Z: (np.abs(A) < 5 - (HZ - 4 - Z) * 0.6) & (B > 5.5) & (B < 8.6) & (Z < HZ - 3) & (Z > HZ - 11))  # beard
    s.box(-12, 12, -2, 2, 11, 13, GOLD_)
    return s


@cap('blackbeard')
def blackbeard():
    s = base(None, WHITE, skin=SKIN_D, coat=COAT_B)
    s.ell(0, 0, HZ + 3, 9.8, 9.2, 7.6, BLACK, cut=lambda A, B, Z: Z > HZ + 2)  # bandana
    s.ell(-8, -1, HZ + 1, 3, 4, 4, BLACK); s.ell(8, -1, HZ + 1, 3, 4, 4, BLACK)
    eyes(s); mouth(s, LIP, w=4, smile=True)
    s.fn(BLACK, lambda A, B, Z: (np.abs(A) < 6.5) & (B > 4) & (B < 8.8) & (Z < HZ - 4) & (Z > HZ - 9) & ~((np.abs(A) < 2.5) & (Z > HZ - 6)))
    return s


@cap('whitebeard')
def whitebeard():
    s = base(None, GREEN, skin=SKIN, coat=COAT_W)
    s.ell(0, 0, HZ + 3, 9.8, 9.2, 7.6, BLACK, cut=lambda A, B, Z: Z > HZ + 2)
    eyes(s, brows=BLACK)
    for k in (-1, 1):  # the crescent mustache
        s.fn(WHITE, lambda A, B, Z, k=k: (k * A > 1) & (k * A < 11) & (B > 6) & (B < 9.4) & (np.abs(Z - (HZ - 2.5) - 0.1 * (A * A)) < 0.9))
    return s


@cap('law')
def law():
    s = base(None, YELLOW)
    s.box(-2, 2, 6, 9, 3, 9, BLACK)  # the jolly roger on his hoodie
    s.ell(0, -0.5, HZ + 4, 9.8, 9.2, 8, WHITE, cut=lambda A, B, Z: Z > HZ + 1.5)  # spotted hat
    for (a, z) in ((-5, HZ + 6), (3, HZ + 8), (6, HZ + 4), (-1, HZ + 10), (-7, HZ + 3)):
        s.ell(a, 7, z, 1.4, 2, 1.4, BROWN)
    s.ell(-7, 3, HZ - 2, 2, 3, 4, BLACK); s.ell(7, 3, HZ - 2, 2, 3, 4, BLACK)
    eyes(s, brows=BLACK); mouth(s)
    s.box(-0.8, 0.8, 6.6, 8.4, HZ - 7.5, HZ - 5, BLACK)  # goatee
    return s


@cap('kid')
def kid():
    s = base(None, BLACK, coat=RED)
    for (a, z, r) in ((-6, HZ + 6, 3), (-2, HZ + 9, 3.5), (3, HZ + 9, 3.5), (7, HZ + 6, 3), (0, HZ + 5, 4)):
        s.ell(a, -1, z, r, r, r * 1.3, RED)
    s.ell(-3.4, 6.4, HZ + 6, 2.2, 1.4, 2.2, GOLD_); s.ell(3.4, 6.4, HZ + 6, 2.2, 1.4, 2.2, GOLD_)  # goggles
    eyes(s); mouth(s, BLACK, w=4, smile=True)
    return s


@cap('buggy')
def buggy():
    s = base(None, RED, skin=WHITE, coat=RED)
    s.ell(-8, -1, HZ - 2, 3, 4, 8, BLUE); s.ell(8, -1, HZ - 2, 3, 4, 8, BLUE)
    eyes(s, brows=BLUE); mouth(s, LIP, w=5, smile=True)
    s.ell(0, 8.2, HZ - 1, 2.2, 2.2, 2.2, RED)  # the nose
    s.fn(BLACK, lambda A, B, Z: (np.abs(A) < 13 - (Z - HZ - 6) * 1.2) & (np.abs(B) < 5 + (Z - HZ - 6) * 0.2) & (Z > HZ + 5) & (Z < HZ + 12), HZ + 5, HZ + 12)
    s.box(-1.5, 1.5, 4, 6, HZ + 8, HZ + 10, BONE)
    return s


@cap('mihawk')
def mihawk():
    s = base(None, BLACK, coat=COAT_B)
    hair_cap(s, BLACK)
    eyes(s, EYE_Y, brows=BLACK)
    for k in (-1, 1):
        s.fn(BLACK, lambda A, B, Z, k=k: (k * A > 0.5) & (k * A < 5) & (B > 6.8) & (B < 8.6) & (np.abs(Z - (HZ - 3) + 0.25 * np.abs(A)) < 0.6))
    s.box(-0.6, 0.6, 6.8, 8.6, HZ - 7.5, HZ - 5, BLACK)
    s.ell(0, 0, HZ + 6, 16, 14, 1.4, BLACK)  # the wide hat and its plume
    s.ell(0, -0.5, HZ + 8.5, 8.5, 8, 4, BLACK, cut=lambda A, B, Z: Z > HZ + 6)
    s.fn(WHITE, lambda A, B, Z: (np.abs(B + 3 - (A - 5) * 0.2) < 1.2) & (A > 4) & (A < 15) & (np.abs(Z - (HZ + 9 + (A - 4) * 0.7)) < 1.2), HZ + 8, HZ + 20)
    return s


@cap('marine')
def marine():
    s = base(None, WHITE, collar=BLUE)
    hair_cap(s, BROWN)
    eyes(s); mouth(s)
    s.ell(0, -0.5, HZ + 6, 10, 9.6, 6.5, WHITE, cut=lambda A, B, Z: Z > HZ + 4)  # the Marine cap
    s.ell(0, 3.4, HZ + 4.6, 7, 6, 0.8, BLUE)
    s.ell(0, 0, HZ + 5, 9.9, 9.5, 0.9, BLUE)
    return s


def build(key):
    s = CAPTAINS[key]()
    r = trim(render(s.v, PAL, S=3.0, shadows=False, ground=False))
    im = Image.fromarray(r['color'])
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    keys = sys.argv[1:] or list(CAPTAINS)
    for k in keys:
        im = build(k)
        im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(os.path.join(OUT, f'{k}-buste.png'), optimize=True)
        print(k, im.size, flush=True)


if __name__ == '__main__':
    main()
