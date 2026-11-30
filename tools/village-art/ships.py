"""Thousand Sunny: the crews' ships, voxel models in WoCC's engine, rendered in the 4 iso headings.

Writes mods/thousand-sunny/art/heros/<crew>/ (stand, idle, rest, work, walk_dl/dr/ul/ur frames, day and
night copies) and the sprite part of heros-data.js (crew.py writes the captains' portraits and CREW).

  ../.venv/bin/python ships.py [crew ...]
"""
import json, os, shutil, sys, time
import numpy as np
from PIL import Image, ImageDraw
from engine import Vol, hash3
from gi import render, trim
import engine
from kit3d import *
from tex import M, PAL, t_noise, t_plaster, t_cloth, t_wood, t_plank, t_metal

S = 1.0
engine.VS_DEFAULT[0] = 1 / 1.2
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..', 'mods', 'thousand-sunny')
OUT = os.path.join(MOD, 'art', 'heros')

def mat(i, base, tex=t_plank, **k):
    return M(i, base, tex, **k)

HULL_SUNNY = mat(80, '#c98a3a', hs=22)
LAWN = M(81, '#5fb84a', t_noise, params={'amp': 0.6}, hs=26, light=1.3)
LION = M(82, '#ffcf3a', t_noise, params={'amp': 0.3}, hs=18, light=1.2)
MANE = M(83, '#e8742a', t_noise, params={'amp': 0.5}, hs=20)
SAIL = M(84, '#f4ecd6', t_cloth, light=1.08, hs=12)
INK_ = M(85, '#1c1a22', t_noise, params={'amp': 0.2}, hs=10)
HULL_RED = mat(86, '#7a2a24', hs=22)
HULL_DARK = mat(87, '#3a3440', hs=18)
PINK = M(88, '#f08ab8', t_plaster, params={'texamp': 0.4}, hs=20, light=1.15)
FROST = M(89, '#fff4f8', t_plaster, params={'texamp': 0.3}, light=1.05, hs=10)
PURPLE = mat(90, '#4a2e6a', hs=22)
DRAGON = M(91, '#3a7ad0', t_noise, params={'amp': 0.6}, hs=20)
WHALE = M(92, '#eef0f2', t_plaster, params={'texamp': 0.4}, light=1.05, hs=12, cool=215)
YELLOW_SUB = M(93, '#f2c230', t_metal, hs=16, light=1.2)
HULL_PUNK = mat(94, '#5a2420', hs=20)
CIRCUS_R = M(95, '#d83a2e', t_cloth, params={'stripe': 96, 'sw': 5}, hs=22)
CIRCUS_Y = M(96, '#f2c230', t_cloth, hs=18)
COFFIN = mat(97, '#2a2228', hs=14)
GREEN_FIRE = M(98, '#5aff8a', t_noise, params={'amp': 1.2}, emissive=3.2, night='#7affa0', rim=False)
MARINE_W = M(99, '#f2f2ee', t_plank, light=1.06, hs=12)
MARINE_B = M(100, '#2e5fa8', t_plank, hs=20)
SAIL_BLACK = M(101, '#24222c', t_cloth, hs=12)
SAIL_PINK = M(102, '#f6c6dc', t_cloth, hs=14)
SAIL_RED = M(103, '#b8322a', t_cloth, hs=20)


# ------------------------------------------------------------------ the parts (local frame: bow towards +x)
def hull(v, L, Wd, Hh, m, deck=PLANK, rail=None, stern_h=0):
    def width(X):
        t = X / (L / 2)
        bow = np.clip((1 - t) / 0.55, 0, 1) ** 0.55
        stern = np.clip((1 + t) / 0.18, 0, 1) ** 0.5
        return (Wd / 2) * np.minimum(bow, stern)

    def body(X, Y, Z):
        w = width(X) * (0.72 + 0.28 * np.clip(Z / Hh, 0, 1))
        return (np.abs(Y) <= w) & (Z >= 0) & (Z < Hh + np.where(X < -L / 2 + L * 0.22, stern_h, 0)) & (np.abs(X) <= L / 2)
    v.put((-L / 2, L / 2, -Wd / 2, Wd / 2, 0, Hh + stern_h), body, m)
    v.put((-L / 2, L / 2, -Wd / 2, Wd / 2, Hh - 1, Hh), lambda X, Y, Z: (np.abs(Y) <= width(X) - 1.5) & (np.abs(X) < L / 2 - 2), deck)
    r = rail or m
    v.put((-L / 2, L / 2, -Wd / 2, Wd / 2, Hh, Hh + 2.5), lambda X, Y, Z: (np.abs(Y) <= width(X)) & (np.abs(Y) > width(X) - 1.2) & (X > -L / 2 + L * 0.22), r)
    return width


def mast(v, x, z0, h, sail=SAIL, w=18, emblem=None, crow=None):
    v.cyl(x, 0, 1.3, z0, z0 + h, TIMBER)
    zs0, zs1 = z0 + 7, z0 + h - 3
    def s(X, Y, Z):
        t = (Z - zs0) / (zs1 - zs0)
        bulge = 2.5 * np.sin(np.pi * np.clip(t, 0, 1)) * np.cos(np.pi * Y / (w * 1.1))
        return (np.abs(Y) < w / 2 * (0.85 + 0.15 * t)) & (Z >= zs0) & (Z < zs1) & (X >= x + 1.6 + bulge) & (X < x + 2.8 + bulge)
    v.put((x, x + 7, -w / 2 - 1, w / 2 + 1, zs0, zs1), s, sail)
    v.box(x - 0.7, x + 0.7, -w / 2 - 1, w / 2 + 1, zs1 - 0.5, zs1 + 1, TIMBER)
    if emblem:
        zc = (zs0 + zs1) / 2
        emblem(v, x + 3.2, zc)
    if crow:
        v.cyl(x, 0, 3.4, z0 + h - 2, z0 + h + 3, crow)
    return zs0, zs1


def jolly(color=INK_, bone=None):
    """A skull and crossbones painted on a sail (plane x = xs)."""
    def draw(v, xs, zc):
        v.put((xs - 1, xs + 1.2, -6, 6, zc - 6, zc + 6), lambda X, Y, Z: (np.abs(np.abs(Y) - np.abs(Z - zc + 1)) < 0.9) & (np.abs(Y) < 5.5), color)
        v.put((xs - 1, xs + 1.4, -4, 4, zc - 3, zc + 5), lambda X, Y, Z: (Y ** 2 + (Z - zc - 1.5) ** 2) < 11, color)
        if bone:
            v.put((xs - 1, xs + 1.6, -4, 4, zc - 3, zc + 5), lambda X, Y, Z: (((Y + 1.3) ** 2 + (Z - zc - 2) ** 2) < 1) | (((Y - 1.3) ** 2 + (Z - zc - 2) ** 2) < 1), bone)
    return draw


def straw_jolly(v, xs, zc):
    jolly()(v, xs, zc)
    v.put((xs - 1, xs + 1.6, -6, 6, zc + 3, zc + 8), lambda X, Y, Z: ((np.abs(Y) < 5.5) & (Z < zc + 4.5)) | ((np.abs(Y) < 3) & (Z >= zc + 4.5)), LION)
    v.box(xs - 1, xs + 1.7, -3, 3, zc + 4.5, zc + 5.5, CLOTH_R)


def cannons(v, L, Hh, width, n=3):
    for k in range(n):
        x = -L / 4 + k * (L / 2) / max(1, n - 1)
        for sgn in (-1, 1):
            y = sgn * (width(x) + 0.2)
            v.box(x - 1.2, x + 1.2, y - 0.6 if sgn > 0 else y - 0.1, y + 0.1 if sgn > 0 else y + 0.6, Hh * 0.55, Hh * 0.55 + 2.2, INK_)


def cabin(v, x0, x1, Wd, z0, h, m=PLASTER, roof=ROOF_R):
    v.box(x0, x1, -Wd / 2, Wd / 2, z0, z0 + h, m)
    v.box(x0 - 0.5, x1 + 0.5, -Wd / 2 - 0.5, Wd / 2 + 0.5, z0 + h, z0 + h + 1.5, roof)
    for y in (-Wd / 2, Wd / 2):
        v.box(x0 + 2, x0 + 4, y - 0.4, y + 0.4, z0 + 3, z0 + 6, GLASS)
        v.box(x1 - 4, x1 - 2, y - 0.4, y + 0.4, z0 + 3, z0 + 6, GLASS)


# ------------------------------------------------------------------ the ships
SHIPS = {}
def ship(key):
    def deco(f):
        SHIPS[key] = f
        return f
    return deco


R = 44  # every model lives in a square volume, so it can be turned by 90 degrees

def vol():
    return Vol(-R, R, -R, R, 0, 70)


@ship('luffy')
def sunny():
    v = vol(); L, Wd, Hh = 52, 20, 9
    w = hull(v, L, Wd, Hh, HULL_SUNNY, deck=LAWN, rail=PLASTER, stern_h=8)
    cabin(v, -L / 2 + 1, -L / 2 + 12, 13, Hh + 8, 8, PLASTER, ROOF_R)
    v.cyl(-L / 2 + 7, 0, 4, Hh + 17, Hh + 22, PLASTER)  # the round library hut
    v.cone(-L / 2 + 7, 0, 4.5, Hh + 22, Hh + 26, ROOF_R)
    mast(v, 6, Hh, 34, SAIL, 22, straw_jolly, crow=PLASTER)
    mast(v, -9, Hh + 8, 22, SAIL, 16)
    # the lion figurehead: a sun of a mane and a smiling face
    bx = L / 2 + 2
    def mane(X, Y, Z):
        a = np.arctan2(Z - Hh - 8, Y)
        r = 10.5 + 1.6 * np.cos(a * 12)
        return ((Y ** 2 + (Z - Hh - 8) ** 2) < r * r) & (np.abs(X - bx) < 2.4)
    v.put((bx - 4, bx + 4, -13, 13, Hh - 5, Hh + 21), mane, MANE)
    v.put((bx - 2, bx + 6, -8, 8, Hh, Hh + 16), lambda X, Y, Z: (((Y) ** 2 + (Z - Hh - 8) ** 2) < 6.6 ** 2) & (X > bx - 1) & (X < bx + 4), LION)
    v.box(bx + 3.6, bx + 4.2, -3.2, -1.6, Hh + 9, Hh + 11, INK_); v.box(bx + 3.6, bx + 4.2, 1.6, 3.2, Hh + 9, Hh + 11, INK_)
    v.box(bx + 3.6, bx + 4.2, -2.6, 2.6, Hh + 4, Hh + 5, INK_)
    cannons(v, L, Hh, w, 2)
    return v


@ship('shanks')
def red_force():
    v = vol(); L, Wd, Hh = 54, 19, 9
    w = hull(v, L, Wd, Hh, HULL_RED, rail=TIMBER, stern_h=9)
    cabin(v, -L / 2 + 1, -L / 2 + 12, 13, Hh + 9, 6, TIMBER, ROOF_R)
    mast(v, 8, Hh, 34, SAIL, 22, jolly(CLOTH_R))
    mast(v, -8, Hh, 28, SAIL, 18)
    bx = L / 2
    v.capsule((bx - 3, 0, Hh), (bx + 5, 0, Hh + 10), 2.4, CLOTH_G)  # a sea-dragon figurehead
    v.ell(bx + 6, 0, Hh + 11, 3.2, 2.2, 2.2, CLOTH_G)
    cannons(v, L, Hh, w, 3)
    return v


@ship('bigmom')
def queen_mama():
    v = vol(); L, Wd, Hh = 50, 22, 12
    w = hull(v, L, Wd, Hh, PINK, deck=FROST, rail=FROST, stern_h=6)
    v.box(-L / 2, L / 2, -Wd / 2, Wd / 2, Hh - 3, Hh - 1, 0) if False else None
    v.put((-L / 2, L / 2, -Wd / 2 - 1, Wd / 2 + 1, Hh - 4, Hh - 2), lambda X, Y, Z: (np.abs(Y) <= w(X) + 0.6) & (np.abs(Y) > w(X) - 1), FROST)
    mast(v, 6, Hh, 30, SAIL_PINK, 22, jolly(INK_))
    mast(v, -10, Hh + 6, 20, SAIL_PINK, 14)
    bx = L / 2
    v.ell(bx + 2, 0, Hh + 8, 5, 5, 6, PINK)  # a big round face with a pirate hat
    v.box(bx + 6.5, bx + 7, -2.4, -1.2, Hh + 9, Hh + 10.5, INK_); v.box(bx + 6.5, bx + 7, 1.2, 2.4, Hh + 9, Hh + 10.5, INK_)
    v.box(bx + 6.2, bx + 7, -2, 2, Hh + 5, Hh + 6, CLOTH_R)
    v.cyl(bx + 2, 0, 6, Hh + 13, Hh + 15, INK_)
    cannons(v, L, Hh, w, 2)
    return v


@ship('kaido')
def beasts():
    v = vol(); L, Wd, Hh = 56, 20, 10
    w = hull(v, L, Wd, Hh, PURPLE, rail=GOLD, stern_h=10)
    cabin(v, -L / 2 + 1, -L / 2 + 13, 14, Hh + 10, 7, PURPLE, ROOF_S)
    mast(v, 7, Hh, 34, SAIL_BLACK, 22, jolly(PLASTER))
    mast(v, -9, Hh, 26, SAIL_BLACK, 18)
    bx = L / 2  # a horned dragon head
    v.capsule((bx - 4, 0, Hh), (bx + 4, 0, Hh + 12), 2.8, DRAGON)
    v.ell(bx + 6, 0, Hh + 13, 4.2, 2.6, 2.6, DRAGON)
    for sgn in (-1, 1):
        v.capsule((bx + 4, sgn * 1.6, Hh + 15), (bx + 1, sgn * 3, Hh + 20), 0.8, BONE if 'BONE' in globals() else PLASTER)
    cannons(v, L, Hh, w, 3)
    return v


@ship('blackbeard')
def saber():
    v = vol(); L, Wd, Hh = 52, 18, 9
    w = hull(v, L, Wd, Hh, HULL_DARK, rail=TIMBER, stern_h=8)
    cabin(v, -L / 2 + 1, -L / 2 + 11, 12, Hh + 8, 6, HULL_DARK, ROOF_S)
    mast(v, 7, Hh, 34, SAIL_BLACK, 22, lambda v_, xs, zc: [jolly(PLASTER)(v_, xs, zc + dz) for dz in (-7, 0, 7)][0] if False else (jolly(PLASTER)(v_, xs, zc + 6), jolly(PLASTER)(v_, xs, zc - 7)))
    mast(v, -9, Hh, 26, SAIL_BLACK, 18)
    bx = L / 2
    for dz, dy in ((0, 0), (5, -3), (5, 3)):  # three skulls at the bow
        v.ell(bx + 1, dy, Hh + 3 + dz, 2.6, 2.6, 2.6, PLASTER)
    cannons(v, L, Hh, w, 3)
    return v


@ship('whitebeard')
def moby_dick():
    v = vol(); L, Wd, Hh = 60, 22, 11
    w = hull(v, L, Wd, Hh, WHALE, rail=PLASTER, stern_h=7)
    bx = L / 2 - 8  # the whale head bow
    v.ell(bx + 2, 0, Hh * 0.7, 12, Wd / 2, Hh * 0.9, WHALE)
    v.box(bx + 9, bx + 11, -4, -2.5, Hh + 1, Hh + 3, INK_); v.box(bx + 9, bx + 11, 2.5, 4, Hh + 1, Hh + 3, INK_)
    v.put((bx + 4, bx + 14, -Wd / 2, Wd / 2, 1, 3), lambda X, Y, Z: np.abs(Y) < 7 - (X - bx - 4) * 0.4, INK_)
    mast(v, 2, Hh, 34, SAIL, 24, lambda v_, xs, zc: (v_.box(xs - 1, xs + 1.4, -1, 1, zc - 7, zc + 7, INK_), v_.box(xs - 1, xs + 1.4, -6, 6, zc - 1, zc + 1, INK_), v_.put((xs - 1, xs + 1.6, -7, 7, zc + 2, zc + 6), lambda X, Y, Z: np.abs(Z - zc - 4 + np.abs(Y) * 0.35) < 0.9, PLASTER)))
    mast(v, -14, Hh + 7, 24, SAIL, 18)
    cannons(v, L, Hh, w, 3)
    return v


@ship('law')
def polar_tang():
    v = vol(); L, Wd, Hh = 52, 13, 11
    v.put((-L / 2, L / 2, -Wd / 2, Wd / 2, 0, Hh), lambda X, Y, Z: ((X / (L / 2)) ** 2 + (Y / (Wd / 2)) ** 2 + ((Z - 2) / (Hh - 2)) ** 2) <= 1, YELLOW_SUB)
    v.put((-L / 2, L / 2, -Wd / 2, Wd / 2, 0, Hh), lambda X, Y, Z: (np.abs(X - 12) < 1.2) & (((X / (L / 2)) ** 2 + (Y / (Wd / 2)) ** 2 + ((Z - 2) / (Hh - 2)) ** 2) <= 1.02), INK_)
    v.box(-6, 6, -4, 4, Hh - 1, Hh + 7, YELLOW_SUB)  # the conning tower
    v.box(-5, 5, -4.5, -4, Hh + 1, Hh + 6, INK_)
    v.put((-5, 5, 3.5, 4.6, Hh, Hh + 7), lambda X, Y, Z: ((X ** 2 + (Z - Hh - 3.5) ** 2) < 9) & ((X ** 2 + (Z - Hh - 3.5) ** 2) > 4) | ((np.abs(X) < 2.5) & (np.abs(Z - Hh - 2.6) < 0.5)), INK_)
    v.cyl(-2, 0, 0.6, Hh + 7, Hh + 13, METAL)
    for x in (-14, 0, 14):
        v.box(x - 1.5, x + 1.5, Wd / 2 - 1, Wd / 2 + 0.4, 5, 8, GLASS)
    return v


@ship('kid')
def victoria_punk():
    v = vol(); L, Wd, Hh = 54, 20, 10
    w = hull(v, L, Wd, Hh, HULL_PUNK, rail=METAL, stern_h=9)
    cabin(v, -L / 2 + 1, -L / 2 + 12, 14, Hh + 9, 6, METAL, ROOF_S)
    mast(v, 7, Hh, 32, SAIL_RED, 22, jolly(INK_))
    mast(v, -9, Hh, 24, SAIL_RED, 16)
    bx = L / 2  # a metal skull ram
    v.ell(bx + 1, 0, Hh + 2, 4, 4, 4, METAL)
    v.box(bx + 4, bx + 5, -2, -0.6, Hh + 2.5, Hh + 4, INK_); v.box(bx + 4, bx + 5, 0.6, 2, Hh + 2.5, Hh + 4, INK_)
    cannons(v, L, Hh, w, 3)
    return v


@ship('buggy')
def big_top():
    v = vol(); L, Wd, Hh = 50, 20, 10
    w = hull(v, L, Wd, Hh, CIRCUS_R, rail=CIRCUS_Y, stern_h=6)
    v.cone(-6, 0, 10, Hh, Hh + 16, CIRCUS_R, p=0.9)  # the circus tent
    v.cyl(-6, 0, 10, Hh, Hh + 4, CIRCUS_Y)
    mast(v, 10, Hh, 30, SAIL, 20, jolly(CLOTH_R))
    bx = L / 2  # the clown nose
    v.ell(bx + 2, 0, Hh + 4, 4, 4, 4, CLOTH_R)
    cannons(v, L, Hh, w, 2)
    return v


@ship('mihawk')
def coffin_boat():
    v = vol(); L, Wd, Hh = 26, 9, 4
    v.put((-L / 2, L / 2, -Wd / 2, Wd / 2, 0, Hh), lambda X, Y, Z: np.abs(Y) <= Wd / 2 * np.clip(1 - np.abs(X - 4) / (L / 2 + 6), 0.3, 1), COFFIN)
    v.box(-L / 2 + 3, -L / 2 + 5, -2, 2, Hh, Hh + 4, COFFIN)  # the seat
    v.cyl(L / 2 - 4, 0, 0.6, Hh, Hh + 6, GOLD)  # two candles, green flames
    v.ell(L / 2 - 4, 0, Hh + 7, 0.9, 0.9, 1.4, GREEN_FIRE)
    v.cyl(L / 2 - 4, 3, 0.6, Hh, Hh + 5, GOLD)
    v.ell(L / 2 - 4, 3, Hh + 6, 0.9, 0.9, 1.4, GREEN_FIRE)
    v.box(-2, 2, -0.6, 0.6, Hh, Hh + 2, GOLD)  # a cross on the lid
    return v


@ship('marine')
def marine_patrol():
    v = vol(); L, Wd, Hh = 46, 17, 9
    w = hull(v, L, Wd, Hh, MARINE_W, rail=MARINE_B, stern_h=6)
    v.put((-L / 2, L / 2, -Wd / 2 - 1, Wd / 2 + 1, 4, 6), lambda X, Y, Z: (np.abs(Y) <= w(X) + 0.5) & (np.abs(Y) > w(X) - 1), MARINE_B)
    mast(v, 4, Hh, 30, SAIL, 20, lambda v_, xs, zc: (v_.put((xs - 1, xs + 1.4, -7, 7, zc - 3, zc + 4), lambda X, Y, Z: np.abs(Z - zc - np.abs(Y) * 0.45) < 1.1, MARINE_B), v_.box(xs - 1, xs + 1.4, -1, 1, zc - 5, zc - 1, MARINE_B)))
    v.ell(L / 2, 0, Hh + 2, 3, 2.4, 2.4, MARINE_W)
    cannons(v, L, Hh, w, 2)
    return v


# ------------------------------------------------------------------ rendering
HEAD = {'walk_dr': 0, 'walk_dl': 1, 'walk_ul': 2, 'walk_ur': 3}


def turned(v, k):
    w = Vol(-R, R, -R, R, 0, 70)
    w.m = np.rot90(v.m, k, axes=(0, 1)).copy()
    return w


def render_ship(key):
    base = SHIPS[key]()
    out = {}
    for name, k in HEAD.items():
        r = trim(render(turned(base, k), PAL, S=S))
        out[name] = r
    return out


def night(im):
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    rgb = a[..., :3]
    lum = rgb @ np.array([0.3, 0.55, 0.15], np.float32)
    nc = rgb * np.array([0.20, 0.25, 0.46]) + lum[..., None] * np.array([0.05, 0.07, 0.16]) + np.array([6, 9, 26])
    a[..., :3] = np.clip(nc * 0.62 + rgb * np.array([0.42, 0.46, 0.62]) * 0.38, 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def frame_of(r, pad=10, dy=0, wake=0, smoke=None):
    """One sprite frame: the ship over its own soft shadow, a foam ring at the waterline, optional wake and smoke."""
    c = r['color']; sh = r['shadow']
    h, w = c.shape[:2]
    ax, ay = int(r['anchor'][0]), int(r['anchor'][1])
    W_, H_ = w + 2 * pad, h + 2 * pad
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = ax + pad, ay + pad
    d.ellipse([cx - w * 0.36, cy - 5, cx + w * 0.36, cy + 6], fill=(232, 246, 251, 150))
    if wake:
        for k in range(3):
            o = (k + 1) * 7 + wake * 3
            d.ellipse([cx - w * 0.42 - o, cy - 2 + k, cx - w * 0.42 - o + 8, cy + 3 + k], fill=(232, 246, 251, 170 - k * 45))
    s = Image.fromarray(sh); sa = np.array(s); sa[..., 3] = (sa[..., 3] * 0.55).astype(np.uint8)
    im.alpha_composite(Image.fromarray(sa), (pad, pad))
    im.alpha_composite(Image.fromarray(c), (pad, pad + dy))
    if smoke is not None:
        for (sx, sy, rr) in smoke:
            d2 = ImageDraw.Draw(im)
            d2.ellipse([cx + sx - rr, cy + sy - rr, cx + sx + rr, cy + sy + rr], fill=(236, 232, 224, 220), outline=(150, 140, 135, 255))
            if rr <= 4:
                d2.ellipse([cx + sx - 2, cy + sy - 2, cx + sx + 2, cy + sy + 2], fill=(255, 190, 80, 255))
    return im, (cx, cy)


def save_frame(im, path):
    big = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    big.save(path + '.png', optimize=True)
    night(big).save(path + '-n.png', optimize=True)


def build(key):
    t = time.time()
    rs = render_ship(key)
    d = os.path.join(OUT, key)
    if os.path.isdir(d): shutil.rmtree(d)
    os.makedirs(d)
    entry = {'anims': {}, 'speed': 38 if key != 'mihawk' else 30}
    base = rs['walk_dl']
    def write(an, frames, fps):
        os.makedirs(os.path.join(d, an), exist_ok=True)
        for i, (im, (ax, ay)) in enumerate(frames):
            save_frame(im, os.path.join(d, an, f'{i:02d}'))
        im, (ax, ay) = frames[0]
        entry['anims'][an] = {'w': im.width, 'h': im.height, 'ax': ax, 'ay': ay, 'fps': fps, 'n': len(frames)}
    st, (ax, ay) = frame_of(base)
    save_frame(st, os.path.join(d, 'stand'))
    entry['stand'] = {'w': st.width, 'h': st.height, 'ax': ax, 'ay': ay}
    write('idle', [frame_of(base, dy=0), frame_of(base, dy=1)], 2)
    write('rest', [frame_of(base, dy=0), frame_of(base, dy=1)], 1)
    puffs = [None, [(14, -18, 3)], [(18, -20, 6), (10, -14, 3)], [(24, -24, 8)]]
    write('work', [frame_of(base, dy=i % 2, smoke=p) for i, p in enumerate(puffs)], 6)
    for an in ('walk_dl', 'walk_dr', 'walk_ul', 'walk_ur'):
        write(an, [frame_of(rs[an], dy=0, wake=0), frame_of(rs[an], dy=1, wake=1)], 4)
    print(key, f'{time.time() - t:.1f}s', flush=True)
    return entry


def sheet(keys):
    ims = [Image.open(os.path.join(OUT, k, 'walk_dr', '00.png')).convert('RGBA') for k in keys]
    ims += [Image.open(os.path.join(OUT, keys[0], an, '00.png')).convert('RGBA') for an in ('walk_dl', 'walk_ul', 'walk_ur', 'work')]
    W_ = sum(i.width for i in ims) + 10 * len(ims); H_ = max(i.height for i in ims)
    out = Image.new('RGBA', (W_, H_), (42, 111, 174, 255)); x = 0
    for i in ims: out.alpha_composite(i, (x, H_ - i.height)); x += i.width + 10
    out.save(os.path.join(HERE, 'ships-sheet.png'))


if __name__ == '__main__':
    keys = sys.argv[1:] or list(SHIPS)
    idx_path = os.path.join(HERE, 'assets', 'ships.json')
    idx = json.load(open(idx_path)) if os.path.exists(idx_path) else {}
    for k in keys:
        idx[k] = build(k)
    json.dump(idx, open(idx_path, 'w'), indent=1)
    sheet(keys)
