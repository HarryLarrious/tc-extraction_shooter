#!/usr/bin/env python3
"""The machines: models for every moving part, and their measurements for the
plot (src/generated/robots.tc).

    python3 tools/gen_robots.py    -> pack models, tables, build/robots.png

A part turns about the model's middle (8, 8, 8). Heads and hulls face -z... the
plot's matrices look down +z, so they are built facing +z. Legs are built
standing on their pivot, one block long along +y: the plot stretches a thigh or
shin to its length and points it with the leg's own solution."""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from modelkit import LL, ROOT, Model, bake, elements, quads, save_model, write
from render import draw


def chain(m, mat, y, z, links, x=8, pair=0):
    """Plates end to end in the plane of the machine's length: (degrees from
    upright, + forwards; length; half width; half depth). Returns the far end."""
    for deg, ln, half, deep in links:
        for s in ((-1, 1) if pair else (0,)):
            cx = x + s * pair
            m.box(mat, cx - half, cx + half, y, y + ln, z - deep, z + deep, ("x", deg, (cx, y, z)))
        y, z = y + ln * np.cos(np.radians(deg)), z + ln * np.sin(np.radians(deg))
    return y, z


def ring(m, mat, cy, cz, r, deep, thick, n=12, skip=(), cx=8, axis="z", wide=1.04):
    """Segments round a centre, facing along z (a halo) or y (a duct)."""
    w = r * np.tan(np.pi / n) * wide
    for i in range(n):
        if i in skip:
            continue
        a = 360 / n * i
        if axis == "z":
            m.box(mat, cx - w, cx + w, cy + r - thick, cy + r, cz - deep, cz + deep, ("z", a, (cx, cy, cz)))
        else:
            m.box(mat, cx - w, cx + w, cy - deep, cy + deep, cz + r - thick, cz + r, ("y", a, (cx, cy, cz)))
    return m


def skitter_hull():
    """An arrowhead with a scorpion's tail."""
    m = Model(4)
    m.mid("carbon", 1.7, 6.6, 8.6, -2, 16).mid("ember", .5, 8.55, 8.8, -1, 15)
    m.pair("armour", .7, 4.4, 8.3, 9.3, 1, 18.6, ("y", 13, (2.4, 8.8, 18)))
    m.pair("armour", 1.0, 3.8, 9.2, 10.1, -3, 11, ("y", 19, (2, 9.6, 11)))
    m.pair("carbon", 3.2, 6.2, 7.3, 8.5, 2, 13, ("z", -20, (3.2, 8, 7))).pair("ember", 3.3, 6.0, 8.45, 8.6, 6.4, 6.9, ("z", -20, (3.2, 8, 7)))
    m.mid("armour", 1.5, 9.6, 10.9, -4, 13, ("x", 7, (8, 10, 13))).mid("shell", .55, 10.8, 11.2, -3, 12.4, ("x", 7, (8, 10, 13)))
    m.mid("carbon", 2.5, 6.4, 8.4, 15, 18.2).mid("armour", 2.9, 8.9, 9.7, 14.2, 19.8, ("x", 13, (8, 9, 15)))
    m.pair("bright", .9, 1.5, 6.0, 7.0, 16.4, 23.4, ("y", -9, (1.2, 6.5, 16.4))).pair("carbon", 1.4, 2.4, 5.8, 7.4, 13, 18)
    y, z = chain(m, "carbon", 8.6, -1, [(-72, 5, 1.0, .9), (-46, 5, .9, .8), (-14, 5, .8, .7), (22, 5, .7, .62), (58, 4.6, .6, .54)])
    chain(m, "armour", 9.6, -1.4, [(-72, 4.4, 1.35, .3), (-46, 4.6, 1.2, .3), (-14, 4.8, 1.05, .3), (22, 4.8, .9, .3)])
    chain(m, "bright", y, z, [(84, 5.4, .16, .22)], pair=.62)
    m.mid("ember", .42, y - .4, y + .4, z - .2, z + 1.2)
    return m


def howler_hull():
    """A thin body under a broken halo: the ring is what it screams with."""
    m = Model(4)
    m.mid("carbon", 1.9, 6.4, 9, -4, 15).mid("ember", .5, 6.2, 6.5, -2, 13)
    m.pair("armour", 1.2, 3.9, 7.8, 8.9, -3, 16.5, ("y", 9, (2, 8, 16))).mid("armour", 2.0, 8.9, 10.2, 2, 17, ("x", 12, (8, 9, 6)))
    m.pair("carbon", 3.4, 4.6, 6.4, 8, 1, 11, ("z", -26, (3.4, 7.4, 6))).mid("armour", 2.7, 7.4, 8.4, 15, 19.4, ("x", 24, (8, 8, 15)))
    for i in range(5):                   # ribs of a throat
        m.mid("armour" if i % 2 else "carbon", 2.5 - i * .18, 9.4 + i * .95, 10.0 + i * .95, 3.8 - i * .1, 7.8 - i * .1)
    ring(m, "carbon", 20.5, 5.4, 9.2, .9, 1.7, 14, (6, 7, 11))
    ring(m, "armour", 20.5, 5.7, 9.9, .55, .8, 14, (6, 7, 10, 11))
    ring(m, "ember", 20.5, 5.4, 7.55, .3, .3, 14, (6, 7, 11))
    ring(m, "shell", 20.5, 4.9, 6.0, .4, .7, 10, (2, 5))
    for a in (40, 160, 200, 320):
        m.box("carbon", 7.65, 8.35, 23, 28.4, 5, 5.7, ("z", a, (8, 20.5, 5.4)))
    m.tube("carbon", 3.0, 20.5, 3.6, 6.2).tube("alarm", 1.9, 20.5, 6.2, 6.7).tube("dark", .8, 20.5, 6.7, 6.9)
    m.mid("carbon", .8, 13.5, 18.4, 4.4, 6.4)
    chain(m, "bright", 8.4, -3, [(-76, 7, .2, .4), (-60, 5, .15, .28)], pair=1.5)
    return m


def eye(mat, w=2.2, h=.34):
    """A slit, with one brighter spot that looks at you."""
    m = Model(6)
    m.mid("dark", w + .35, 8 - h - .3, 8 + h + .3, 7.4, 8.2).mid(mat, w, 8 - h, 8 + h, 8.2, 8.4)
    return m.mid("glow" if mat == "ember" else "alarm", h * 1.5, 8 - h * 1.5, 8 + h * 1.5, 8.3, 8.62)


def femur(heavy=False):
    m = Model(4 if not heavy else 3)
    h = 1.55 if heavy else .92
    m.pair("carbon", h * .3, h * .85, 7.4, 24.2, 8 - h * .5, 8 + h * .3).mid("bright", h * .24, 9, 23, 8 - h * .3, 8 + h * .1)
    m.mid("armour", h * 1.15, 9.4, 19, 8 + h * .35, 8 + h * .95, ("x", 3, (8, 9, 8))).mid("armour", h * .85, 15.4, 27.2, 8 + h * .9, 8 + h * 1.45, ("x", 4, (8, 16, 8)))
    m.mid("ember", h * .5, 12.4, 14.8, 8 + h * .9, 8 + h * 1.08).pair("armour", h * .9, h * 1.2, 10, 21, 8 - h * .55, 8 + h * .5)
    return m.rod("carbon", h * .95, 8 - h * 1.2, 8 + h * 1.2, 8, 8, "x").rod("bright", h * .5, 8 - h * 1.3, 8 + h * 1.3, 24, 8, "x")


def tibia(heavy=False):
    m = Model(4 if not heavy else 3)
    h = 1.45 if heavy else .8
    # the spike over the knee, then a shin that thins to a point
    chain(m, "armour", 11, 8 + h * .5, [(172, 6.5 if heavy else 8, h * .6, h * .32)])
    y, z = chain(m, "armour", 5.4 if heavy else 4, 8 + h * .85, [(168, 1.9, h * .32, h * .22)])
    chain(m, "bright", y + .3, z, [(168, 1.7, h * .13, h * .13)])
    m.mid("carbon", h * .7, 7.6, 15, 8 - h * .55, 8 + h * .5).mid("armour", h * .92, 9, 15.6, 8 + h * .3, 8 + h * .8).mid("carbon", h * .5, 14.6, 20, 8 - h * .4, 8 + h * .35)
    m.pair("armour", h * .55, h * .85, 9.6, 17.4, 8 - h * .7, 8 + h * .35).mid("ember", h * .2, 15.4, 18.6, 8 + h * .34, 8 + h * .46)
    if heavy:
        m.mid("armour", h * .72, 19.6, 22.4, 8 - h * .6, 8 + h * .7)
        for a in (-40, 0, 40):           # three claws and a spur, each thinning to its tip
            m.box("carbon", 8 - h * .26, 8 + h * .26, 22.0, 23.2, 8, 8 + h * 1.25, ("y", a, (8, 23, 8)))
            m.box("bright", 8 - h * .19, 8 + h * .19, 22.9, 23.7, 8 + h * .8, 8 + h * 1.9, ("y", a, (8, 23, 8)))
            m.box("bright", 8 - h * .1, 8 + h * .1, 23.4, 24.02, 8 + h * 1.6, 8 + h * 2.4, ("y", a, (8, 23, 8)))
        return m.mid("bright", h * .16, 23.0, 24.02, 8 - h * 1.5, 8 - h * .3)
    return m.mid("bright", h * .3, 18.6, 22.6, 8 - h * .22, 8 + h * .4).mid("bright", h * .14, 21.6, 24.2, 8 - h * .1, 8 + h * .24)


def warden_hull():
    """A hunched back of overlapping scales over a lit spine; high shoulders, no head of its own."""
    m = Model(3)
    m.mid("carbon", 4.6, 4.4, 9.4, -8, 19).mid("ember", 1.0, 9.3, 10.6, -7, 17).pair("carbon", 1.8, 3.2, 9, 12.6, -5, 17)
    for i in range(6):                   # scales, each lifting over the next
        z, half = 15.5 - i * 5.0, 8.2 - i * .85
        y = 14.6 - i * i * .20
        m.mid("armour", half, y, y + 1.3, z - 3.4, z + 4.4, ("x", 17, (8, y, z + 4))).mid("carbon", half * .82, y - 1.0, y + .1, z - 2.4, z + 3.4, ("x", 17, (8, y, z + 4)))
        m.mid("shell", .7, y + 1.25, y + 1.6, z - 3.2, z + 2.8, ("x", 17, (8, y, z + 4)))
    for i in range(5):                   # ribs
        m.pair("armour", 4.4, 5.6, 4.2, 12.6 - i * .5, 11.6 - i * 4.6, 13.2 - i * 4.6, ("z", 14, (5, 12, 0)))
        m.pair("ember", 4.5, 4.75, 5.4, 11 - i * .5, 9.4 - i * 4.6, 10.3 - i * 4.6)
    m.pair("armour", 7.6, 9.6, 5.6, 18.4, 9.6, 20.6, ("z", 17, (8, 14, 15))).pair("armour", 9.2, 10.6, 8.4, 19.8, 11.4, 18.6, ("z", 17, (8, 14, 15))).pair("ember", 9.5, 10.72, 11, 12, 13, 17.4, ("z", 17, (8, 14, 15)))
    m.pair("armour", 6.0, 7.6, 5, 13.4, -9, -.4, ("z", 12, (6.4, 11, -4)))
    chain(m, "armour", 12.6, -5, [(-58, 6, .5, 1.1), (-42, 5, .36, .8), (-26, 3.4, .24, .5)], pair=3.0)
    chain(m, "carbon", 9.4, -7, [(-76, 5, 1.2, .8), (-62, 3.4, .8, .6)])
    m.pair("carbon", 6.4, 9.6, 6.4, 9.6, 12.2, 17.8).pair("carbon", 6, 9.6, 6.4, 9.6, -7.6, -2)
    return m


def core(r=2.6):
    m = Model(4)
    m.tube("carbon", r * 1.3, 8, 7.2, 9.6).tube("ember", r * .92, 8, 6.6, 7.22).tube("glow", r * .42, 8, 6.3, 6.7)
    for a in (0, 60, 120):
        m.box("armour", 8 - r * 1.35, 8 + r * 1.35, 8 - r * .13, 8 + r * .13, 6.1, 6.6, ("z", a, (8, 8, 6.4)))
    return m


def rail_gun(m, x, y, z0, z1, k=1.0):
    """Two long bars with light held between them."""
    m.pair("carbon", x - 1.5 * k, x + 1.5 * k, y - 2.0 * k, y + 2.0 * k, z0 - 5 * k, z0 + 3 * k).pair("armour", x - 1.8 * k, x + 1.8 * k, y + .9 * k, y + 2.4 * k, z0 - 4 * k, z0 + 5.5 * k)
    m.pair("armour", x - .75 * k, x + .75 * k, y + .55 * k, y + 1.5 * k, z0, z1).pair("carbon", x - .75 * k, x + .75 * k, y - 1.5 * k, y - .55 * k, z0, z1 - 1.6 * k)
    m.pair("ember", x - .22 * k, x + .22 * k, y - .4 * k, y + .4 * k, z0 + 2 * k, z1 - 1 * k)
    for i in range(3):
        z = z0 + (z1 - z0) * (.35 + i * .22)
        m.pair("bright", x - .95 * k, x + .95 * k, y - 1.65 * k, y + 1.65 * k, z, z + .6 * k)
    return m


def warden_turret():
    """The head: a visored wedge with horns laid back, a rail gun at each cheek."""
    m = Model(4)
    m.mid("carbon", 3.2, 5.8, 9.4, 1, 14).mid("armour", 3.7, 9.4, 10.8, 1.5, 17.5, ("x", 15, (8, 10, 8))).mid("armour", 2.6, 10.7, 11.7, -1.5, 11, ("x", 11, (8, 11, 6))).mid("shell", .6, 11.6, 12, -1, 10.6, ("x", 11, (8, 11, 6)))
    m.pair("armour", 3.0, 4.2, 5.2, 9.8, 4, 17, ("y", 11, (3.6, 8, 16))).pair("carbon", 1.4, 2.6, 4.2, 6.2, 9, 18.6, ("y", -5, (2, 5, 9))).pair("bright", 1.5, 2.0, 3.8, 4.6, 14, 20, ("y", -7, (1.7, 4, 14)))
    m.mid("ember", 1.3, 5.5, 5.9, 3, 13)
    chain(m, "armour", 10.2, 5, [(-70, 7, .6, .9), (-58, 6, .42, .65), (-44, 4.4, .26, .4)], pair=3.5)
    return rail_gun(m, 6.6, 7.0, 6, 27)


def drone_hull():
    """A blade with a fan in each wing."""
    m = Model(4)
    m.mid("carbon", 1.8, 7, 9, -1, 16).mid("armour", 1.6, 9.0, 10.1, -2, 13, ("x", 8, (8, 9, 12))).mid("shell", .4, 10.0, 10.35, -1, 12, ("x", 8, (8, 9, 12)))
    m.pair("armour", .4, 2.7, 8.2, 9.2, 5, 19.4, ("y", 9, (1.4, 8.6, 19))).mid("carbon", 1.2, 6.2, 7.2, 4, 14).mid("ember", .35, 6.0, 6.25, 4, 13)
    for i, (x0, x1, z0, z1) in enumerate(((2, 5, 5, 14.6), (17, 21, 3.4, 9), (20.5, 23.6, 1.6, 6))):
        m.pair("armour", x0, x1, 8.2, 8.9, z0, z1, ("z", 5 if i == 0 else -9, (x0, 8.5, 8)))
    for s in (-1, 1):
        ring(m, "carbon", 8.6, 8, 6.4, .95, .9, 12, cx=8 + s * 11)
        ring(m, "armour", 8.9, 8, 7.0, .5, .7, 12, (3, 9), cx=8 + s * 11, axis="y")
        ring(m, "ember", 8.0, 8, 5.7, .12, .25, 12, cx=8 + s * 11, axis="y")
        m.box("carbon", 8 + s * 11 - .4, 8 + s * 11 + .4, 7.6, 8.0, 2, 14)
    m.b = [b for b in m.b if not (b["turn"] and b["turn"][0] == "z" and b["mat"] == "carbon")]
    for s in (-1, 1):
        ring(m, "carbon", 8.6, 8, 6.4, .95, .9, 12, cx=8 + s * 11, axis="y")
    chain(m, "armour", 9, 0, [(-58, 7, .25, 1.3), (-44, 4, .18, .8)], pair=1.7)
    m.pair("armour", .5, 1.5, 7.6, 8.6, -9, 0, ("y", -8, (1, 8, 0)))
    return m


def rotor():
    m = Model(4)
    m.mid("carbon", .9, 7.6, 8.8, 7.1, 8.9)
    for a in range(0, 180, 45):
        m.box("rubber", 2.7, 13.3, 8.1, 8.28, 7.5, 8.5, ("y", a, (8, 8, 8)))
    return m


def drone_gun():
    m = Model(5)
    m.mid("carbon", 1.0, 6.6, 8.4, 5, 11).mid("armour", 1.2, 8.0, 8.9, 5.4, 12)
    return m.mid("armour", .34, 7.7, 8.1, 11, 19).mid("carbon", .34, 6.7, 7.1, 11, 18).mid("ember", .12, 7.15, 7.65, 11.6, 17.6)


def bastion_hull():
    """The skirts of a cathedral: a low dark body, a plate raked over every leg."""
    m = Model(2)
    m.mid("carbon", 9, 3, 9, -11, 27).mid("ember", 9.15, 6.0, 6.7, -9, 25).mid("carbon", 11, 9, 11.4, -12, 28).mid("ember", 5, 2.7, 3.1, -7, 23)
    for z in (-7, 8, 23):
        m.pair("armour", 8.4, 18, 10.6, 12.4, z - 5, z + 5, ("z", -22, (9, 11.5, z))).pair("armour", 9, 15.4, 12.2, 13.8, z - 3.6, z + 3.6, ("z", -26, (9, 12, z))).pair("ember", 12.6, 13.2, 12.2, 12.55, z - 4.4, z + 4.4, ("z", -22, (9, 11.5, z)))
        m.pair("carbon", 9, 13, 4, 9.6, z - 3, z + 3)
    m.mid("armour", 10, 10.6, 12.4, 22, 32, ("x", 26, (8, 11, 24))).mid("armour", 7, 12.2, 13.8, 21, 30, ("x", 30, (8, 12, 23))).pair("bright", 2.4, 3.4, 3.4, 5, 25, 32, ("y", -6, (3, 4, 25))).pair("bright", 6, 7, 3.4, 5, 25, 31, ("y", -9, (6, 4, 25)))
    m.mid("armour", 9.4, 10.6, 12.4, -16, -8, ("x", -24, (8, 11, -10)))
    for x in (2.4, 6):
        chain(m, "armour", 11, -4, [(-50, 8, .7, 1.4), (-34, 7, .5, 1.0), (-18, 4, .3, .6)], pair=x)
    return m


def bastion_turret():
    """Two tall shells closing on a burning column, a crown of blades, guns as long as a bus."""
    m = Model(2)
    m.mid("carbon", 6, 2, 7, -2, 16).rod("ember", 2.4, 6, 25, 8, 7).rod("glow", 1.2, 25, 27.4, 8, 7)
    for y in (9, 13.5, 18, 22.5):
        m.mid("carbon", 3.4, y, y + 1.1, 3.6, 10.4)
    m.pair("armour", 3.2, 6.4, 4, 27, -1, 14, ("z", 7, (4, 4, 6))).pair("armour", 6.0, 8.8, 5, 23, 1, 12.6, ("z", 11, (6, 5, 6))).pair("carbon", 5.6, 6.2, 8, 24, 13.4, 14.8, ("z", 7, (4, 4, 6)))
    m.pair("shell", 8.7, 9.0, 14, 16.4, 3, 11, ("z", 11, (6, 5, 6))).pair("ember", 8.6, 9.0, 9, 9.6, 2, 12, ("z", 11, (6, 5, 6)))
    m.mid("armour", 4.6, 5.6, 11.4, 12.6, 15.4, ("x", -10, (8, 6, 14))).mid("armour", 5.4, 16.6, 18.6, 8, 19, ("x", 22, (8, 17, 10))).mid("armour", 3.4, 18.6, 20.2, 6, 16, ("x", 26, (8, 19, 10))).mid("carbon", 3.8, 11, 17, 11, 14.6)
    for x, ln, a in ((1.4, 6.6, -12), (3.6, 5.4, -24), (5.8, 3.6, -36)):
        chain(m, "armour", 25.2, 5, [(a, ln, .55, 1.1)], pair=x)
    chain(m, "bright", 26, -1, [(-62, 5.6, .3, .7)], pair=3)
    return rail_gun(m, 13.2, 9.6, 5, 31.4, 1.45)


def rocket():
    m = Model(4)
    return m.tube("armour", .9, 8, 4, 12).tube("ember", .7, 8, 12, 13.4).pair("park", .6, 2, 7.8, 8.2, 3.6, 5.6).mid("park", .2, 6, 10, 3.6, 5.6).tube("glow", .55, 8, 3.4, 4)


def shard(seed):
    r = np.random.default_rng(seed)
    m = Model(3)
    w, h, l = r.uniform(1, 2.6, 3)
    return m.mid("armour", w, 8 - h * .4, 8 + h * .4, 8 - l, 8 + l, decal={"up": "panel"}).mid("dark", w * .7, 8 - h * .7, 8 - h * .3, 8 - l * .8, 8 + l * .6)


PARTS = {"skitter_hull": skitter_hull(), "howler_hull": howler_hull(), "eye_calm": eye("ember"), "eye_alert": eye("alarm"), "eye_calm_big": eye("ember", 3.0, .42), "eye_alert_big": eye("alarm", 3.0, .42), "leg_femur": femur(), "leg_tibia": tibia(),
         "heavy_femur": femur(True), "heavy_tibia": tibia(True), "warden_hull": warden_hull(), "warden_turret": warden_turret(), "core": core(), "drone_hull": drone_hull(), "rotor": rotor(), "drone_gun": drone_gun(),
         "bastion_hull": bastion_hull(), "bastion_turret": bastion_turret(), "rocket": rocket(), "shard1": shard(1), "shard2": shard(2), "shard3": shard(3)}

# kind: health, armour (share of a hit the plating stops), speed m/s, turn deg/s, sight blocks, hearing 0..1, body height, thigh, shin, leg thickness,
# scale of the hull, half width and half length of the hips, reach out of the feet, step trigger, ticks a step, damage, xp
KINDS = [
    ("skitter", 55, .0, 5.6, 260, 34, 1.0, .82, .88, 1.3, 1.25, 1.0, .22, .38, .86, .5, 4, 9, 20),
    ("howler", 80, .1, 4.8, 220, 46, 1.3, 1.35, 1.1, 1.8, 1.3, 1.1, .22, .42, .82, .62, 5, 6, 45),
    ("harrier", 60, .0, 7.4, 200, 52, .9, 6.0, 0, 0, 0, 1.15, 0, 0, 0, 0, 0, 5, 35),
    ("warden", 420, .35, 2.7, 80, 56, .9, 1.95, 1.6, 2.35, 2.05, 1.4, .72, 1.0, 1.25, 1.0, 9, 8, 160),
    ("bastion", 2200, .5, 1.9, 40, 72, 1.0, 4.1, 3.2, 4.9, 3.9, 2.2, 1.7, 2.1, 2.5, 1.8, 13, 14, 900),
]


# kind: (head y, z), (eye y, z) from the head, (core y, z) from the hull
MOUNTS = {"skitter": ((0, 0), (.03, .70), (0, 0)), "howler": ((0, 0), (-.03, .72), (0, 0)), "harrier": ((0, 0), (-.02, .56), (0, 0)), "warden": ((.02, 1.12), (.0, .56), (.03, -1.02)), "bastion": ((.30, .10), (.34, .50), (-.04, -.98))}
FAN = .6875


def assemble(kind):
    """A still of a whole machine, for the sheet: the same solution as the plot's."""
    k = next(q for q in KINDS if q[0] == kind)
    h, f, t, thick, scale, hw, hl, out = k[7], k[8], k[9], k[10], k[11], k[12], k[13], k[14]
    (hy, hz), (ey, ez), (cy, cz) = MOUNTS[kind]
    q = []

    def put(name, R, T):
        m = PARTS[name]
        for c, tex, uv in quads(m, elements(m)):
            q.append((((np.asarray(c) - 8) / 16) @ np.asarray(R).T + T, tex, uv))
    I = np.eye(3)
    big = kind in ("warden", "bastion")
    base = 0 if kind == "harrier" else h
    put("drone_hull" if kind == "harrier" else f"{kind}_hull", I * scale, (0, base, 0))
    put("eye_alert_big" if kind == "bastion" else "eye_calm_big" if big else "eye_calm", I * scale, (0, base + (hy + ey) * scale, (hz + ez) * scale))
    if kind == "harrier":
        put("drone_gun", I * scale, (0, -.2 * scale, .1 * scale))
        for s in (-1, 1):
            put("rotor", I * scale, (s * FAN * scale, .02 * scale, 0))
        return q
    for s in (-1, 1):
        for r in ((-1, 0, 1) if kind == "bastion" else (-1, 1)):
            hip = np.array((s * hw, h, r * hl))
            foot = np.array((s * (hw + out), 0, r * (hl + out * .62)))
            d = foot - hip
            L = min(np.linalg.norm(d), (f + t) * .995)
            u = d / np.linalg.norm(d)
            up = np.array((0, 1.0, 0)) - u * u[1]
            up /= np.linalg.norm(up)
            ca = np.clip((f * f + L * L - t * t) / (2 * f * L), -1, 1)
            knee = hip + u * f * ca + up * f * np.sqrt(1 - ca * ca)
            x = np.cross(u, up)
            for name, a, b, ln in (("femur", hip, knee, f), ("tibia", knee, foot, t)):
                y = (b - a) / np.linalg.norm(b - a)
                put(("heavy_" if big else "leg_") + name, np.array([x * thick, y * ln, np.cross(x, y) * thick]).T, a)
    if big:
        put(f"{kind}_turret", I * scale, (0, h + hy * scale, hz * scale))
        put("core", I * scale * (.8 if kind == "warden" else 1.3), (0, h + cy * scale, cz * scale))
    return q


def main():
    for name, m in PARTS.items():
        bake(name, m, "robot")
        save_model(m, f"robot/{name}", elements(m))
        write(LL / f"items/{name}.json", {"model": {"type": "minecraft:model", "model": f"ll:robot/{name}"}})
    fmt = lambda v: f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    out = ["// Generated by tools/gen_robots.py; don't edit.\n", "/** Kinds of machine. */\nfunction botKinds(): list[str] {\n    return [" + ", ".join(f'"{k[0]}"' for k in KINDS) + "];\n}\n",
           "/** One kind: 1 health, 2 plating (share stopped), 3 speed, 4 turn a second, 5 sight, 6 hearing, 7 body height, 8 thigh, 9 shin,\n    10 leg thickness, 11 hull scale, 12 hip half width, 13 hip half length, 14 how far out the feet stand, 15 step trigger, 16 ticks a step,\n    17 damage, 18 xp. */\nfunction botSpecs(): list {\n    return ["]
    out += ["        [" + ", ".join(fmt(v) for v in k[1:]) + f"],  // {k[0]}" for k in KINDS] + ["    ];\n}\n"]
    out.append("/** One kind: head y, z; eye y, z from the head; core y, z. Blocks before the hull's scale. */\nfunction botMounts(): list {\n    return [" + ", ".join("[" + ", ".join(fmt(float(v)) for p in MOUNTS[k[0]] for v in p) + "]" for k in KINDS) + "];\n}\n")
    (ROOT / "src/generated/robots.tc").write_text("\n".join(out))
    sheet = Image.new("RGB", (1500, 1060), (120, 128, 134))
    d = ImageDraw.Draw(sheet)
    for i, (kind, w) in enumerate((("skitter", 480), ("howler", 480), ("harrier", 480), ("warden", 740), ("bastion", 740))):
        x, y = (i * 500, 0) if i < 3 else ((i - 3) * 750, 440)
        im = draw(assemble(kind), (w, 400 if i < 3 else 590), yaw=[150, 150, 152, 146, 150][i], pitch=[-20, -14, -24, -16, -12][i])
        sheet.paste(im, (x + 10, y + 24), im)
        d.text((x + 12, y + 8), kind, fill=(20, 22, 24))
    sheet.save(ROOT / "build/robots.png")
    print(len(PARTS), "parts", sum(len(m.b) for m in PARTS.values()), "boxes")


if __name__ == "__main__":
    main()
