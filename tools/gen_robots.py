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


def skitter_hull(horn=False):
    m = Model(3)
    m.mid("white", 4.4, 6.6, 10.2, 1.5, 14.5, decal={"sides": "panel", "up": "panel"}).mid("dark", 4.7, 7.2, 8.6, 2.2, 13.8, decal={"sides": "vents"})
    m.mid("white", 3.3, 9.8, 11.6, 3, 12.6, decal={"up": "screws"}).mid("ochre", 1.1, 11.5, 11.8, 3.4, 11.4, decal={"up": "stripes"})
    m.mid("white", 3.4, 6.9, 9.6, 14.2, 17.4, ("x", 14, (8, 8, 14))).mid("dark", 2.9, 7.1, 9.1, 17.0, 17.9, ("x", 14, (8, 8, 14)))
    m.pair("park", 3.6, 5.6, 7.2, 9.2, 2.0, 4.6).pair("park", 3.6, 5.6, 7.2, 9.2, 11.2, 13.8)
    m.mid("rust", 3.2, 5.7, 6.7, 3.4, 12.4, decal={"down": "vents"}).mid("copper", .5, 5.3, 5.9, 4, 12)
    m.pair("copper", 2.6, 3.1, 10.0, 11.1, -.6, 3.4).mid("park", 2.4, 7.4, 10.4, -.6, 1.6, decal={"north": "vents"})
    if horn:                             # the howler carries a dish and a throat
        m.mid("park", 1.0, 11.6, 13.6, 5.6, 8.4).mid("white", 4.6, 13.2, 18.4, 6.8, 7.6, ("x", -12, (8, 13, 7))).mid("dark", 3.7, 14.0, 17.6, 7.5, 7.8, ("x", -12, (8, 13, 7)))
        m.tube("red", 1.3, 15.8, 7.7, 9.8).tube("alarm", .7, 15.8, 9.8, 9.9).pair("red", 4.4, 4.7, 7.6, 9.6, 5, 11)
    else:
        m.rod("dark", .22, 11.5, 18.5, 10.6, 3.6).box("alarm", 10.4, 10.8, 18.3, 18.8, 3.4, 3.8)
        m.pair("bright", .5, .9, 6.2, 7.2, 17.2, 20.6, ("x", 10, (8, 7, 17)))          # shock prongs
    return m


def eye(mat, r=1.0):
    m = Model(4)
    m.mid("dark", r * 1.5, 8 - r * 1.1, 8 + r * 1.1, 7.2, 8.4).mid(mat, r, 8 - r * .62, 8 + r * .62, 8.4, 8.75).mid("lens", r * 1.25, 8 - r * .85, 8 + r * .85, 8.3, 8.42)
    return m


def femur(heavy=False):
    m = Model(3)
    h = 1.7 if heavy else 1.0
    m.mid("park", h * .78, 8, 24, 8 - h * .7, 8 + h * .7).rod("dark", h * 1.35, 8 - h * 1.25, 8 + h * 1.25, 8, 8, "x")
    m.mid("white", h * 1.12, 10.4, 21.6, 8 + h * .5, 8 + h * 1.25, decal={"south": "panel"}).pair("white", h * .8, h * 1.12, 10.8, 21.2, 8 - h * .5, 8 + h * .8, decal={"sides": "panel"})
    m.box("bright", 8 - h * .3, 8 + h * .3, 9.5, 22, 8 - h * 1.15, 8 - h * .72).mid("ochre", h * 1.16, 18.8, 20, 8 + h * .5, 8 + h * 1.29)
    m.rod("park", h * 1.2, 8 - h * 1.1, 8 + h * 1.1, 24, 8, "x")
    return m


def tibia(heavy=False):
    m = Model(3)
    h = 1.6 if heavy else .85
    m.mid("park", h * .62, 8, 20, 8 - h * .6, 8 + h * .6).mid("white", h * .95, 10, 17.4, 8 + h * .3, 8 + h * 1.05, decal={"south": "screws"})
    m.pair("copper", h * .62, h * .82, 9, 18.6, 8 - h * .3, 8 + h * .1).mid("steel", h * .5, 17.5, 22.6, 8 - h * .5, 8 + h * .5)
    if heavy:
        m.mid("dark", h * 1.3, 22.2, 24, 8 - h * 1.3, 8 + h * 1.7).pair("steel", h * .5, h * 1.1, 22.6, 24.02, 8 + h * 1.5, 8 + h * 2.3).mid("steel", h * .5, 22.6, 24.02, 8 - h * 2.1, 8 - h * 1.2)
    else:
        m.mid("bright", h * .34, 21.8, 24, 8 - h * .34, 8 + h * .34)
    return m


def warden_hull():
    m = Model(2.4)
    m.mid("dark", 8.4, 4.4, 10, -7, 22, decal={"sides": "vents"}).mid("white", 7.6, 9.4, 14.8, -5, 20, decal={"sides": "panel", "up": "panel"})
    m.mid("white", 6, 14.4, 17.6, -2, 16, decal={"up": "screws"}).mid("ochre", 6.05, 15.2, 16.2, 6, 10, decal={"up": "stripes", "sides": "stripes"})
    m.mid("white", 6.6, 6.0, 13.4, 19, 25.5, ("x", 18, (8, 10, 20)), {"south": "panel", "up": "text:WARDEN"}).mid("park", 5.2, 3.6, 6.4, 18, 24)
    m.pair("park", 6.6, 10.8, 5.4, 10.6, 13, 19.4, decal={"up": "screws"}).pair("park", 6.6, 10.8, 5.4, 10.6, -5, 1.6, decal={"up": "screws"})
    m.pair("copper", 7.6, 8.5, 11.4, 12.8, -3, 14).pair("rust", 7.7, 8.0, 9.8, 14.2, 2, 8)
    m.mid("park", 5.4, 5.6, 14, -10, -5, decal={"north": "vents"}).pair("steel", 3.6, 4.8, 13, 19.5, -8.6, -7.2)
    return m


def core(r=2.6):
    m = Model(4)
    m.tube("park", r * 1.25, 8, 7, 9.4).tube("glow", r * .86, 8, 6.4, 7.02).tube("copper", r * 1.02, 8, 6.7, 7.4)
    for a in range(4):
        m.mid("dark", r * .16, 8 - r * 1.1, 8 + r * 1.1, 6.3, 6.6, ("z", a * 45, (8, 8, 6.4)))
    return m


def warden_turret():
    m = Model(3)
    m.mid("white", 5.2, 7.4, 13.6, 2.4, 14.4, decal={"sides": "panel", "up": "panel"}).mid("dark", 4.6, 5.6, 7.6, 3.6, 13).mid("white", 4.2, 8.4, 12.8, 14.2, 17.8, ("x", 12, (8, 10, 14)))
    m.pair("park", 5.2, 8.8, 7.4, 12.4, 4.6, 12.6, decal={"sides": "text:03"}).mid("ochre", 5.25, 12.2, 12.8, 3, 7)
    for s in (-7, 7):
        m.tube("steel", .95, 9.9, 12.4, 25, 8 + s).tube("blued", 1.5, 9.9, 22, 26.6, 8 + s, decal={"sides": "vents"}).tube("dark", .7, 9.9, 26.6, 26.66, 8 + s).tube("park", 1.35, 9.9, 12, 16.5, 8 + s)
    m.rod("dark", .3, 13.6, 21, 11.2, 4.6).box("alarm", 10.9, 11.5, 20.8, 21.4, 4.3, 4.9)
    return m


def drone_hull():
    m = Model(3)
    m.mid("white", 3.6, 7, 10.4, 2, 14, decal={"sides": "panel", "up": "screws"}).mid("dark", 3.9, 7.8, 9.2, 3, 13, decal={"sides": "vents"}).mid("white", 2.7, 7.4, 10, 14, 16.4, ("x", 10, (8, 9, 14)))
    m.mid("ochre", 1, 10.3, 10.6, 3, 12, decal={"up": "stripes"}).mid("park", 1.8, 5.8, 7.2, 5, 11)
    for a in (45, 135, 225, 315):
        m.box("park", 7.3, 8.7, 8.6, 9.6, 8, 21, ("y", a, (8, 9, 8)))
        m.box("copper", 7.75, 8.25, 9.6, 9.9, 9, 20, ("y", a, (8, 9, 8)))
        m.box("dark", 6.7, 9.3, 7.8, 10.6, 19, 21.6, ("y", a, (8, 9, 8)))
    m.pair("dark", 1.6, 2, 3.4, 6.6, 4, 4.6).pair("dark", 1.6, 2, 3.4, 6.6, 11.4, 12).pair("steel", 1.6, 2, 3.1, 3.5, 2.4, 13.6)
    return m


def rotor():
    m = Model(3)
    m.mid("park", .9, 7.4, 9.0, 7.1, 8.9)
    for a in (0, 90):
        m.box("rubber", 2, 14, 8.5, 8.7, 7.35, 8.65, ("y", a, (8, 8, 8)))
        m.box("ochre", 2, 3.2, 8.48, 8.72, 7.33, 8.67, ("y", a, (8, 8, 8)))
        m.box("ochre", 12.8, 14, 8.48, 8.72, 7.33, 8.67, ("y", a, (8, 8, 8)))
    return m


def drone_gun():
    m = Model(4)
    return m.mid("park", 1.3, 6.4, 8.6, 6, 10.4, decal={"sides": "screws"}).tube("blued", .5, 7.5, 10.4, 15.6).tube("dark", .75, 7.5, 14.4, 16, decal={"sides": "vents"}).mid("lens", .7, 8.6, 9.5, 8, 10.6)


def bastion_hull():
    m = Model(1.8)
    m.mid("dark", 14, 3, 9, -12, 28, decal={"sides": "vents"}).mid("white", 13, 8, 16, -11, 27, decal={"sides": "panel", "up": "panel"}).mid("white", 10, 15.6, 21, -7, 22, decal={"sides": "panel", "up": "screws"})
    m.mid("ochre", 10.05, 17, 18.6, 2, 12, decal={"sides": "stripes", "up": "stripes"}).mid("white", 11, 5, 14, 26, 32, None, {"south": "text:BASTION"})
    m.pair("park", 11, 17, 4, 11, 20, 28, decal={"up": "screws"}).pair("park", 11, 17, 4, 11, 4, 12, decal={"up": "screws"}).pair("park", 11, 17, 4, 11, -11, -3, decal={"up": "screws"})
    m.pair("rust", 13, 13.3, 9, 15, 12, 19).pair("copper", 9.4, 10.6, 15.6, 17.4, -9, 20).pair("steel", 6, 8.4, 18, 30, -10, -7.4).pair("dark", 5.8, 8.6, 29, 31, -10.2, -7.2)
    m.mid("park", 9, 5, 15, -15, -11, decal={"north": "vents"})
    return m


def bastion_turret():
    m = Model(2)
    m.mid("white", 9, 7, 17, -4, 18, decal={"sides": "panel", "up": "panel"}).mid("dark", 7.6, 4, 7.4, -1, 15).mid("white", 7, 8.4, 15.6, 17.6, 23, ("x", 10, (8, 12, 18)))
    m.pair("park", 9, 15, 8, 16, 0, 14, decal={"sides": "text:XII"}).mid("red", 9.05, 15, 16.2, -2, 6)
    for s in (-12, 12):
        m.tube("park", 2.8, 12, 13.6, 20, 8 + s).tube("steel", 1.7, 12, 20, 30.5, 8 + s).tube("dark", 2.2, 12, 27.6, 31.4, 8 + s, decal={"sides": "vents"})
    for i in range(3):
        for j in range(2):
            m.tube("dark", 1.5, 19 + j * 3.2, -3, 8, 4.4 + i * 3.6).tube("red", 1.0, 19 + j * 3.2, 6.6, 8.1, 4.4 + i * 3.6)
    m.mid("park", 6, 17, 24.4, -2.4, 6.4, decal={"sides": "stripes"})
    return m


def rocket():
    m = Model(4)
    return m.tube("white", .9, 8, 4, 12).tube("red", .7, 8, 12, 13.4).pair("park", .6, 2, 7.8, 8.2, 3.6, 5.6).mid("park", .2, 6, 10, 3.6, 5.6).tube("glow", .55, 8, 3.4, 4)


def shard(seed):
    r = np.random.default_rng(seed)
    m = Model(3)
    w, h, l = r.uniform(1, 2.6, 3)
    return m.mid("white", w, 8 - h * .4, 8 + h * .4, 8 - l, 8 + l, decal={"up": "panel"}).mid("dark", w * .7, 8 - h * .7, 8 - h * .3, 8 - l * .8, 8 + l * .6)


PARTS = {"skitter_hull": skitter_hull(), "howler_hull": skitter_hull(True), "eye_calm": eye("glow"), "eye_alert": eye("alarm"), "eye_calm_big": eye("glow", 1.9), "eye_alert_big": eye("alarm", 1.9), "leg_femur": femur(), "leg_tibia": tibia(),
         "heavy_femur": femur(True), "heavy_tibia": tibia(True), "warden_hull": warden_hull(), "warden_turret": warden_turret(), "core": core(), "drone_hull": drone_hull(), "rotor": rotor(), "drone_gun": drone_gun(),
         "bastion_hull": bastion_hull(), "bastion_turret": bastion_turret(), "rocket": rocket(), "shard1": shard(1), "shard2": shard(2), "shard3": shard(3)}

# kind: health, armour (share of a hit the plating stops), speed m/s, turn deg/s, sight blocks, hearing 0..1, body height, thigh, shin, leg thickness,
# scale of the hull, half width and half length of the hips, reach out of the feet, step trigger, ticks a step, damage, xp
KINDS = [
    ("skitter", 55, .0, 5.6, 260, 34, 1.0, .85, .72, .95, 1.0, 1.0, .30, .36, .62, .42, 4, 9, 20),
    ("howler", 80, .1, 4.8, 220, 46, 1.3, 1.25, 1.02, 1.32, 1.1, 1.15, .32, .42, .78, .6, 5, 6, 45),
    ("harrier", 60, .0, 7.4, 200, 52, .9, 6.0, 0, 0, 0, 1.15, 0, 0, 0, 0, 0, 5, 35),
    ("warden", 420, .35, 2.7, 80, 56, .9, 2.05, 1.5, 1.95, 1.25, 1.25, .78, .92, 1.12, .95, 9, 8, 160),
    ("bastion", 2200, .5, 1.9, 40, 72, 1.0, 3.9, 2.7, 3.7, 2.1, 1.9, 1.75, 2.0, 2.3, 1.7, 13, 14, 900),
]


def assemble(kind):
    """A still of a whole machine, for the sheet: the same solution as the plot's."""
    k = next(q for q in KINDS if q[0] == kind)
    h, f, t, thick, scale, hw, hl, out = k[7], k[8], k[9], k[10], k[11], k[12], k[13], k[14]
    q = []

    def put(name, R, T):
        m = PARTS[name]
        for c, tex, uv in quads(m, elements(m)):
            q.append((((np.asarray(c) - 8) / 16) @ np.asarray(R).T + T, tex, uv))
    I = np.eye(3)
    if kind == "harrier":
        put("drone_hull", I * scale, (0, 0, 0))
        put("drone_gun", I * scale, (0, -.25, .1))
        put("eye_calm", I * scale, (0, .05, .5 * scale))
        for a in (45, 135, 225, 315):
            put("rotor", I * scale, (np.sin(np.radians(a)) * .76 * scale, .17 * scale, np.cos(np.radians(a)) * .76 * scale))
        return q
    big = kind in ("warden", "bastion")
    put(f"{kind}_hull", I * scale, (0, h, 0))
    rows = (-1, 0, 1) if kind == "bastion" else (-1, 1)
    for s in (-1, 1):
        for r in rows:
            hip = np.array((s * hw, h, r * hl))
            foot = np.array((s * (hw + out), 0, r * (hl + out * .55)))
            d = foot - hip
            L = min(np.linalg.norm(d), (f + t) * .995)
            u = d / np.linalg.norm(d)
            up = np.array((0, 1.0, 0)) - u * u[1]
            up /= np.linalg.norm(up)
            ca = np.clip((f * f + L * L - t * t) / (2 * f * L), -1, 1)
            knee = hip + u * f * ca + up * f * np.sqrt(1 - ca * ca)
            for name, a, b, ln in (("femur", hip, knee, f), ("tibia", knee, foot, t)):
                y = (b - a) / np.linalg.norm(b - a)
                x = np.cross(u, up)
                z = np.cross(x, y)
                put(("heavy_" if big else "leg_") + name, np.array([x * thick, y * ln, z * thick]).T, a)
    if big:
        put(f"{kind}_turret", I * scale, (0, h + .52 * scale * (1 if kind == "warden" else 1.35), 0))
        put("core", I * scale * (1 if kind == "warden" else 1.5), (0, h + .1 * scale, (-1.12 if kind == "warden" else -1.42) * scale))
        put("eye_calm_big", I * scale, (0, h + (.67 if kind == "warden" else 1.0) * scale * (1 if kind == "warden" else 1.05), (.6 if kind == "warden" else .98) * scale))
    else:
        put("eye_alert" if kind == "howler" else "eye_calm", I * scale, (0, h + .02, .6 * scale))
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
    (ROOT / "src/generated/robots.tc").write_text("\n".join(out))
    sheet = Image.new("RGB", (1500, 1060), (44, 48, 54))
    d = ImageDraw.Draw(sheet)
    for i, (kind, w) in enumerate((("skitter", 480), ("howler", 480), ("harrier", 480), ("warden", 740), ("bastion", 740))):
        x, y = (i * 500, 0) if i < 3 else ((i - 3) * 750, 440)
        im = draw([(np.array(c)[:, :] * (1, 1, -1) if False else c, t, u) for c, t, u in assemble(kind)], (w, 400 if i < 3 else 590), yaw=145, pitch=18)
        sheet.paste(im, (x + 10, y + 24), im)
        d.text((x + 12, y + 8), kind, fill=(230, 226, 214))
    sheet.save(ROOT / "build/robots.png")
    print(len(PARTS), "parts", sum(len(m.b) for m in PARTS.values()), "boxes")


if __name__ == "__main__":
    main()
