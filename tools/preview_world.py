#!/usr/bin/env python3
"""A picture of the whole surface without the game: the formulas of
src/world/terrain.tc and plan.tc over a stand-in for DiamondFire's noise (same
range and spread, other values, so a seed here is not that seed there).

    python3 tools/preview_world.py [seed ...]      -> build/world-<seed>.png"""
import pathlib
import sys

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
WATER = 56


class World:
    def __init__(self, seed):
        self.seed = seed
        self.r = np.random.default_rng(seed)

    def one(self, x, z, size, salt):
        """One octave of simplex, 0..1."""
        g = np.random.default_rng((self.seed * 7919 + salt * 104729) % 2**32)
        perm = np.tile(g.permutation(256), 3)
        ang = g.uniform(0, 2 * np.pi, 256)
        gx, gz = np.cos(ang), np.sin(ang)
        x, z = np.asarray(x, float) / size * .8 + 50, np.asarray(z, float) / size * .8 + 50
        F, G = .5 * (3**.5 - 1), (3 - 3**.5) / 6
        s = (x + z) * F
        i, j = np.floor(x + s).astype(int), np.floor(z + s).astype(int)
        u = (i + j) * G
        x0, z0 = x - i + u, z - j + u
        i1 = (x0 > z0).astype(int)
        j1 = 1 - i1
        out = 0
        for a, b, dx, dz in ((0, 0, x0, z0), (i1, j1, x0 - i1 + G, z0 - j1 + G), (1, 1, x0 - 1 + 2 * G, z0 - 1 + 2 * G)):
            h = perm[(i + a) % 256 + perm[(j + b) % 256]]
            q = np.maximum(0, .5 - dx * dx - dz * dz)
            out = out + q**4 * (gx[h] * dx + gz[h] * dz)
        return np.clip(out * 70 * .47 + .53, .04, .97)

    def fbm(self, x, z, size, octaves, salt):
        s = t = 0
        g = 1.0
        for k in range(octaves):
            s = s + g * self.one(x, z, size / 2**k, salt + k * 13)
            t += g
            g *= .5
        return s / t


def smooth(t):
    c = np.clip(t, 0, 1)
    return c * c * (3 - 2 * c)


def dryness(w, x, z):
    return np.clip((w.fbm(x, z, 420, 2, 21) - .53) * 1.5 + .5, 0, 1)


def raw(w, x, z, craters=()):
    wx = x + (w.fbm(x, z, 130, 2, 1) - .5) * 70
    wz = z + (w.fbm(x, z, 130, 2, 2) - .5) * 70
    broad = w.fbm(wx, wz, 430, 2, 3)
    hill = w.fbm(wx, wz, 120, 4, 4)
    ridge = 1 - np.abs(2 * w.fbm(wx, wz, 230, 4, 5) - 1.06)
    mount = smooth((broad - .52) / .2)
    dry = dryness(w, x, z)
    h = 54 + broad * 12 + (hill - .5) * 26 + mount * ridge**3 * 82
    d = smooth((dry - .5) / .06) * (1 - smooth((dry - .6) / .05))
    wave = 1 - np.abs(np.sin(np.radians((wx * .8 + wz * .45) * 6 + hill * 170)))
    h = h * (1 - .55 * d) + (60 + wave * 11 * (.35 + hill)) * .55 * d
    m = smooth((dry - .6) / .05)
    up = np.clip((w.fbm(wx, wz, 150, 3, 6) - .44) * 210, 0, 54)
    step = np.floor(up / 11)
    part = up / 11 - step
    h = h * (1 - m) + (61 + step * 11 + 11 * smooth((part - .7) / .28) + part * 2 + (hill - .5) * 5) * m
    rv = np.abs(w.fbm(wx, wz, 520, 2, 9) - .53) * 100
    near = 1 - smooth((rv - 1.5) / 6.5)
    h = h * (1 - near) + np.minimum(h, 52 + rv * rv * .18) * near
    edge = np.minimum(np.minimum(x, z), np.minimum(1000 - x, 1000 - z)) + (hill - .5) * 70 + (ridge - .6) * 34
    rim = smooth(1 - edge / (64 + 46 * broad))
    h = h + rim * (30 + 74 * ridge * ridge + (hill - .5) * 40)
    for cx, cz, r in craters:
        e = np.hypot(x - cx, z - cz) / r + (hill - .5) * .35
        lip = 1 - (e - 1) / .6
        h = h + np.where(e < 1, (e * e - .62) * r * .42, np.where(e < 1.6, .38 * r * .42 * lip * lip, 0))
    return np.clip(h, 50, 205)


def main():
    for seed in [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4]:
        w = World(seed)
        z, x = np.mgrid[0:1001, 0:1001].astype(float)
        cr = [(w.r.uniform(140, 860), w.r.uniform(140, 860), w.r.uniform(16, 38)) for _ in range(7)]
        h = np.floor(raw(w, x, z, cr))
        dry, wet = dryness(w, x, z), w.fbm(x, z, 300, 2, 22)
        c = np.zeros((1001, 1001, 3))
        c[:] = (112, 150, 74)
        c[wet > .54] = (72, 104, 62)
        c[dry > .51] = (216, 202, 152)
        c[dry > .6] = (184, 98, 46)
        for cx, cz, r in cr:
            c[np.hypot(x - cx, z - cz) < 1.7 * r] = (92, 88, 90)
        c[h > 112] = (238, 242, 246)
        gx, gz = np.gradient(h, axis=1), np.gradient(h, axis=0)
        slope = np.maximum(np.abs(gx), np.abs(gz))
        rock = (slope > 1.4) & (h <= 112)
        c[rock] = c[rock] * .35 + np.array((120, 118, 116)) * .65
        shade = np.clip(1 - (gx * .5 + gz * .35) * .55, .45, 1.45)
        c = c * shade[..., None]
        wat = h < WATER
        c[wat] = np.array((52, 92, 150)) * (.6 + .4 * np.clip((h[wat] - 50) / 6, 0, 1))[:, None]
        out = ROOT / f"build/world-{seed}.png"
        out.parent.mkdir(exist_ok=True)
        Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(out)
        print(seed, "height", h.min(), np.percentile(h, [10, 50, 90]), h.max(), "water %.1f%%" % (wat.mean() * 100), "dry %.0f%% sand %.0f%% wood %.0f%%" % ((dry > .6).mean() * 100, ((dry > .51) & (dry <= .6)).mean() * 100, ((wet > .54) & (dry < .51)).mean() * 100), "steep %.0f%%" % ((slope > 1.4).mean() * 100))


if __name__ == "__main__":
    main()
