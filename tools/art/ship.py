"""Thousand Sunny: the ship scene, drawn by code.

Art canvas 1500 x 200 art px; 1 art px = 2 logical px; saved at 4x (2x display) as three
1000-logical tiles (art/monde/jour-K.png, nuit-K.png), plus the front cut-outs (avant-*),
the minimap, and the immersive bands (nord = sky above, sud = under the sea).
Also writes monde-data.js and terre-data.js.

Run: tools/.venv/bin/python tools/art/ship.py
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..', 'mods', 'thousand-sunny')
OUT = os.path.join(MOD, 'art', 'monde')
W, H = 1500, 200
UP = 4  # art px -> image px
LOG = 2  # art px -> logical px

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def hx(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def gradient(w, h, top, bottom, steps=8):
    """A vertical gradient quantised to `steps` bands with Bayer dithering at the edges."""
    t = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    yy, xx = np.mgrid[0:h, 0:w]
    q = np.clip(np.floor(t * (steps - 1) + BAYER[yy % 4, xx % 4]), 0, steps - 1) / (steps - 1)
    a, b = np.array(hx(top), float), np.array(hx(bottom), float)
    rgb = a[None, None] * (1 - q[..., None]) + b[None, None] * q[..., None]
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = rgb.astype(np.uint8)
    out[..., 3] = 255
    return Image.fromarray(out, 'RGBA')


class Layer:
    """An RGBA art layer with pixel drawing helpers."""

    def __init__(self, w=W, h=H):
        self.im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=hx(c) + (255,))

    def poly(self, pts, c):
        self.d.polygon(pts, fill=hx(c) + (255,))

    def disc(self, cx, cy, r, c):
        self.d.ellipse([cx - r, cy - r, cx + r - 1, cy + r - 1], fill=hx(c) + (255,))

    def ring(self, cx, cy, r, c, wdt=1):
        self.d.ellipse([cx - r, cy - r, cx + r - 1, cy + r - 1], outline=hx(c) + (255,), width=wdt)

    def line(self, a, b, c, wdt=1):
        self.d.line([a, b], fill=hx(c) + (255,), width=wdt)

    def px(self, x, y, c):
        if 0 <= x < self.im.width and 0 <= y < self.im.height:
            self.im.putpixel((int(x), int(y)), hx(c) + (255,))


# ------------------------------------------------------------------ palette
PAL = {
    'hull': '#9a5f30', 'hullDk': '#6e4020', 'hullLt': '#c07a3e', 'stripe': '#f2e4c0', 'stripeDk': '#cbb98f',
    'deck': '#d2a266', 'deckDk': '#a87a46', 'lawn': '#5fb84a', 'lawnDk': '#3f8a34', 'lawnLt': '#8fd86a',
    'wall': '#6a4228', 'wallDk': '#4e2f1c', 'beam': '#3b2414', 'floor': '#4a2e1a',
    'cream': '#f4ead2', 'creamDk': '#d6c8a6', 'mast': '#7a4a26', 'mastDk': '#55331a',
    'iron': '#4c5a66', 'ironDk': '#33404c', 'brass': '#d39a34', 'brassLt': '#ffd27a',
    'lion': '#ffd23f', 'lionDk': '#e0a628', 'mane': '#f08a24', 'maneDk': '#c8601a', 'ink': '#1a1410',
    'glass': '#2f8fd8', 'glassLt': '#7cc8f4', 'glassDk': '#1d5e9a', 'red': '#c8262e', 'green': '#3f8a34',
    'black': '#1a1d26', 'bone': '#efe2c0',
}
C = lambda k: PAL[k]

# levels (art px): feet lines
DECK_Y = 114   # top deck floor (feet)
LOW_Y = 172    # lower deck floor (feet)
NEST_Y = 39    # crow's nest floor (feet)
CUT = (270, 126, 1160, 176)  # cutaway rooms box
ROOMS = [('cuisine', 270, 470), ('bibliotheque', 470, 660), ('atelier', 660, 900), ('aquarium', 900, 1160)]
MAST_X = 722
HATCH = (585, 625)


# ------------------------------------------------------------------ backdrop
def sky(night=False):
    if night:
        im = gradient(W, H, '#070a20', '#1d2452', 10)
        rng = np.random.default_rng(3)
        for _ in range(260):
            x, y = rng.integers(0, W), rng.integers(0, 150)
            v = rng.choice(['#ffffff', '#cfd8ff', '#fff2c0'])
            im.putpixel((int(x), int(y)), hx(v) + (255,))
        L = Layer(); L.disc(1260, 30, 9, '#fff6d8'); L.disc(1264, 27, 8, '#070a20' if False else '#fff6d8')
        im.alpha_composite(L.im)
        return im
    im = gradient(W, H, '#4f9fe0', '#cfeaf6', 10)
    cloud(im, 90, 40, 1.0); cloud(im, 420, 22, 0.8); cloud(im, 980, 34, 1.1); cloud(im, 1380, 18, 0.7)
    return im


def cloud(im, x, y, s):
    L = Layer()
    for dx, dy, r in ((0, 6, 9), (12, 0, 12), (28, 4, 10), (40, 8, 7), (18, 10, 9)):
        L.disc(x + dx * s, y + dy * s, r * s, '#ffffff')
    for dx, dy, r in ((4, 12, 7), (24, 13, 8)):
        L.disc(x + dx * s, y + dy * s, r * s, '#e4f1fb')
    im.alpha_composite(L.im)


def sea(im, night=False):
    top = 148
    g = gradient(W, H - top, '#3a86c8' if not night else '#14244a', '#1d4f8a' if not night else '#0a1430', 6)
    im.alpha_composite(g, (0, top))
    L = Layer()
    rng = np.random.default_rng(7)
    for _ in range(140):
        x, y = int(rng.integers(0, W)), int(rng.integers(top + 2, H))
        L.rect(x, y, x + int(rng.integers(3, 9)), y + 1, '#8fd0f4' if not night else '#3a5a8a')
    L.rect(0, top, W, top + 1, '#bfe6fa' if not night else '#41608c')
    im.alpha_composite(L.im)


# ------------------------------------------------------------------ the ship
def hull(L):
    # hull silhouette: bow rises forward, stern squared; plank seams clipped to it
    pts = [(150, 112), (1060, 118), (1060, 66), (1345, 66), (1345, 118), (1330, 160), (1290, 199), (300, 199), (230, 170), (170, 135)]
    H_ = Layer(); H_.poly(pts, C('hull'))
    for y in range(124, 200, 6):
        H_.line((140, y), (1350, y), C('hullDk'))
    H_.rect(140, 192, 1350, 200, C('hullDk'))
    mask = Layer(); mask.poly(pts, '#ffffff')
    H_.im.putalpha(mask.im.getchannel('A'))
    L.im.alpha_composite(H_.im)
    L.poly([(150, 112), (1060, 118), (1060, 124), (160, 119)], C('stripe'))  # cream sheer stripe
    L.line((160, 124), (1060, 124), C('stripeDk'))


def cutaway(L):
    x0, y0, x1, y1 = CUT
    L.rect(x0 - 3, y0 - 3, x1 + 3, y1 + 2, C('beam'))
    L.rect(x0, y0, x1, y1, C('wall'))
    for x in range(x0, x1, 9):
        L.line((x, y0), (x, y1), C('wallDk'))
    L.rect(x0, y1 - 3, x1, y1, C('floor'))
    L.rect(x0, y0, x1, y0 + 3, C('beam'))
    for _, a, b in ROOMS[1:]:
        L.rect(a - 3, y0, a + 2, y1, C('beam'))
    galley(L); library(L); workshop(L); aquarium(L)
    # hatch and ladder to the top deck
    a, b = HATCH
    L.rect(a, DECK_Y, b, DECK_Y + 12, C('beam'))
    for y in range(DECK_Y + 2, LOW_Y, 6):
        L.rect(a + 6, y, b - 6, y + 2, C('deckDk'))
    L.rect(a + 4, DECK_Y, a + 7, LOW_Y + 1, C('mastDk')); L.rect(b - 7, DECK_Y, b - 4, LOW_Y + 1, C('mastDk'))


def galley(L):
    x0, y0, y1 = 270, CUT[1], CUT[3]
    L.rect(x0 + 14, y1 - 26, x0 + 44, y1 - 3, C('ironDk'))  # stove
    L.rect(x0 + 18, y1 - 20, x0 + 40, y1 - 12, C('ink'))
    L.rect(x0 + 26, y0 + 4, x0 + 32, y1 - 26, C('iron'))  # stove pipe
    L.rect(x0 + 60, y1 - 18, x0 + 190, y1 - 3, C('creamDk'))  # counter
    L.rect(x0 + 60, y1 - 20, x0 + 190, y1 - 17, C('cream'))
    for i, c in enumerate(('brass', 'iron', 'red', 'brass')):  # hanging pans
        cx = x0 + 80 + i * 26
        L.line((cx, y0 + 4), (cx, y0 + 14), C('ink'))
        L.disc(cx, y0 + 18, 5, C(c))
    L.ring(x0 + 120, y0 + 26, 8, C('brass'), 2); L.disc(x0 + 120, y0 + 26, 6, '#8fd0f4')  # porthole


def library(L):
    x0, x1, y0, y1 = 470, 660, CUT[1], CUT[3]
    rng = np.random.default_rng(11)
    cols = ['#c8262e', '#2f6b4a', '#2f4a7a', '#d39a34', '#6b3a8a', '#efe2c0', '#8a5a1f']
    for sy in (y0 + 8, y0 + 22, y0 + 36):
        L.rect(x0 + 6, sy + 11, x1 - 6, sy + 13, C('beam'))
        x = x0 + 8
        while x < x1 - 10:
            w = int(rng.integers(2, 5)); h = int(rng.integers(7, 11))
            L.rect(x, sy + 11 - h, x + w, sy + 11, cols[int(rng.integers(0, len(cols)))])
            x += w + 1
    L.rect(x0 + 120, y1 - 16, x0 + 170, y1 - 3, C('hullDk'))  # desk
    L.disc(x0 + 140, y1 - 22, 6, C('glass')); L.rect(x0 + 139, y1 - 17, x0 + 142, y1 - 15, C('brass'))  # globe


def workshop(L):
    x0, x1, y0, y1 = 660, 900, CUT[1], CUT[3]
    L.rect(x0 + 10, y0 + 6, x0 + 110, y0 + 30, C('wallDk'))  # tool board
    for i in range(8):
        x = x0 + 16 + i * 12
        L.rect(x, y0 + 9, x + 2, y0 + 24, C('iron'))
        L.rect(x - 2, y0 + 9, x + 4, y0 + 12, C('brass' if i % 2 else 'iron'))
    L.rect(x0 + 40, y1 - 14, x0 + 70, y1 - 9, C('ironDk')); L.rect(x0 + 48, y1 - 9, x0 + 62, y1 - 3, C('ironDk'))  # anvil
    for cx, cy, r in ((x0 + 170, y0 + 20, 12), (x0 + 192, y0 + 34, 8)):  # gears
        L.disc(cx, cy, r, C('brass')); L.disc(cx, cy, r // 2, C('wallDk'))
        for k in range(8):
            a = k * np.pi / 4
            L.rect(int(cx + np.cos(a) * r) - 1, int(cy + np.sin(a) * r) - 1, int(cx + np.cos(a) * r) + 2, int(cy + np.sin(a) * r) + 2, C('brass'))
    L.rect(x1 - 50, y1 - 16, x1 - 14, y1 - 3, C('hullLt'))  # crates
    L.rect(x1 - 50, y1 - 16, x1 - 14, y1 - 14, C('hullDk'))


def aquarium(L):
    x0, x1, y0, y1 = 900, 1160, CUT[1], CUT[3]
    L.rect(x0 + 8, y0 + 6, x1 - 8, y1 - 18, C('glassDk'))
    L.rect(x0 + 10, y0 + 8, x1 - 10, y1 - 20, C('glass'))
    rng = np.random.default_rng(5)
    for _ in range(14):
        fx, fy = int(rng.integers(x0 + 16, x1 - 20)), int(rng.integers(y0 + 12, y1 - 26))
        col = ['#ffd23f', '#f08a24', '#ff6a52', '#efe2c0'][int(rng.integers(0, 4))]
        L.rect(fx, fy, fx + 5, fy + 3, col); L.px(fx + 5, fy + 1, col); L.px(fx - 1, fy, col); L.px(fx - 1, fy + 2, col)
    for x in range(x0 + 14, x1 - 14, 22):
        L.line((x, y1 - 20), (x + 2, y1 - 30), C('green')); L.line((x + 3, y1 - 20), (x + 1, y1 - 27), C('lawn'))
    for _ in range(18):
        bx, by = int(rng.integers(x0 + 14, x1 - 14)), int(rng.integers(y0 + 10, y1 - 22))
        L.px(bx, by, C('glassLt'))
    L.rect(x0 + 20, y1 - 14, x1 - 20, y1 - 3, C('hullDk'))  # bar counter
    L.rect(x0 + 18, y1 - 16, x1 - 18, y1 - 13, C('hullLt'))


def top_deck(L):
    L.rect(165, DECK_Y, 1060, DECK_Y + 4, C('deck'))
    for x in range(170, 1060, 14):
        L.px(x, DECK_Y + 1, C('deckDk'))
    # lawn deck: turf with blades
    L.rect(300, DECK_Y - 1, 900, DECK_Y + 4, C('lawn'))
    rng = np.random.default_rng(9)
    for x in range(300, 900):
        if rng.random() < 0.5: L.px(x, DECK_Y - 2, C('lawnLt' if rng.random() < 0.5 else 'lawnDk'))
    # a little tree on the lawn
    L.rect(860, DECK_Y - 22, 864, DECK_Y, C('mastDk'))
    L.disc(862, DECK_Y - 28, 9, C('lawnDk')); L.disc(859, DECK_Y - 31, 6, C('lawn'))
    # back rail (behind the crew)
    L.rect(165, DECK_Y - 14, 1060, DECK_Y - 12, C('creamDk'))
    for x in range(170, 1060, 10):
        L.rect(x, DECK_Y - 12, x + 2, DECK_Y, C('creamDk'))
    # hatch opening in the deck
    a, b = HATCH
    L.rect(a, DECK_Y, b, DECK_Y + 4, C('beam'))
    # galley chimney
    L.rect(398, DECK_Y - 22, 406, DECK_Y, C('iron')); L.rect(396, DECK_Y - 24, 408, DECK_Y - 21, C('ironDk'))


def mast(L):
    L.rect(MAST_X - 4, 8, MAST_X + 4, DECK_Y, C('mast'))
    L.rect(MAST_X - 4, 8, MAST_X - 2, DECK_Y, C('mastDk'))
    # sail with the Jolly Roger
    L.rect(640, 46, 806, 49, C('mastDk'))
    L.rect(646, 100, 800, 103, C('mastDk'))
    L.poly([(648, 49), (798, 49), (804, 74), (798, 100), (648, 100), (642, 74)], C('cream'))
    L.poly([(648, 49), (668, 49), (662, 74), (668, 100), (648, 100), (642, 74)], C('creamDk'))
    jolly(L, MAST_X, 74, 1.0)
    # shrouds (rope ladder) from the deck to the nest
    for k in range(5):
        L.line((MAST_X + 8 + k * 6, DECK_Y - 12), (MAST_X + 2 + k, NEST_Y + 2), C('beam'))
    for y in range(NEST_Y + 8, DECK_Y - 12, 7):
        L.line((MAST_X + 4, y), (MAST_X + 8 + (y - NEST_Y) * 24 // (DECK_Y - NEST_Y), y), C('beam'))
    # flag at the top
    L.rect(MAST_X + 3, 2, MAST_X + 26, 15, C('black'))
    L.disc(MAST_X + 14, 8, 4, C('bone')); L.rect(MAST_X + 10, 3, MAST_X + 19, 5, C('lion')); L.rect(MAST_X + 12, 4, MAST_X + 17, 5, C('red'))
    # crow's nest platform (the basket front is a cut-out)
    L.rect(MAST_X - 34, NEST_Y, MAST_X + 34, NEST_Y + 4, C('mastDk'))
    L.rect(MAST_X - 34, NEST_Y - 14, MAST_X + 34, NEST_Y - 12, C('hullDk'))  # back rim


def nest_front(L):
    L.rect(MAST_X - 36, NEST_Y - 11, MAST_X + 36, NEST_Y + 3, C('hull'))
    for x in range(MAST_X - 36, MAST_X + 36, 6):
        L.rect(x, NEST_Y - 11, x + 1, NEST_Y + 3, C('hullDk'))
    L.rect(MAST_X - 37, NEST_Y - 13, MAST_X + 37, NEST_Y - 10, C('stripe'))


def rail_front(L):
    L.rect(165, DECK_Y - 9, 1060, DECK_Y - 7, C('stripe'))
    for x in range(168, 1060, 12):
        L.rect(x, DECK_Y - 7, x + 2, DECK_Y + 1, C('stripe'))


def jolly(L, cx, cy, s):
    L.line((cx - 16 * s, cy - 2 * s), (cx + 16 * s, cy + 18 * s), C('ink'), int(3 * s))
    L.line((cx + 16 * s, cy - 2 * s), (cx - 16 * s, cy + 18 * s), C('ink'), int(3 * s))
    L.disc(cx, cy + 2 * s, 11 * s, C('ink')); L.rect(cx - 6 * s, cy + 8 * s, cx + 6 * s, cy + 14 * s, C('ink'))
    L.disc(cx - 4 * s, cy + 2 * s, 3 * s, C('cream')); L.disc(cx + 4 * s, cy + 2 * s, 3 * s, C('cream'))
    L.d.ellipse([cx - 16 * s, cy - 10 * s, cx + 16 * s, cy - 4 * s], fill=hx(C('lion')) + (255,))
    L.d.pieslice([cx - 9 * s, cy - 18 * s, cx + 9 * s, cy - 2 * s], 180, 360, fill=hx(C('lion')) + (255,))
    L.rect(cx - 8 * s, cy - 9 * s, cx + 8 * s, cy - 7 * s, C('red'))


def stern(L):
    x0, x1, y0 = 1066, 1340, 72
    L.rect(x0, y0, x1, 118, C('cream'))
    L.rect(x0, y0, x0 + 4, 118, C('creamDk'))
    for x in range(x0 + 30, x1 - 20, 60):
        L.ring(x, 92, 9, C('brass'), 2); L.disc(x, 92, 7, '#8fd0f4')
    L.rect(x0 + 8, 92, x0 + 24, 118, C('hullDk')); L.px(x0 + 21, 106, C('brass'))  # door
    L.rect(x0 - 4, y0 - 6, x1 + 4, y0, C('hull'))
    for x in range(x0, x1, 10):
        L.rect(x, y0 - 14, x + 2, y0 - 6, C('creamDk'))
    L.rect(x0 - 4, y0 - 16, x1 + 4, y0 - 14, C('creamDk'))
    # helm wheel in front of the cabin
    hx_, hy = 1012, 90
    L.rect(hx_ - 3, hy, hx_ + 3, DECK_Y, C('mastDk'))
    L.ring(hx_, hy, 13, C('mast'), 3)
    for k in range(8):
        a = k * np.pi / 4
        L.line((hx_, hy), (hx_ + np.cos(a) * 15, hy + np.sin(a) * 15), C('mast'), 2)
    L.disc(hx_, hy, 3, C('brass'))
    # lantern
    L.rect(1080, 76, 1086, 84, C('brass')); L.rect(1081, 78, 1085, 83, C('lion'))


def figurehead(L):
    cx, cy = 118, 92
    for k in range(16):  # spiky mane
        a = k * np.pi / 8
        L.poly([(cx + np.cos(a - 0.2) * 22, cy + np.sin(a - 0.2) * 22), (cx + np.cos(a) * 34, cy + np.sin(a) * 34), (cx + np.cos(a + 0.2) * 22, cy + np.sin(a + 0.2) * 22)], C('mane' if k % 2 else 'maneDk'))
    L.disc(cx, cy, 24, C('mane'))
    L.disc(cx, cy, 18, C('lion'))
    L.disc(cx + 4, cy + 4, 15, C('lionDk')); L.disc(cx + 2, cy + 2, 15, C('lion'))
    L.disc(cx - 7, cy - 4, 3, C('ink')); L.disc(cx + 7, cy - 4, 3, C('ink'))
    L.rect(cx - 3, cy + 2, cx + 3, cy + 6, C('maneDk'))
    L.d.arc([cx - 9, cy + 2, cx + 9, cy + 14], 20, 160, fill=hx(C('ink')) + (255,), width=2)
    L.poly([(cx + 18, cy + 10), (158, 110), (166, 126), (cx + 10, cy + 22)], C('hullDk'))  # bracket to the bow
    L.poly([(cx + 18, cy + 8), (156, 108), (160, 114), (cx + 12, cy + 18)], C('hull'))


def ship_layers():
    base = Layer(); hull(base); cutaway(base); top_deck(base); mast(base); stern(base); figurehead(base)
    nest = Layer(); nest_front(nest)
    rail = Layer(); rail_front(rail)
    return base, {'nest': (nest, NEST_Y * LOG + 5), 'rail': (rail, DECK_Y * LOG + 10)}


# ------------------------------------------------------------------ night grading
def grade(im, mul, inner_mul=None):
    a = np.asarray(im).astype(np.float32)
    out = a.copy()
    out[..., :3] *= np.array(mul)[None, None]
    if inner_mul is not None:
        x0, y0, x1, y1 = CUT
        out[y0:y1, x0:x1, :3] = a[y0:y1, x0:x1, :3] * np.array(inner_mul)[None, None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')


def night_lights(im):
    L = Layer()
    for x in range(1096, 1320, 60):
        L.disc(x, 92, 7, '#ffd27a')
    L.rect(1081, 78, 1085, 83, '#fff2b0')
    L.rect(288, CUT[3] - 20, 310, CUT[3] - 12, '#ff8a2b')  # stove fire
    im.alpha_composite(L.im)


NIGHT = (0.42, 0.48, 0.78)
INNER = (0.85, 0.75, 0.6)


def waves(im, night):
    L = Layer()
    for x in range(0, W):
        top = 188 + int(round(2 * np.sin(x / 9.0) + np.sin(x / 23.0)))
        L.rect(x, top, x + 1, H, '#3a86c8' if not night else '#14244a')
        L.px(x, top, '#bfe6fa' if not night else '#41608c')
        if (x // 3) % 7 == 0: L.px(x, top + 1, '#8fd0f4' if not night else '#3a5a8a')
    im.alpha_composite(L.im)


# ------------------------------------------------------------------ outputs
def save_up(im, name):
    im.resize((im.width * UP, im.height * UP), Image.NEAREST).save(os.path.join(OUT, name), optimize=True)


def bbox_of(layer):
    return layer.im.getbbox()


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.startswith(('jour-', 'nuit-', 'avant-', 'nord-', 'sud-')) or f == 'minicarte.png':
            os.remove(os.path.join(OUT, f))
    base, fronts = ship_layers()
    day = sky(False); sea(day, False)
    night = sky(True); sea(night, True)
    ship_day = Image.new('RGBA', (W, H)); ship_day.alpha_composite(base.im)
    for lay, _ in fronts.values(): ship_day.alpha_composite(lay.im)
    ship_night = grade(ship_day, NIGHT, INNER); night_lights(ship_night)
    day.alpha_composite(ship_day); night.alpha_composite(ship_night)
    waves(day, False); waves(night, True)
    tiles = []
    for k in range(3):
        box = (k * 500, 0, (k + 1) * 500, H)
        save_up(day.crop(box).convert('RGB'), f'jour-{k}.png')
        save_up(night.crop(box).convert('RGB'), f'nuit-{k}.png')
        tiles.append({'k': k, 'x': k * 1000, 'w': 1000})
    fr = []
    for key, (lay, z) in fronts.items():
        b = bbox_of(lay)
        dayf = lay.im.crop(b)
        nightf = grade(dayf, NIGHT)
        save_up(dayf, f'avant-{key}-jour.png'); save_up(nightf, f'avant-{key}-nuit.png')
        fr.append({'key': key, 'x': b[0] * LOG, 'y': b[1] * LOG, 'w': (b[2] - b[0]) * LOG, 'h': (b[3] - b[1]) * LOG, 'z': z})
    day.convert('RGB').resize((448, 60), Image.LANCZOS).save(os.path.join(OUT, 'minicarte.png'))
    bands()
    with open(os.path.join(MOD, 'monde-data.js'), 'w') as f:
        f.write('// Generated by tools/art/ship.py. Do not edit: re-run the script.\n')
        f.write(f'export const WORLD = {json.dumps({"w": W * LOG, "h": H * LOG})};\n')
        f.write(f'export const TILES = {json.dumps(tiles)};\n')
        f.write('// front cut-outs: drawn above any unit whose depth (feet y + 3) is below z and that overlaps it\n')
        f.write('export const FRONTS = [\n' + ',\n'.join('  ' + json.dumps(x) for x in fr) + '\n];\n')
    with open(os.path.join(MOD, 'terre-data.js'), 'w') as f:
        f.write('// Generated by tools/art/ship.py: the bands above (sky) and below (under the sea) the ship.\n')
        f.write(f'export const EXT = {json.dumps({"nord": H * LOG, "sud": H * LOG, "tiles": [0, 1, 2]})};\n')
    print('ok', len(fr), 'fronts')


def bands():
    # nord: open sky above the masthead
    for night in (False, True):
        im = gradient(W, H, '#1f5fb0' if not night else '#03051a', '#4f9fe0' if not night else '#070a20', 10)
        if night:
            rng = np.random.default_rng(13)
            for _ in range(400):
                im.putpixel((int(rng.integers(0, W)), int(rng.integers(0, H))), hx(str(rng.choice(['#ffffff', '#cfd8ff']))) + (255,))
        else:
            for x, y, s in ((200, 120, 1.3), (640, 60, 1.0), (1100, 140, 1.4), (1340, 50, 0.9)):
                cloud(im, x, y, s)
        tag = 'nuit' if night else 'jour'
        for k in range(3):
            save_up(im.crop((k * 500, 0, (k + 1) * 500, H)).convert('RGB'), f'nord-{k}-{tag}.png')
    # sud: under the sea, light rays, seaweed and a sandy floor
    for night in (False, True):
        im = gradient(W, H, '#1d4f8a' if not night else '#0a1430', '#06142a' if not night else '#02060f', 10)
        L = Layer()
        rng = np.random.default_rng(21)
        L.poly([(0, 186), *[(x, 180 + int(4 * np.sin(x / 37))) for x in range(0, W + 1, 25)], (W, 200), (0, 200)], '#c8b07a' if not night else '#4a4232')
        for _ in range(40):
            x = int(rng.integers(0, W)); h = int(rng.integers(12, 40))
            for y in range(0, h, 2):
                L.px(x + int(2 * np.sin(y / 4)), 182 - y, '#2f8a4a' if not night else '#1a4030')
        for _ in range(30):
            x, y = int(rng.integers(0, W)), int(rng.integers(20, 170))
            col = ['#ffd23f', '#f08a24', '#7cc8f4'][int(rng.integers(0, 3))] if not night else '#3a5a8a'
            L.rect(x, y, x + 4, y + 2, col); L.px(x - 1, y, col); L.px(x - 1, y + 1, col)
        im.alpha_composite(L.im)
        tag = 'nuit' if night else 'jour'
        for k in range(3):
            save_up(im.crop((k * 500, 0, (k + 1) * 500, H)).convert('RGB'), f'sud-{k}-{tag}.png')


if __name__ == '__main__':
    main()
