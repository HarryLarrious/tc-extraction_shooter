#!/usr/bin/env python3
"""The guns: models, animation frames and numbers.

    python3 tools/gen_guns.py      -> pack models, src/generated/guns.tc, build/guns.png

A gun is one item whose first model number picks a frame. A frame puts the body,
bolt, magazine and hands together, each where that moment has them, under one
view transform. FRAMES lists them; src/combat/guns.tc steps through them."""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from modelkit import LL, ROOT, Model, bake, elements, quads, save_model, write
from render import draw, rot


# ---------------------------------------------------------------- shared parts
def hands(m, grip, fore, kind="rifle"):
    """Where the player's own hands go: wrist (x, y, z) and the way to the elbow."""
    y, z = grip
    m.arms = {"right": ((8.7, y - 1.7, z + .8), (.34, -.50, 1)), "left": None}
    y, z = fore
    m.arms["left"] = ((6.7, y - .7, z - .2), (-.58, -.62, 1))
    return m


def arm(m, side, shift):
    """An arm as the transform of a player head, whose cube fills one block."""
    wrist, way = m.arms[side]
    w = (np.array(wrist, float) + shift) / 16
    y = np.array(way, float) / np.linalg.norm(way)
    x = np.cross((0, 1.0, 0), y)
    x /= np.linalg.norm(x)
    z = np.cross(x, y)
    if side == "left":                   # mirrored: that is how the shader knows it
        x = -x
    A = np.eye(4)
    size = np.array((3.5, 13.5, 3.5)) / 16
    A[:3, 0], A[:3, 1], A[:3, 2] = x * size[0], y * size[1], z * size[2]
    A[:3, 3] = w - (x * size[0] + z * size[2]) / 2 - y * .09
    head = np.array([[2, 0, 0, .5], [0, -2, 0, 0], [0, 0, -2, .5], [0, 0, 0, 1.0]])
    return [round(float(v), 5) for v in (A @ head).ravel()]


def held(r, t):
    """A display transform that lands where (r, t) would: the client moves a loaded
    crossbow 0.641864 blocks in and turns it 10 degrees before drawing it."""
    back = rot("y", -10)
    R = back @ rot("x", r[0]) @ rot("y", r[1]) @ rot("z", r[2])
    T = back @ (np.array(t, float) + (.641864 * 16, 0, 0))
    y = math.degrees(math.asin(max(-1, min(1, R[0, 2]))))
    return [round(math.degrees(math.atan2(-R[1, 2], R[2, 2])), 3), round(y, 3), round(math.degrees(math.atan2(-R[0, 1], R[0, 0])), 3)], [round(float(v), 3) for v in T]


def grip(m, mat, y, z, length=4.3, lean=-17, half=.62):
    t = ("x", lean, (8, y, z + 1))
    m.mid(mat, half, y - length, y + .2, z, z + 2.0, t).mid("rubber", half + .07, y - length + .5, y - .9, z + .35, z + 1.8, t)
    return m.mid("dark", half + .06, y - length - .25, y - length, z - .1, z + 2.15, t)


def guard(m, z0, z1, y):
    m.mid("blued", .26, y - 1.75, y - 1.5, z0, z1).mid("blued", .26, y - 1.75, y, z0, z0 + .25)
    return m.mid("steel", .15, y - 1.35, y, z1 - 1.45, z1 - 1.15, ("x", 12, (8, y, z1 - 1.3)))


def rail(m, y, z0, z1, half=.42):
    m.mid("park", half, y, y + .22, z0, z1)
    z = z0 + .15
    while z < z1 - .3:
        m.mid("park", half + .1, y + .22, y + .42, z, z + .36)
        z += .74
    return m


def reflex(m, z, y, mat="park"):
    """An open sight: the dot hangs in the air at y + 1.35."""
    m.mid(mat, .62, y, y + .45, z, z + 2.3, decal={"sides": "screws"}).pair(mat, .5, .66, y + .45, y + 2.15, z + .3, z + .75)
    m.mid(mat, .66, y + 2.05, y + 2.25, z + .3, z + .75).mid("alarm", .045, y + 1.3, y + 1.4, z + .5, z + .54)
    return m.box("steel", 8.62, 8.85, y + .1, y + .4, z + .9, z + 1.4)


def irons(m, front, back, y, up=1.0):
    m.mid("blued", .1, y, y + up, front, front + .26).pair("blued", .3, .42, y, y + up + .12, front, front + .26)
    m.mid("glow", .075, y + up - .16, y + up, front + .26, front + .3)
    m.pair("blued", .13, .42, y, y + up, back, back + .3)
    return m


# ---------------------------------------------------------------- the guns
def rook():
    m = Model(2)
    m.mid("poly", .66, 7.7, 9.0, 3.4, 12.6, decal={"sides": "text:ROOK 9"}).mid("park", .3, 7.45, 7.7, 3.8, 6.8)
    m.tube("steel", .36, 9.75, 2.6, 5).tube("dark", .2, 9.75, 2.56, 2.6)
    guard(m, 6.2, 9.6, 7.75)
    grip(m, "poly", 8.0, 9.7, 4.5, -14, .64)
    irons(m, 3.2, 11.9, 10.85, .62)
    m.box("steel", 7.2, 7.34, 8.5, 8.85, 7.2, 8.4).box("dark", 8.66, 8.78, 8.4, 8.75, 9.5, 10.8)
    m.group("bolt").mid("blued", .7, 9.0, 10.85, 2.9, 12.7, decal={"up": "panel"})
    m.pair("blued", .7, .74, 9.2, 10.6, 10.2, 12.3, decal={"sides": "serrate"}).pair("blued", .7, .74, 9.2, 10.6, 3.3, 4.8, decal={"sides": "serrate"})
    m.box("dark", 8.4, 8.72, 9.9, 10.6, 6.6, 8.6).box("brass", 8.42, 8.725, 10.0, 10.45, 6.9, 8.2)
    m.group("mag").mid("steel", .46, 3.6, 8, 10.0, 11.4, ("x", -14, (8, 8, 10.7))).mid("poly", .66, 3.2, 3.65, 9.7, 11.7, ("x", -14, (8, 8, 10.7)))
    return hands(m, (8.0, 9.7), (7.1, 9.2)), 11.47


def wasp():
    m = Model(2)
    m.mid("park", .86, 8.0, 10.3, 2.4, 13.4, decal={"sides": "screws"}).mid("blued", .7, 10.3, 10.6, 2.6, 13.2)
    m.tube("blued", .82, 9.25, -3.2, 2.4, decal={"sides": "vents"}).tube("steel", .34, 9.25, -4.6, -3.2).tube("dark", .22, 9.25, -4.66, -4.6)
    m.pair("dark", .8, .87, 8.9, 9.6, -2.6, 1.8, decal={"sides": "vents"})
    rail(m, 10.6, 3.0, 11.6)
    reflex(m, 6.4, 11.0)
    m.mid("poly", .74, 6.6, 8.1, 3.6, 6.4, decal={"sides": "text:W-3"})
    guard(m, 7.4, 10.8, 8.0)
    grip(m, "poly", 8.0, 10.8, 4.1)
    m.pair("steel", .74, .92, 9.5, 9.75, 13.2, 19.2).mid("steel", .92, 9.4, 9.85, 19.0, 19.3).mid("rubber", .74, 7.2, 9.9, 19.2, 19.8)
    m.pair("steel", .74, .92, 9.5, 9.75, 13.2, 19.2)
    m.box("ochre", 8.86, 8.9, 8.3, 8.6, 11, 12.4)
    m.group("bolt").box("steel", 8.6, 8.95, 9.35, 9.95, 6.2, 8.4).box("steel", 8.9, 10.0, 9.5, 9.8, 6.4, 6.75).box("dark", 9.8, 10.3, 9.4, 9.9, 6.3, 6.85)
    m.group("mag").mid("park", .5, 1.6, 6.8, 4.2, 5.8, decal={"sides": "vents"}).mid("dark", .58, 1.3, 1.65, 4.05, 5.95)
    return hands(m, (8.0, 10.8), (8.3, -.6)), 12.35


def latch():
    m = Model(2)
    wood = ("x", 5, (8, 8.4, 13))
    m.mid("wood", .82, 7.2, 8.9, -3.4, 5.6).mid("wood", .8, 8.75, 9.9, -2.6, 3.4)
    m.mid("wood", .84, 6.6, 9.0, 5.2, 13.4).mid("wood", .78, 5.4, 8.7, 13.0, 20.8, wood).mid("wood", .74, 4.4, 5.8, 16.2, 20.8, wood).mid("rubber", .8, 4.2, 8.9, 20.8, 21.5, wood)
    m.mid("blued", .72, 8.9, 10.5, 3.4, 12.2, decal={"sides": "text:LATCH"}).mid("blued", .5, 10.5, 10.75, 4.0, 11.6)
    m.tube("blued", .42, 9.7, -11.4, 3.4).tube("blued", .6, 9.7, -13.2, -11.2).tube("dark", .26, 9.7, -13.26, -13.2)
    m.mid("blued", .3, 8.2, 9.4, -9.4, -8.2).tube("steel", .24, 8.75, -8.4, -2.6)
    m.mid("tape", .9, 7.1, 9.98, -1.2, .8).mid("steel", .88, 7.15, 9.95, -3.6, -3.1)
    irons(m, -10.6, 3.8, 10.2, 1.1)
    m.mid("blued", .2, 10.1, 10.3, -10.6, -9.6)
    guard(m, 8.4, 11.6, 6.9)
    m.mid("wood", .66, 3.6, 7.2, 12.4, 14.6, ("x", -28, (8, 7.2, 13)))
    m.group("bolt").box("steel", 8.4, 8.95, 9.4, 10.2, 6.4, 9.2).box("steel", 8.9, 10.1, 9.7, 10.0, 8.6, 8.95).box("bright", 9.9, 10.5, 9.55, 10.15, 8.5, 9.05)
    m.group("mag").mid("blued", .5, 4.2, 7.2, 6.0, 8.6, ("x", 6, (8, 7, 7)), {"sides": "vents"}).mid("blued", .56, 3.9, 4.25, 5.9, 8.75, ("x", 6, (8, 7, 7)))
    return hands(m, (7.2, 12.9), (7.3, -1.2)), 11.22


def marrow():
    m = Model(2)
    m.mid("olive", .9, 7.8, 9.4, 2.4, 13.8, decal={"sides": "text:MARROW"}).mid("park", .82, 9.4, 10.6, 2.0, 13.6, decal={"sides": "screws"})
    m.mid("park", .92, 8.0, 10.35, -6.0, 2.4, decal={"sides": "vents", "down": "vents"}).mid("olive", .96, 8.7, 9.7, -5.4, 1.8, decal={"sides": "vents"})
    rail(m, 10.6, -5.8, 13.0)
    m.pair("park", .92, 1.12, 8.95, 9.35, -5.0, 1.4)
    m.tube("steel", .4, 9.3, -10.8, -6).tube("blued", .66, 9.3, -13.4, -10.6, decal={"sides": "vents"}).tube("dark", .3, 9.3, -13.46, -13.4)
    m.mid("blued", .5, 9.3, 10.7, -8.4, -7.2).mid("park", .16, 10.7, 11.5, -8.2, -7.9)
    reflex(m, 5.6, 11.0, "blued")
    m.mid("park", .74, 6.7, 7.9, 4.6, 7.8)
    guard(m, 8.2, 11.4, 7.8)
    grip(m, "poly", 7.9, 11.5, 4.2)
    m.tube("blued", .55, 9.5, 13.6, 17.6).mid("poly", .74, 7.2, 10.2, 16.2, 20.6, decal={"sides": "panel"}).mid("poly", .6, 5.6, 7.6, 18.4, 20.6).mid("rubber", .78, 5.4, 10.3, 20.6, 21.3)
    m.box("dark", 8.84, 8.93, 9.6, 10.3, 5.6, 8.6).box("park", 8.88, 9.2, 8.5, 8.9, 8.9, 9.6).box("ochre", 7.05, 7.09, 8.3, 8.6, 9.6, 11.2)
    m.box("tape", 7.0, 9.0, 7.7, 10.5, -4.4, -3.6)
    m.group("bolt").box("bright", 8.8, 8.96, 9.7, 10.2, 5.8, 8.4).mid("blued", .55, 10.15, 10.5, 13.4, 14.3).box("blued", 7.1, 7.6, 10.1, 10.5, 13.3, 13.9)
    c = ("x", 10, (8, 7, 6))
    m.group("mag").mid("park", .54, 2.4, 7.2, 4.9, 7.3, c, {"sides": "vents"}).mid("dark", .62, 2.05, 2.45, 4.75, 7.5, c).box("green", 8.53, 8.56, 4.2, 5.2, 6.7, 6.9, c)
    return hands(m, (7.9, 11.5), (8.0, -3.0)), 12.35


def breaker():
    m = Model(2)
    m.mid("park", .92, 7.8, 10.4, 4.0, 13.0, decal={"sides": "screws"}).mid("blued", .6, 10.4, 10.7, 4.4, 12.6)
    m.tube("blued", .66, 9.7, -11.6, 4.0).tube("dark", .5, 9.7, -11.66, -11.6).tube("steel", .56, 8.2, -9.6, 4.0).tube("blued", .7, 8.2, -10.2, -9.4)
    m.mid("blued", .3, 8.2, 10.0, -8.6, -7.9)
    m.mid("wood", .8, 6.2, 9.4, 13.0, 15.2).mid("wood", .74, 5.2, 8.9, 14.6, 20.8, ("x", 6, (8, 8, 14))).mid("rubber", .8, 5.0, 9.0, 20.8, 21.6, ("x", 6, (8, 8, 14)))
    m.mid("tape", .84, 5.4, 9.1, 16.0, 17.8, ("x", 6, (8, 8, 14)))
    m.box("dark", 8.88, 8.95, 8.6, 9.7, 6.2, 9.4)
    for i in range(4):                                   # shells on the side saddle
        m.rod("red", .36, 8.2, 9.9, 6.85, 5.2 + i * .95).rod("brass", .38, 7.8, 8.25, 6.85, 5.2 + i * .95)
    irons(m, -10.8, 11.8, 10.4, .8)
    guard(m, 9.4, 12.6, 7.8)
    m.mid("wood", .64, 3.8, 7.6, 12.6, 14.8, ("x", -26, (8, 7.8, 13)))
    m.group("bolt").mid("wood", .98, 7.1, 9.0, -6.6, -.6).pair("dark", .97, 1.0, 7.4, 8.7, -6.2, -1, decal={"sides": "vents"}).pair("steel", .5, .62, 8.0, 8.3, -.6, 4.2)
    m.group("mag").tube("red", .4, 6.9, 5.4, 7.0).tube("brass", .42, 6.9, 7.0, 7.5)
    return hands(m, (7.6, 13.0), (7.4, -3.6)), 11.2


def longreach():
    m = Model(2)
    m.mid("tan", .92, 7.2, 9.0, -4.4, 13.8, decal={"sides": "text:LR-12"}).mid("tan", .8, 6.7, 7.3, -3.2, 5.4)
    m.mid("blued", .7, 9.0, 10.3, 2.6, 13.2).tube("blued", .52, 9.6, -12.4, 2.8).tube("park", .82, 9.6, -15.4, -12.2, decal={"sides": "vents"}).tube("dark", .32, 9.6, -15.46, -15.4)
    rail(m, 10.3, 3.0, 12.6)
    m.tube("blued", .62, 12.3, 3.6, 11.8).tube("blued", 1.0, 12.3, 1.6, 4.0).tube("blued", .86, 12.3, 11.0, 13.4).tube("lens", .84, 12.3, 1.55, 1.6).tube("lens", .7, 12.3, 13.4, 13.45)
    m.rod("blued", .4, 12.8, 13.5, 8, 7.6).rod("blued", .4, 8.4, 9.4, 12.3, 7.6, "x")
    for z in (5.0, 9.8):
        m.mid("park", .6, 10.7, 11.9, z, z + .8)
    m.mid("tan", .78, 6.4, 9.2, 13.6, 20.6, ("x", 3, (8, 8, 14))).mid("tan", .66, 4.6, 6.6, 17.2, 20.6, ("x", 3, (8, 8, 14))).mid("rubber", .82, 4.4, 9.4, 20.6, 21.5, ("x", 3, (8, 8, 14)))
    m.mid("poly", .6, 9.2, 10.0, 15.4, 19.0)
    guard(m, 9.2, 12.4, 7.3)
    grip(m, "poly", 7.5, 12.3, 4.0, -20)
    m.pair("park", .7, .95, 6.0, 6.4, -4.0, 1.4)                # bipod, folded
    m.group("bolt").tube("bright", .36, 9.75, 9.6, 13.0).box("bright", 8.6, 10.2, 9.2, 9.5, 11.6, 11.95).box("dark", 9.9, 10.6, 8.7, 9.45, 11.45, 12.1)
    m.group("mag").mid("park", .56, 4.6, 7.0, 6.2, 8.9, decal={"sides": "vents"}).mid("dark", .62, 4.3, 4.65, 6.1, 9.0)
    return hands(m, (7.5, 12.3), (6.9, -1.8)), 12.3


def gristle():
    m = Model(2)
    m.mid("park", 1.1, 7.6, 10.3, 1.0, 14.0, decal={"sides": "text:GRISTLE"}).mid("ochre", 1.0, 10.3, 10.9, 2.0, 11.6, decal={"up": "stripes"})
    m.tube("steel", .6, 9.3, -10.6, 1.0).tube("blued", .86, 9.3, -13.4, -10.4, decal={"sides": "vents"}).tube("dark", .4, 9.3, -13.46, -13.4)
    m.pair("park", .7, 1.0, 8.5, 10.1, -6.6, 1.0, decal={"sides": "vents"}).mid("park", .95, 10.0, 10.35, -6.6, 1.0, decal={"up": "vents"})
    m.mid("poly", .95, 7.4, 8.6, -5.8, .8)
    m.pair("steel", .3, .5, 7.0, 7.4, -10, -2.0)
    m.mid("park", .3, 11.3, 11.7, -1.0, 4.6).mid("park", .3, 10.9, 11.6, -1.0, -.6).mid("park", .3, 10.9, 11.6, 4.2, 4.6)
    irons(m, -9.8, 11.8, 10.9, 1.2)
    m.mid("blued", .14, 9.9, 11.0, -9.8, -9.5)
    guard(m, 9.2, 12.4, 7.6)
    grip(m, "poly", 7.7, 12.2, 4.2)
    m.mid("poly", .85, 6.8, 10.1, 14.0, 20.4, decal={"sides": "panel"}).mid("poly", .7, 5.2, 7.0, 17.4, 20.4).mid("rubber", .92, 5.0, 10.2, 20.4, 21.3)
    m.group("bolt").box("steel", 9.05, 9.4, 8.9, 9.6, 8.2, 11.4).box("steel", 9.3, 10.4, 9.1, 9.4, 10.6, 11)
    m.group("mag").box("olive", 6.2, 9.4, 3.4, 7.4, 3.4, 8.2, decal={"sides": "text:7.62", "south": "stripes"}).box("dark", 6.1, 9.5, 7.2, 7.6, 3.3, 8.3)
    for i in range(5):                                   # the belt climbing into the feed
        m.box("brass", 6.35 + i * .06, 6.85 + i * .06, 7.6 + i * .42, 7.95 + i * .42, 4.2, 6.6).box("copper", 6.4 + i * .06, 6.8 + i * .06, 7.64 + i * .42, 7.9 + i * .42, 3.5, 4.2)
    return hands(m, (7.7, 12.2), (7.5, -2.6)), 12.02


# id, name, class, price, damage, rounds a minute, magazine, reload ticks, spread hip, spread aimed, kick up, kick side,
# range where damage starts to drop, damage left past twice that, pellets, zoom, speed, ammo, automatic, loudness (blocks)
GUNS = [
    ("rook", "Rook 9", "Sidearm", 300, 16, 300, 14, 28, 1.2, .3, .7, .25, 26, .55, 1, 1.15, 1.0, "ammo_light", 0, 45, rook),
    ("wasp", "Wasp W-3", "SMG", 900, 10, 780, 32, 38, 1.9, .8, .4, .35, 24, .5, 1, 1.15, 1.0, "ammo_light", 1, 48, wasp),
    ("latch", "Latch", "Marksman rifle", 1100, 34, 170, 10, 44, 1.8, .12, 1.4, .4, 65, .75, 1, 1.5, .97, "ammo_medium", 0, 70, latch),
    ("marrow", "Marrow 556", "Assault rifle", 2400, 17, 600, 30, 44, 1.9, .36, .6, .4, 50, .65, 1, 1.35, .97, "ammo_medium", 1, 68, marrow),
    ("breaker", "Breaker", "Shotgun", 1500, 11, 70, 6, 58, 4.2, 3.2, 3.2, .8, 13, .3, 9, 1.1, .97, "ammo_shell", 0, 62, breaker),
    ("longreach", "Longreach", "Sniper rifle", 3800, 110, 40, 5, 62, 4.6, .02, 4.4, .6, 150, .85, 1, 3.5, .94, "ammo_heavy", 0, 90, longreach),
    ("gristle", "Gristle", "Machine gun", 3600, 22, 540, 75, 90, 3.0, .95, .62, .6, 55, .7, 1, 1.25, .9, "ammo_heavy", 1, 80, gristle),
]

# ---------------------------------------------------------------- frames
# name, pose, bolt back 0..1, magazine (drop, sideways, back) or None for out of sight, left hand (x, y, z) or None for with the magazine
FRAMES = [
    ("idle", "hip", 0, (0, 0, 0), (0, 0, 0)), ("fire1", "kick1", 1, (0, 0, 0), (0, 0, 0)), ("fire2", "kick2", .4, (0, 0, 0), (0, 0, 0)), ("fire3", "kick3", 0, (0, 0, 0), (0, 0, 0)),
    ("half", "half", 0, (0, 0, 0), (0, 0, 0)), ("ads", "ads", 0, (0, 0, 0), (0, 0, 0)), ("adsfire1", "adskick1", 1, (0, 0, 0), (0, 0, 0)), ("adsfire2", "adskick2", .4, (0, 0, 0), (0, 0, 0)),
    ("sprint", "sprint", 0, (0, 0, 0), (0, 0, 0)), ("raise1", "low", 0, (0, 0, 0), (0, 0, 0)), ("raise2", "rise", 0, (0, 0, 0), (0, 0, 0)),
    ("load1", "tilt1", 0, (0, 0, 0), (-1, -4, 3)), ("load2", "tilt2", 0, (-1.6, 0, 0), None), ("load3", "tilt2", 0, (-5.5, -.8, .8), None), ("load4", "tilt3", 0, None, (-2, -8, 5)),
    ("load5", "tilt3", 0, (-6.5, -1.2, 1.2), None), ("load6", "tilt2", 0, (-2.2, -.2, .2), None), ("load7", "seat", 0, (0, 0, 0), None),
    ("load8", "rack1", 1, (0, 0, 0), (0, -2, 4)), ("load9", "rack2", .3, (0, 0, 0), (0, -1, 2)), ("dryhold", "hip", 1, (0, 0, 0), (0, 0, 0)),
]


def poses(sight, big):
    s = .74
    hip = ([0, 4, 0], [-.4, 3.5, -2.4 if big else -1.6])
    ax, ay, az = -8.96, 8.32 - (sight - 8) * s, -2.2
    k = 1.35 if big else 1
    return {
        "hip": hip, "kick1": ([4.6 * k, 4.6, -1.6], [-.3, 3.9, -.3 * k]), "kick2": ([2.6 * k, 4.2, 1.0], [-.5, 3.7, -1.2]), "kick3": ([.8, 4, .3], [-.4, 3.55, -1.9]),
        "half": ([1, 2, -4], [-4.3, (ay + 2.5) / 2 - .4, -2.4]), "ads": ([0, 0, 0], [ax, ay, az]), "adskick1": ([1.5 * k, 0, -.5], [ax, ay + .12, az + 1.7 * k]), "adskick2": ([.6 * k, 0, .3], [ax, ay + .04, az + .7]),
        "sprint": ([-14, 42, 14], [-1.4, .8, -1.2]), "low": ([-38, 22, 10], [1, -5.5, 0]), "rise": ([-14, 9, 4], [.7, .2, -1.4]),
        "tilt1": ([6, 10, 12], [-.4, 3.0, -1.4]), "tilt2": ([11, 14, 22], [-1.2, 3.7, -1.2]), "tilt3": ([9, 16, 25], [-1.4, 3.4, -1.0]), "seat": ([14, 12, 18], [-1.0, 4.3, -1.3]),
        "rack1": ([3, 12, -14], [-.8, 3.2, -.9]), "rack2": ([2, 8, -7], [-.2, 2.8, -1.7]),
    }, s


TRAVEL = {"rook": 2.3, "wasp": 2.6, "latch": 2.8, "marrow": 2.4, "breaker": 4.2, "longreach": 3.6, "gristle": 3}


def build(row):
    gid, make = row[0], row[-1]
    m, sight = make()
    bake(gid, m)
    ps, s = poses(sight, gid in ("longreach", "gristle", "breaker"))
    geo = {}

    def part(kind, groups, shift):
        """Geometry once, then a small child for each pose it is seen in."""
        key = (kind, tuple(round(v, 2) for v in shift))
        if key not in geo:
            geo[key] = f"item/{gid}/{kind}{sum(1 for k in geo if k[0] == kind)}"
            save_model(m, geo[key], elements(m, groups, shift))
        return geo[key]

    def posed(model, pose):
        name = f"{model}_{pose}"
        r, t = held(*ps[pose])
        write(LL / f"models/{name}.json", {"parent": f"ll:{model}", "display": {"firstperson_righthand": {"rotation": r, "translation": [round(v, 3) for v in t], "scale": [s] * 3}}})
        return {"type": "minecraft:model", "model": f"ll:{name}"}
    def limb(side, pose, shift):
        """The player's own arm: a head with their skin, under the pose's transform."""
        base = f"item/{gid}/arm_{pose}"
        r, t = held(*ps[pose])
        write(LL / f"models/{base}.json", {"gui_light": "front", "textures": {"particle": f"ll:item/{gid}"}, "display": {"firstperson_righthand": {"rotation": r, "translation": t, "scale": [s] * 3}}})
        return {"type": "minecraft:special", "base": f"ll:{base}", "model": {"type": "minecraft:player_head"}, "transformation": arm(m, side, shift)}
    entries = []
    for n, (_, pose, bolt, mag, left) in enumerate(FRAMES):
        parts = [posed(part("body", {"body"}, (0, 0, 0)), pose), limb("right", pose, (0, 0, 0))]
        back = TRAVEL[gid] * bolt
        parts.append(posed(part("bolt", {"bolt"}, (0, 0, back)), pose))
        shell = gid == "breaker"
        if mag and not (shell and mag == (0, 0, 0)):
            parts.append(posed(part("mag", {"mag"}, (mag[1], mag[0] * (.45 if shell else 1), mag[2])), pose))
        if left is None:                       # the hand goes with the magazine
            z = {"rook": 1.5, "wasp": 5.4, "latch": 8, "marrow": 9, "breaker": 9.6, "longreach": 9.2, "gristle": 8.4}[gid]
            y = {"rook": -3.4, "wasp": -5, "latch": -3.4, "marrow": -4, "breaker": -1.6, "longreach": -2.2, "gristle": -4}[gid]
            left = ((mag or (0, 0, 0))[1], y + (mag or (0,))[0] * .5, z)
        elif gid == "breaker" and bolt:
            left = (left[0], left[1], left[2] + back)
        parts.append(limb("left", pose, left))
        entries.append({"threshold": n, "model": {"type": "minecraft:composite", "models": parts}})
    whole = [e for e in elements(m, {"body", "bolt", "mag"})]
    small = gid == "rook"
    show = {"thirdperson_righthand": {"rotation": [0, 0, 0], "translation": [0, -.4, 1.0], "scale": [.72] * 3}, "thirdperson_lefthand": {"scale": [0, 0, 0]}, "firstperson_lefthand": {"scale": [0, 0, 0]},
            "gui": {"rotation": [18, 118, 0], "translation": [0 if small else -.4, 1.2 if small else .2, 0], "scale": [.86 if small else .5] * 3},
            "ground": {"rotation": [0, 0, 88], "translation": [0, 1, 0], "scale": [.6] * 3}, "fixed": {"rotation": [0, 90, 0], "translation": [0, 0, 0], "scale": [.8] * 3}, "head": {"scale": [0, 0, 0]}}
    save_model(m, f"item/{gid}", whole, show)
    write(LL / f"items/{gid}.json", {"hand_animation_on_swap": False, "model": {"type": "minecraft:select", "property": "minecraft:display_context", "cases": [
        {"when": ["firstperson_righthand"], "model": {"type": "minecraft:range_dispatch", "property": "minecraft:custom_model_data", "index": 0, "entries": entries, "fallback": entries[0]["model"]}}],
        "fallback": {"type": "minecraft:model", "model": f"ll:item/{gid}"}}})
    return m, len(m.b)


def tables():
    fmt = lambda v: f"{v:.3f}".rstrip("0").rstrip(".")
    out = ["// Generated by tools/gen_guns.py; don't edit. Gun n is entry n of every list.\n"]
    for name, typ, k, doc in (("gunIds", "str", 0, "Item ids."), ("gunNames", "str", 1, "Names."), ("gunKinds", "str", 2, "Classes."), ("gunCosts", "num", 3, "Prices."), ("gunAmmo", "str", 17, "What they fire.")):
        vals = ", ".join(f'"{g[k]}"' if typ == "str" else fmt(g[k]) for g in GUNS)
        out.append(f"/** {doc} */\nfunction {name}(): list[{typ}] {{\n    return [{vals}];\n}}\n")
    out.append("/** One gun: 1 damage, 2 ticks a shot, 3 magazine, 4 reload ticks, 5 spread from the hip, 6 aimed, 7 kick up,\n    8 kick sideways, 9 range before damage drops, 10 share left past twice that, 11 pellets, 12 zoom, 13 walking speed,\n    14 automatic, 15 how far it is heard. */\nfunction gunSpecs(): list {\n    return [")
    for g in GUNS:
        v = [g[4], 1200 / g[5], g[6], g[7], g[8], g[9], g[10], g[11], g[12], g[13], g[14], g[15], g[16], g[18], g[19]]
        out.append("        [" + ", ".join(fmt(x) for x in v) + f"],  // {g[1]}")
    out.append("    ];\n}\n")
    out.append("/** Frame numbers of the first-person animations. */\nfunction frameNo(name: str): num {\n    return ([" + ", ".join(f'"{f[0]}"' for f in FRAMES) + "] as list[str]).find(name) - 1;\n}\n")
    (ROOT / "src/generated/guns.tc").write_text("\n".join(out))


def main():
    sheet = Image.new("RGB", (1500, 4 * 330), (38, 42, 48))
    d = ImageDraw.Draw(sheet)
    for i, row in enumerate(GUNS):
        m, n = build(row)
        x, y = i % 2 * 750, i // 2 * 330
        im = draw(quads(m, elements(m, {"body", "bolt", "mag"})), (720, 290), yaw=62, pitch=16)
        sheet.paste(im, (x + 15, y + 30), im)
        d.text((x + 15, y + 8), f"{row[1]}  {row[2]}  {row[3]}  ({n} boxes, {m.tex.shape[0]} px)", fill=(230, 226, 214))
    tables()
    (ROOT / "build").mkdir(exist_ok=True)
    m, _ = marrow()
    bake("marrow", m)
    im = draw(quads(m, elements(m)), (720, 290), yaw=130, pitch=24)
    sheet.paste(im, (765, 3 * 330 + 30), im)
    sheet.save(ROOT / "build/guns.png")


if __name__ == "__main__":
    main()
