"""Thousand Sunny sea map: the islands and the Red Line, voxel models in WoCC's engine (same rules as
buildings.py: world units, footprint centred on (0,0), ground z=0, visible faces +x right and +y left).

  ../.venv/bin/python islands.py [name ...]     renders into assets/ (b-<name>.png, -shadow, -night, ...)
"""
import json, os, sys, time
import numpy as np
from engine import Vol, save2x, hash3
from gi import render, trim
import engine
from kit3d import *
from tex import M, PAL, t_stone, t_noise, t_leaf, t_glass, t_plaster, t_cloth, t_wood

S_B = 1.0
engine.VS_DEFAULT[0] = 1 / S_B

RED_ROCK = M(60, '#b4503a', t_noise, params={'amp': 1.1, 'sc': 3}, hs=26, light=1.25)
RED_ROCK_D = M(61, '#8e3a2c', t_noise, params={'amp': 1.0, 'sc': 2}, hs=24)
SAND = M(62, '#e6cf92', t_noise, params={'amp': 0.5}, hs=16, light=1.12)
CLOUD = M(63, '#f4f6ff', t_noise, params={'amp': 0.35, 'sc': 3}, light=1.06, hs=10, cool=220)
CLOUD_S = M(64, '#cfd8f2', t_noise, params={'amp': 0.4, 'sc': 3}, hs=10, cool=225)
BUBBLE = M(65, '#bfe6ff', t_glass, night='#bfe6ff', hs=8, light=1.2)
MANG = M(66, '#7a5a3a', t_wood, hs=22)
NAVY = M(67, '#2e4f8a', t_plaster, params={'texamp': 0.4}, hs=18)
WHITE = M(68, '#f2efe6', t_plaster, params={'texamp': 0.5, 'detail': 0.5}, light=1.06, hs=12)
DARK_STONE = M(69, '#4e4a58', t_stone, params={'ch': 7, 'bl': 11, 'moss': 40}, hs=22)
DEAD_WOOD = M(70, '#4a3a34', t_wood, hs=16)
PALM = M(71, '#4f9a3a', t_leaf, hs=28, light=1.35)

B = {}


def bld(name):
    def deco(f):
        B[name] = f
        return f
    return deco


def blob(v, cx, cy, cz, r, mat, seed=1, n=8, squash=1.0):
    rng = np.random.default_rng(seed)
    blobs = [(cx, cy, cz, r * 0.8)]
    for _ in range(n):
        a = rng.uniform(0, 2 * np.pi); e = rng.uniform(-0.4, 0.8)
        d = r * rng.uniform(0.4, 0.7)
        blobs.append((cx + d * np.cos(a) * np.cos(e), cy + d * np.sin(a) * np.cos(e), cz + d * np.sin(e) * 0.7 * squash, r * rng.uniform(0.4, 0.6)))
    for (bx, by, bz, br) in blobs:
        v.put((bx - br - 2, bx + br + 2, by - br - 2, by + br + 2, bz - br - 2, bz + br + 2),
              lambda X, Y, Z, bx=bx, by=by, bz=bz, br=br: (X - bx) ** 2 + (Y - by) ** 2 + ((Z - bz) / squash) ** 2 <= br * br, mat)


# ------------------------------------------------------------------ the Red Line
@bld('redline')
def redline():
    """A slice of the continent: a towering red cliff along y, Mary Geoise's white towers on top, a sea gate at its foot."""
    L_, T_, H_ = 200, 40, 230
    v = Vol(-T_ - 30, T_ + 30, -L_ - 10, L_ + 10, 0, H_ + 80)

    def bump(X, Y, Z, sc, seed):
        return engine.vnoise2(Y + Z * 0.3, Z + X * 0.2, sc, seed) - 0.5

    def wall(X, Y, Z):
        n = bump(X, Y, Z, 26, 7) * 22 + bump(X, Y, Z, 9, 8) * 7
        lean = (1 - Z / H_) * 14
        top = H_ + bump(X, Y, Z * 0, 40, 9) * 26
        return (np.abs(X) < T_ + lean + n) & (Z < top) & (np.abs(Y) < L_ - bump(X, Y * 0, Z, 30, 10) * 16)

    def strata(X, Y, Z):
        k = np.floor((Z + bump(X, Y, Z, 30, 11) * 10) / 15) % 3
        return np.where(k == 1, RED_ROCK_D, RED_ROCK)
    v.put((-T_ - 30, T_ + 30, -L_ - 10, L_ + 10, 0, H_ + 20), wall, strata)
    # the sea gate: an arch through the foot of the cliff
    v.put((-T_ - 14, T_ + 14, -24, 24, 0, 46), lambda X, Y, Z: (Y ** 2 / 24 ** 2 + Z ** 2 / 46 ** 2) < 1, 0)
    v.put((T_ + 2, T_ + 10, -28, 28, 0, 52), lambda X, Y, Z: ((Y ** 2 / 28 ** 2 + Z ** 2 / 52 ** 2) < 1) & ((Y ** 2 / 24 ** 2 + Z ** 2 / 46 ** 2) >= 1), MARBLE)
    # Mary Geoise on top: white towers with gold domes
    for (y, h, r) in ((-110, 34, 9), (-70, 46, 11), (-25, 58, 13), (20, 40, 10), (62, 52, 12), (105, 30, 8)):
        v.cyl(0, y, r, H_ - 16, H_ + h, MARBLE)
        v.cone(0, y, r + 1, H_ + h, H_ + h + r * 1.2, GOLD, p=0.7)
        for zz in range(H_ + 8, H_ + h - 4, 10):
            v.box(r - 1.5, r + 0.6, y - 2, y + 2, zz, zz + 5, GLASS)
    v.box(-14, 14, -130, 130, H_ - 16, H_ + 4, MARBLE)
    return v


# ------------------------------------------------------------------ Sabaody
def mangrove(v, cx, cy, h, r, seed):
    for k in range(6):  # roots arching into the water
        a = k * np.pi / 3 + seed
        v.capsule((cx + np.cos(a) * r * 1.6, cy + np.sin(a) * r * 1.6, 0), (cx + np.cos(a) * r * 0.5, cy + np.sin(a) * r * 0.5, 18), 2.6, MANG)
    v.cyl(cx, cy, r, 12, h, MANG)
    blob(v, cx, cy, h + 8, r * 3.0, LEAF, seed=seed, n=12, squash=0.5)
    v.box(cx - 2, cx + 2, cy + r - 1, cy + r + 1, 26, 34, WHITE)  # grove number plate


@bld('sabaody')
def sabaody():
    v = Vol(-90, 90, -90, 90, 0, 200)
    mangrove(v, -24, -20, 128, 13, 1)
    mangrove(v, 30, 18, 104, 11, 2)
    mangrove(v, -10, 44, 80, 8, 3)
    for (x, y, z, r) in ((10, -40, 70, 7), (40, -10, 104, 5), (-44, 10, 88, 6), (24, 50, 50, 4), (-30, -52, 40, 5)):
        v.ell(x, y, z, r, r, r, BUBBLE)
    # a little coating shop by the water
    v.box(36, 56, -40, -20, 0, 16, PLANK)
    v.roof(33, 59, -43, -17, 15, 26, ROOF_R, axis='y', th=3, fill=PLANK)
    return v


# ------------------------------------------------------------------ Ohara
@bld('ohara')
def ohara():
    """The Tree of Knowledge: a giant hollow tree full of books, windows in its trunk."""
    v = Vol(-80, 80, -80, 80, 0, 230)
    for k in range(7):
        a = k * 2 * np.pi / 7
        v.capsule((np.cos(a) * 34, np.sin(a) * 34, 0), (np.cos(a) * 12, np.sin(a) * 12, 40), 6, BARK)
    v.cone(0, 0, 30, 0, 170, BARK, p=0.6, r1=19)
    for (a, z) in ((0.2, 30), (0.9, 56), (0.4, 84), (1.1, 110), (0.6, 132)):
        x, y = np.cos(a) * 20, np.sin(a) * 20
        v.box(x - 3, x + 3, y - 3, y + 3, z, z + 9, GLASS)
    v.box(18, 24, 6, 14, 0, 18, PLANK)  # door
    blob(v, 0, 0, 170, 62, LEAF, seed=7, n=14, squash=0.6)
    blob(v, 18, 20, 150, 30, LEAF_D, seed=8, n=5, squash=0.6)
    v.box(32, 52, 34, 46, 0, 14, PLASTER)  # the scholars' hut
    v.roof(30, 54, 32, 48, 13, 22, ROOF_B, axis='x', th=3, fill=PLASTER)
    return v


# ------------------------------------------------------------------ Kuraigana
@bld('kuraigana')
def kuraigana():
    """A gloomy island: a broken castle on a rock, dead trees, a lone flag."""
    v = Vol(-70, 70, -70, 70, 0, 170)
    blob(v, 0, 0, 10, 46, DARK_STONE, seed=3, n=7, squash=0.5)
    for (x, y, r, h, broken) in ((-12, -10, 12, 96, False), (20, 8, 9, 70, True), (-24, 26, 8, 58, True)):
        v.cyl(x, y, r, 14, h, DARK_STONE)
        if broken:
            v.put((x - r, x + r, y - r, y + r, h - 16, h), lambda X, Y, Z, x=x, h=h: Z > h - 16 + (X - x) * 1.2, 0)
        else:
            v.cone(x, y, r + 3, h, h + 26, ROOF_S, p=1.0)
            v.box(x - 0.6, x + 0.6, y - 0.6, y + 0.6, h + 26, h + 40, METAL)
            v.box(x + 0.6, x + 10, y - 0.6, y + 0.6, h + 32, h + 39, CLOTH_R)
        for zz in range(30, h - 10, 18):
            v.box(x + r - 1.5, x + r + 0.6, y - 1.5, y + 1.5, zz, zz + 6, GLASS)
    v.box(-12, 20, -4, 6, 14, 52, DARK_STONE)
    for (x, y) in ((36, -26), (-40, -20), (30, 36)):
        v.capsule((x, y, 10), (x + 2, y - 3, 40), 1.6, DEAD_WOOD)
        v.capsule((x + 1, y - 1, 28), (x + 10, y - 6, 38), 1.0, DEAD_WOOD)
        v.capsule((x + 1, y - 2, 32), (x - 8, y + 2, 42), 1.0, DEAD_WOOD)
    return v


# ------------------------------------------------------------------ Skypiea
@bld('skypiea')
def skypiea():
    """Clouds on the sea, Heaven's Gate: an arch of cloud with a gate and a palm."""
    v = Vol(-80, 80, -80, 80, 0, 170)
    blob(v, 0, 0, 14, 58, CLOUD, seed=11, n=14, squash=0.4)
    blob(v, -30, 30, 8, 28, CLOUD_S, seed=12, n=6, squash=0.45)
    # the gate: two cloud pillars and an arch, a sign on top
    for y in (-26, 26):
        blob(v, -10, y, 50, 12, CLOUD, seed=13 + abs(y), n=5, squash=1.6)
        v.cyl(-10, y, 8, 20, 80, CLOUD)
    v.put((-20, 0, -40, 40, 70, 120), lambda X, Y, Z: ((Y ** 2 / 34 ** 2 + (Z - 70) ** 2 / 40 ** 2) < 1) & ((Y ** 2 / 24 ** 2 + (Z - 70) ** 2 / 30 ** 2) >= 1), CLOUD)
    v.box(-14, -6, -16, 16, 104, 116, PLANK_R)
    v.box(-6, -5, -12, 12, 107, 113, GOLD)
    for (x, y) in ((30, -30), (40, 20)):
        v.capsule((x, y, 20), (x + 4, y - 2, 64), 2.0, MANG)
        blob(v, x + 4, y - 2, 66, 12, PALM, seed=x, n=6, squash=0.35)
    return v


# ------------------------------------------------------------------ Marine base
@bld('marine')
def marine():
    """A small Marine base: white walls, a blue-roofed tower, the gull flag."""
    v = Vol(-60, 60, -60, 60, 0, 150)
    blob(v, 0, 0, 6, 48, SAND, seed=21, n=6, squash=0.25)
    v.box(-30, 30, -30, 30, 6, 34, WHITE)
    for k in range(-30, 30, 8):
        v.box(29, 31, k, k + 4, 34, 40, WHITE); v.box(k, k + 4, 29, 31, 34, 40, WHITE)
    v.cyl(0, 0, 14, 34, 90, WHITE)
    v.cone(0, 0, 18, 90, 112, NAVY, p=0.9)
    for zz in (46, 64):
        v.box(13, 15, -3, 3, zz, zz + 8, GLASS)
    v.box(30, 31.5, -10, 10, 12, 26, NAVY)  # MARINE banner
    v.box(-0.8, 0.8, -0.8, 0.8, 112, 132, METAL)
    v.box(0.8, 16, -0.6, 0.6, 122, 131, CLOTH_W)
    v.box(5, 11, -0.7, 0.7, 124, 129, CLOTH_B)
    for (x, y) in ((-22, 36), (22, 36)):
        v.box(x - 2, x + 2, y - 2, y + 2, 6, 14, METAL)  # bollards
    return v


# ------------------------------------------------------------------ small things
@bld('reef')
def reef():
    v = Vol(-26, 26, -26, 26, 0, 30)
    blob(v, 0, 0, 4, 14, DARK_STONE, seed=31, n=6, squash=0.6)
    blob(v, 12, 8, 2, 7, STONE, seed=32, n=4, squash=0.6)
    return v


@bld('palm-isle')
def palm_isle():
    v = Vol(-36, 36, -36, 36, 0, 70)
    blob(v, 0, 0, 2, 20, SAND, seed=41, n=5, squash=0.25)
    v.capsule((0, 0, 4), (6, -4, 46), 2.0, MANG)
    blob(v, 6, -4, 48, 13, PALM, seed=42, n=7, squash=0.3)
    return v


WATERLINE = 10  # world units: what is built below this blocks ships


def footprint(v, r):
    """Where the model meets the sea, in sprite pixels: voxel columns filled near the waterline (so arches such
    as the Red Line's sea gate stay open), projected to z=0. sea.py turns these into the ships' no-go zones."""
    low = max(1, int(np.ceil((WATERLINE - v.o[2]) / v.vs)))
    cols = np.argwhere((v.m[:, :, :low] > 0).any(axis=2))
    x = (cols[:, 0] + 0.5) * v.vs + v.o[0]
    y = (cols[:, 1] + 0.5) * v.vs + v.o[1]
    hh, ww = r['color'].shape[:2]
    out = np.zeros((hh, ww, 4), np.uint8)
    ax, ay = r['anchor']
    for du, dv in ((0, 0), (0.5, 0.25), (-0.5, 0.25), (0, 0.5)):
        px = np.round(ax + S_B * (x - y) + du).astype(int)
        py = np.round(ay + S_B * (x + y) / 2 + dv).astype(int)
        ok = (px >= 0) & (px < ww) & (py >= 0) & (py < hh)
        out[py[ok], px[ok], 3] = 255
    return out


def build(name):
    t = time.time()
    engine.VS_DEFAULT[0] = 1 / S_B
    v = B[name]()
    r = trim(render(v, PAL, S=S_B))
    r['foot'] = footprint(v, r)
    print(name, 'rendered', r['color'].shape, 'anchor', r['anchor'], f'{time.time() - t:.1f}s', flush=True)
    return r


if __name__ == '__main__':
    OUT = os.environ.get('OUT', 'assets')
    os.makedirs(OUT, exist_ok=True)
    meta = json.load(open(OUT + '/meta.json')) if os.path.exists(OUT + '/meta.json') else {}
    for name in (sys.argv[1:] or list(B)):
        r = build(name)
        save2x(r['color'], f'{OUT}/b-{name}.png')
        save2x(r['shadow'], f'{OUT}/b-{name}-shadow.png')
        save2x(r['emis'], f'{OUT}/b-{name}-night.png')
        save2x(r['nightlit'], f'{OUT}/b-{name}-nightlit.png')
        save2x(r['cast'], f'{OUT}/b-{name}-cast.png')
        save2x(r['foot'], f'{OUT}/b-{name}-foot.png')
        meta['b-' + name] = {'w': int(r['color'].shape[1]), 'h': int(r['color'].shape[0]), 'ax': int(r['anchor'][0]), 'ay': int(r['anchor'][1])}
        json.dump(meta, open(OUT + '/meta.json', 'w'), indent=1)
