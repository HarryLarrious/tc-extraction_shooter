#!/usr/bin/env python3
"""Does a fight and a raid come out the way they are meant to? Reads the numbers
the generators use, plays the plot's own formulas, and prints them next to the
targets. Exits 1 if one is missed.

    python3 tools/balance.py"""
import math
import pathlib
import random
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import gen_guns
import gen_items
import gen_robots

SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
bots = {k[0]: k for k in gen_robots.KINDS}
guns = {g[0]: g for g in gen_guns.GUNS}
random.seed(1)
bad = []


def check(what, v, lo, hi, unit="s"):
    ok = lo <= v <= hi
    print(f"  {'ok ' if ok else 'BAD'} {what:46s} {v:7.1f}{unit}   want {lo:g} to {hi:g}")
    if not ok:
        bad.append(what)


def dps(g):
    return g[4] * g[14] * g[5] / 60


def kill(g, b, hit, weak=0):
    """Seconds to break machine b with gun g, `hit` of the shots landing, `weak` of those on a weak spot."""
    k = bots[b]
    per = g[4] * g[14] * ((1 - weak) * (1 - k[2]) + weak * 2.2) * hit
    shots = math.ceil(k[1] / per)
    return (shots - 1) * 60 / g[5] + (shots - 1) // g[6] * g[7] / 20


def chance(deg, dist, half=.30):
    """A shot spread evenly over a cone, at a target about 0.3 across and 1.8 tall."""
    n = 4000
    c = 0
    for _ in range(n):
        a, r = random.uniform(0, 2 * math.pi), deg * math.sqrt(random.random())
        c += abs(math.tan(math.radians(r * math.cos(a))) * dist) < half and -1 < math.tan(math.radians(r * math.sin(a))) * dist < .8
    return c / n


def survive(b, shots, every, dist, speed, hp=140, gap=3):
    """Seconds a raider with a scrap plate lasts against one machine's bursts."""
    t, burst, wake = 0.0, 0, 0
    first = {"harrier": 44 + 8, "warden": 56 + 24, "bastion": 60 + 24}[b]
    total = 0
    for _ in range(60):
        life, tick = hp, first
        while life > 0 and tick < 20 * 90:
            for i in range(shots):
                spread = 1.5 + max(0, 1 - tick / 60) * 6 + speed * 14
                if random.random() < CH[(round(spread * 5) / 5, dist)]:
                    life -= bots[b][17]
                tick += gap
            tick += every - shots * gap
        total += tick / 20
    return total / 60


CH = {}
for d in (12, 16, 28):
    for q in range(5, 90):
        CH[(q / 5, d)] = chance(q / 5, d)

print("A second of fire, everything landing")
for g in guns.values():
    print(f"      {g[1]:12s} {dps(g):5.0f}   {g[3]} marks")
w, m, l, s = guns["wasp"], guns["marrow"], guns["latch"], guns["longreach"]
print("Breaking machines")
check("Skitter, issued Wasp, half the shots landing", kill(w, "skitter", .5), .4, 1.2)
check("Howler, issued Wasp, half landing", kill(w, "howler", .5), .7, 1.8)
check("Harrier, issued Wasp, a third landing", kill(w, "harrier", .33), .6, 2)
check("Warden, issued Wasp, plating only", kill(w, "warden", .7), 5, 12)
check("Warden, issued Wasp, from behind", kill(w, "warden", .7, .7), 1.5, 5)
check("Warden, Marrow, a third weak", kill(m, "warden", .7, .33), 2, 5)
check("Bastion, Marrow, a third weak", kill(m, "bastion", .8, .33), 14, 40)
print("Lasting against them (scrap plate)")
check("Harrier, standing still", survive("harrier", 3, 74, 12, 0), 25, 70)
check("Warden, standing still at 16", survive("warden", 6, 120, 16, 0), 14, 35)
check("Warden, walking across it", survive("warden", 6, 120, 16, .2), 35, 90)
check("Bastion, standing still at 28", survive("bastion", 10, 120, 28, 0), 6, 25)
check("Skitter bites a minute's worth", 140 / (bots["skitter"][17] / 3.2), 40, 90)
print("Raider against raider (scrap plate, three in four landing)")
for g, lo, hi in ((w, .8, 2.2), (m, .6, 1.8), (l, .8, 2.6)):
    shots = math.ceil(140 / (g[4] * .75))
    check(g[1], (shots - 1) * 60 / g[5], lo, hi)
check("Longreach needs two", math.ceil(140 / s[4]), 2, 2, " shots")
print("A raid's worth")
items = gen_items.ITEMS


def box(tier):
    v = 0
    for _ in range(random.randint(1, 2) + tier - 1):
        if tier >= 2 and random.random() < .02 + .04 * tier:
            v += random.choice(gen_guns.GUNS)[3] * .2
            continue
        r = {1: (1, 1, 1, .4, .4), 2: (.5, 1.3, 1.4, 1, .6), 3: (.2, 1, 2.2, 2.4, 2)}[tier]
        it = random.choices(items, [i[6] * r[i[5] - 1] for i in items])[0]
        n = random.randint(math.ceil(it[3] * .15), math.ceil(it[3] * .55)) if it[2] == "ammo" else random.randint(1, 3) if it[2] == "part" and it[5] <= 2 else 1
        v += it[4] * n * (.2 if it[2] == "ammo" or it[0] in ("bandage", "shield_cell") else 1)
    return v


mean = {t: sum(box(t) for _ in range(6000)) / 6000 for t in (1, 2, 3)}
for t, v in mean.items():
    print(f"      container {t}: {v:.0f} marks")
small, good = 6 * mean[1] + mean[2], 12 * mean[1] + 4 * mean[2] + mean[3] + 3 * 90
check("quick raid (a hamlet and out)", small, 700, 1700, " marks")
check("full raid (two sites)", good, 2000, 4500, " marks")
check("full raids to afford Marrow, plate, pack", (m[3] + 1700 * 1.6 + 1300 * 1.6) / good, 1.5, 4, "")
txt = (SRC / "raid/raid.tc").read_text()
check("machines about in open country", float(re.search(r"line want = (\d+);", txt).group(1)), 2, 4, "")
sys.exit(f"missed: {bad}" if bad else 0)
