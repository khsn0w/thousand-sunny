"""Thousand Sunny: what the crews meet at sea, written in the creature format activite.js reads
(art/creatures/<name>/<pose>.png faces left, <pose>-g.png faces right, -n = night; creatures-data.js).

  seaking, warship, kraken   foes (poses pret, attaque, touche); amiral   the boss
  bouee                      the training buoy (pret, touche, abattu)
  mouette                    gulls circling scouts (vol0..vol3, perche, croasse)
  newscoo                    the News Coo flying off on a push (vol0, vol1, perche)

  ../.venv/bin/python foes.py
"""
import json, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
from engine import Vol
from gi import render, trim
import engine
from kit3d import *
from tex import M, PAL, t_noise, t_cloth, t_plank
import ships as SH

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..', 'mods', 'thousand-sunny')
OUT = os.path.join(MOD, 'art', 'creatures')

SERPENT = M(110, '#3f9a6a', t_noise, params={'amp': 0.8, 'sc': 2}, hs=24, light=1.3)
BELLY = M(111, '#e6d28a', t_noise, params={'amp': 0.5}, hs=16)
TEETH = M(112, '#f6f2e6', t_noise, params={'amp': 0.2}, hs=8)
KRAKEN = M(113, '#b04a7a', t_noise, params={'amp': 0.8, 'sc': 2}, hs=24, light=1.25)
BUOY_R = M(114, '#d8322a', t_noise, params={'amp': 0.3}, hs=18)
BUOY_W = M(115, '#f4f0e6', t_noise, params={'amp': 0.2}, hs=10)
COAT = M(116, '#f4f2ea', t_cloth, light=1.05, hs=10)


def vol(r=40, h=60):
    engine.VS_DEFAULT[0] = 1 / 1.2
    return Vol(-r, r, -r, r, 0, h)


def seaking(open_mouth=False):
    """A sea king: a long neck rising out of the water, a big head turned to the viewer, fins, a jaw full of teeth."""
    v = vol()
    v.capsule((8, -10, 0), (4, -8, 6), 6, SERPENT)  # a coil behind
    v.capsule((0, 0, 0), (0, 2, 26), 7, SERPENT)
    v.capsule((0, 5, 2), (0, 7, 24), 3, BELLY)
    hz = 32
    v.ell(0, 4, hz, 9, 11, 8, SERPENT)  # head, snout towards +y (the viewer's left)
    v.ell(0, 12, hz - 2, 6, 6, 4.5, SERPENT)
    if open_mouth:
        v.put((-7, 7, 6, 20, hz - 6, hz - 1), lambda X, Y, Z: (Y > 8) & (np.abs(X) < 5.5) & (Z > hz - 5.5) & (Z < hz - 2), 0)
        v.ell(0, 12, hz - 7, 5.5, 6, 2.5, SERPENT)  # lower jaw dropped
        for x in (-4, -1.5, 1, 3.5):
            v.box(x, x + 1.2, 15, 17, hz - 4, hz - 2, TEETH)
    else:
        v.box(-4, 4, 17, 18.2, hz - 3.5, hz - 2.8, SH.INK_)
    for sgn in (-1, 1):
        v.ell(sgn * 5, 9, hz + 3, 2.2, 2.2, 2.2, TEETH)  # eyes
        v.box(sgn * 5 - 0.8, sgn * 5 + 0.8, 10.6, 11.4, hz + 2.4, hz + 4, SH.INK_)
        v.capsule((sgn * 8, 0, hz + 2), (sgn * 15, -4, hz + 10), 1.6, BELLY)  # head fins
    for k in range(5):
        v.box(-0.8, 0.8, -6 + k * 2.5, -5 + k * 2.5, hz + 6 - k * 0.5, hz + 11 - k, BELLY)  # crest
    return v


def kraken():
    v = vol()
    v.ell(4, 0, 4, 9, 9, 8, KRAKEN)
    v.box(-5, -4, -4, -2, 6, 9, SH.INK_); v.box(-5, -4, 2, 4, 6, 9, SH.INK_)
    for k in range(6):
        a = k * np.pi / 3
        x0, y0 = 4 + np.cos(a) * 8, np.sin(a) * 8
        v.capsule((x0, y0, 0), (x0 + np.cos(a) * 6 - 6, y0 + np.sin(a) * 6, 14 + (k % 3) * 6), 2.2, KRAKEN)
        v.capsule((x0 + np.cos(a) * 6 - 6, y0 + np.sin(a) * 6, 14 + (k % 3) * 6), (x0 - 10, y0 + np.sin(a) * 3, 22 + (k % 2) * 4), 1.5, KRAKEN)
    return v


def warship(big=False):
    v = SH.marine_patrol()
    if big:
        v2 = Vol(-SH.R, SH.R, -SH.R, SH.R, 0, 70)
        v2.m = v.m.copy()
        v = v2
        v.cyl(-8, 0, 1.3, 9, 46, TIMBER)
        v.box(-7, 5, -0.7, 0.7, 40, 46, COAT)  # the admiral's coat flying from the mast
        v.box(-6, 4, -0.8, 0.8, 42, 44, SH.MARINE_B)
    return v


def buoy():
    v = vol(16, 30)
    v.cyl(0, 0, 5, 0, 4, BUOY_R); v.cyl(0, 0, 4, 4, 8, BUOY_W); v.cyl(0, 0, 3, 8, 12, BUOY_R)
    v.cyl(0, 0, 0.5, 12, 20, METAL)
    v.put((-0.6, 0.6, -5, 5, 16, 26), lambda X, Y, Z: (Y ** 2 + (Z - 21) ** 2) < 20, BUOY_W)
    v.put((-0.8, 0.8, -5, 5, 16, 26), lambda X, Y, Z: ((Y ** 2 + (Z - 21) ** 2) < 9) & ((Y ** 2 + (Z - 21) ** 2) > 4), BUOY_R)
    return v


def rendered(v, k=1):
    """Render facing left (iso: bow towards -x turned to screen-left = the walk_dl heading)."""
    w = Vol(v.o[0], v.hi[0], v.o[1], v.hi[1], v.o[2], v.hi[2]); w.m = np.rot90(v.m, k, axes=(0, 1)).copy() if v.m.shape[0] == v.m.shape[1] else v.m
    r = trim(render(w, PAL, S=1.0))
    c = Image.fromarray(r['color']); s = Image.fromarray(r['shadow'])
    sa = np.array(s); sa[..., 3] = (sa[..., 3] * 0.5).astype(np.uint8)
    im = Image.new('RGBA', c.size); im.alpha_composite(Image.fromarray(sa)); im.alpha_composite(c)
    return im, (int(r['anchor'][0]), int(r['anchor'][1]))


def pad(im, a, p=12):
    out = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p))
    out.alpha_composite(im, (p, p))
    return out, (a[0] + p, a[1] + p)


def flash(im):
    a = np.array(im).astype(np.float32)
    a[..., :3] = a[..., :3] * 0.4 + 255 * 0.6
    return Image.fromarray(a.astype(np.uint8))


def smoke(im, a, dx):
    out = im.copy(); d = ImageDraw.Draw(out)
    for (sx, sy, r) in ((dx, -14, 5), (dx - 6, -18, 4)):
        d.ellipse([a[0] + sx - r, a[1] + sy - r, a[0] + sx + r, a[1] + sy + r], fill=(236, 232, 224, 230), outline=(150, 140, 135, 255))
    d.ellipse([a[0] + dx - 2, a[1] - 16, a[0] + dx + 2, a[1] - 12], fill=(255, 190, 80, 255))
    return out


def night(im):
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    rgb = a[..., :3]
    lum = rgb @ np.array([0.3, 0.55, 0.15], np.float32)
    nc = rgb * np.array([0.20, 0.25, 0.46]) + lum[..., None] * np.array([0.05, 0.07, 0.16]) + np.array([6, 9, 26])
    a[..., :3] = np.clip(nc * 0.62 + rgb * np.array([0.42, 0.46, 0.62]) * 0.38, 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


DATA = {}


def write(name, poses):
    d = os.path.join(OUT, name)
    if os.path.isdir(d): shutil.rmtree(d)
    os.makedirs(d)
    DATA[name] = {}
    for pose, (im, (ax, ay)) in poses.items():
        big = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        g = big.transpose(Image.FLIP_LEFT_RIGHT)
        big.save(f'{d}/{pose}.png', optimize=True); night(big).save(f'{d}/{pose}-n.png', optimize=True)
        g.save(f'{d}/{pose}-g.png', optimize=True); night(g).save(f'{d}/{pose}-g-n.png', optimize=True)
        DATA[name][pose] = {'w': im.width, 'h': im.height, 'ax': ax, 'ay': ay}


def foe(name, v_ready, v_attack=None, fire=False, k=1):
    im, a = pad(*rendered(v_ready, k))
    if v_attack is not None:
        at, aa = pad(*rendered(v_attack, k))
    else:
        at, aa = im, a
    if fire:
        at = smoke(at, aa, -int(at.width * 0.18))
    write(name, {'pret': (im, a), 'attaque': (at, aa), 'touche': (flash(im), a)})


# ------------------------------------------------------------------ 2D birds (logical px)
def bird(wing, body='#f6f6f2', wingc='#b8c0cc', beak='#f2b23a', hat=None, bag=None, perch=False, cry=False):
    im = Image.new('RGBA', (22, 18)); d = ImageDraw.Draw(im)
    ink = (40, 40, 50, 255)
    d.ellipse([6, 8, 15, 13], fill=body); d.ellipse([3, 6, 8, 11], fill=body)
    d.polygon([(3, 8), (0, 9), (3, 10)] if not cry else [(3, 7), (0, 7), (3, 9), (0, 11), (3, 10)], fill=beak)
    d.point([(5, 8)], fill=ink)
    d.polygon([(15, 9), (20, 8), (17, 12)], fill=wingc)
    if perch:
        d.line([(9, 13), (9, 16)], fill=beak); d.line([(12, 13), (12, 16)], fill=beak)
        d.polygon([(7, 10), (14, 9), (13, 12)], fill=wingc)
    elif wing == 0:
        d.polygon([(8, 9), (12, 1), (15, 9)], fill=wingc)
    elif wing == 1:
        d.polygon([(7, 10), (17, 5), (15, 10)], fill=wingc)
    elif wing == 2:
        d.polygon([(8, 10), (13, 16), (15, 10)], fill=wingc)
    else:
        d.polygon([(7, 10), (17, 13), (15, 10)], fill=wingc)
    if hat:
        d.rectangle([3, 4, 8, 6], fill=hat); d.rectangle([2, 6, 9, 7], fill=hat)
    if bag:
        d.rectangle([9, 12, 13, 15], fill=bag); d.line([(8, 9), (12, 12)], fill=bag)
    a = np.array(im); m = a[..., 3] > 0
    from scipy import ndimage
    ring = ndimage.binary_dilation(m) & ~m; a[ring] = (40, 40, 50, 255)
    return Image.fromarray(a), (11, 16)


def merchant():
    v = Vol(-SH.R, SH.R, -SH.R, SH.R, 0, 70)
    w = SH.hull(v, 30, 12, 6, SH.HULL_SUNNY, rail=TIMBER)
    SH.mast(v, 0, 6, 22, M(117, '#efe2c8', t_cloth, params={'stripe': 16, 'sw': 4}, light=1.08), 14)
    v.box(-12, -6, -3, 3, 6, 10, PLANK)  # crates of goods
    return v


def whale():
    v = vol(40, 30)
    v.ell(0, 0, 0, 22, 9, 7, M(118, '#4a6a8a', t_noise, params={'amp': 0.4}, hs=18, cool=220))
    v.ell(14, 0, 1, 8, 7.5, 5, M(119, '#d8dee6', t_noise, params={'amp': 0.3}, hs=10))
    v.box(12, 13, 4, 5.5, 3, 4.5, SH.INK_)
    v.capsule((-20, 0, 2), (-28, 0, 8), 2, M(118, '#4a6a8a', t_noise, params={'amp': 0.4}, hs=18, cool=220))
    v.ell(-28, 0, 9, 2, 6, 1.4, M(118, '#4a6a8a', t_noise, params={'amp': 0.4}, hs=18, cool=220))
    return v


def spout(im, a):
    out = im.copy(); d = ImageDraw.Draw(out)
    x, y = a[0] + 6, a[1] - 16
    for (dx, dy, r) in ((0, 0, 3), (-4, -6, 3), (4, -6, 3), (-7, -10, 2), (7, -10, 2), (0, -9, 3)):
        d.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=(220, 240, 252, 230))
    return out


def fish():
    im = Image.new('RGBA', (16, 12)); d = ImageDraw.Draw(im)
    d.ellipse([3, 3, 12, 8], fill=(255, 196, 64, 255)); d.polygon([(11, 5), (15, 2), (15, 9)], fill=(240, 138, 36, 255))
    d.point([(5, 5)], fill=(30, 30, 40, 255))
    a = np.array(im); m = a[..., 3] > 0
    from scipy import ndimage
    ring = ndimage.binary_dilation(m) & ~m; a[ring] = (40, 40, 50, 255)
    return Image.fromarray(a).rotate(25, resample=Image.NEAREST, expand=True), (9, 10)


def moving(v, k=1):
    im, a = pad(*rendered(v, k), p=4)
    step = Image.new('RGBA', im.size); step.alpha_composite(im, (0, 1))
    return {'debout': (im, a), 'pas': (step, a)}


def main():
    for f in os.listdir(OUT):
        shutil.rmtree(os.path.join(OUT, f))
    foe('seaking', seaking(False), seaking(True), k=0)  # rendered unturned: the snout (+y) faces screen-left
    foe('kraken', kraken(), k=0)
    foe('warship', warship(), fire=True)
    foe('amiral', warship(True), fire=True)
    b, ba = pad(*rendered(buoy()), p=6)
    write('bouee', {'pret': (b, ba), 'touche': (flash(b), ba), 'abattu': (b.rotate(-70, expand=False, resample=Image.NEAREST), ba)})
    write('mouette', {**{f'vol{k}': bird(k) for k in range(4)}, 'perche': bird(0, perch=True), 'croasse': bird(0, perch=True, cry=True)})
    write('newscoo', {'vol0': bird(0, hat=(46, 95, 168, 255), bag=(140, 96, 52, 255)), 'vol1': bird(2, hat=(46, 95, 168, 255), bag=(140, 96, 52, 255)),
                      'perche': bird(0, hat=(46, 95, 168, 255), bag=(140, 96, 52, 255), perch=True)})
    write('marchand', moving(merchant()))
    write('garde', moving(SH.marine_patrol()))
    wh, wa = pad(*rendered(whale(), 0))
    write('baleine', {'broute': (wh, wa), 'alerte': (spout(wh, wa), wa)})
    write('poisson', {'saut': fish()})
    write('moineau', {'vol0': bird(0), 'vol1': bird(2)})
    with open(os.path.join(MOD, 'creatures-data.js'), 'w') as f:
        f.write('// Generated by tools/village-art/foes.py: creature sprites in art/creatures/ (logical px, feet anchor).\n')
        f.write('// Files: <pose>.png faces left, <pose>-g.png faces right, -n = night.\n')
        f.write('export const CREATURES = ' + json.dumps(DATA) + ';\n')
    print('ok', list(DATA))


if __name__ == '__main__':
    main()
