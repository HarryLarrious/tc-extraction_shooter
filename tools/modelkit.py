"""Box models with textures baked for them. Every face gets its own patch of an
atlas, painted at the same texel density: grain along its length, light worn
into its edges, dirt in its lower half, screws and stencils where asked."""
import json
import math
import pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from render import box_faces, rot

ROOT = pathlib.Path(__file__).resolve().parent.parent
LL = ROOT / "pack/assets/ll"
FACES = ("north", "south", "east", "west", "up", "down")

# base colour, grain strength, edge colour, wear 0..1, grain kind
MATS = {
    "blued": ((40, 43, 49), 5, (104, 110, 118), .55, "brush"),
    "park": ((56, 58, 60), 6, (118, 120, 120), .5, "speck"),
    "steel": ((122, 127, 133), 8, (188, 192, 196), .6, "brush"),
    "bright": ((172, 176, 180), 7, (226, 228, 230), .5, "brush"),
    "poly": ((38, 39, 42), 4, (72, 74, 78), .35, "stipple"),
    "olive": ((88, 92, 66), 6, (46, 48, 46), .55, "paint"),
    "tan": ((158, 136, 100), 7, (70, 66, 60), .5, "paint"),
    "white": ((206, 200, 186), 6, (92, 88, 82), .55, "paint"),
    "ochre": ((196, 132, 44), 8, (72, 62, 52), .6, "paint"),
    "red": ((156, 44, 34), 8, (70, 50, 46), .55, "paint"),
    "blue": ((58, 92, 122), 7, (60, 64, 68), .5, "paint"),
    "wood": ((92, 62, 42), 8, (134, 98, 68), .4, "wood"),
    "dark": ((24, 25, 28), 3, (52, 54, 58), .3, "speck"),
    "rubber": ((30, 30, 31), 3, (48, 48, 50), .2, "ribs"),
    "brass": ((176, 140, 74), 8, (236, 204, 128), .6, "brush"),
    "copper": ((176, 98, 58), 9, (224, 152, 104), .5, "brush"),
    "rust": ((122, 70, 42), 16, (156, 100, 60), .4, "blotch"),
    "tape": ((66, 62, 54), 6, (92, 88, 78), .3, "wrap"),
    "glove": ((62, 54, 44), 6, (92, 82, 68), .4, "stipple"),
    "sleeve": ((74, 78, 66), 7, (98, 102, 88), .3, "weave"),
    "armour": ((70, 74, 82), 2, (158, 166, 178), 1, "clean"),
    "shell": ((198, 196, 190), 2, (246, 246, 242), 1, "clean"),
    "carbon": ((25, 26, 30), 2, (70, 74, 82), .9, "clean"),
    "ember": ((255, 92, 26), 10, (255, 206, 120), 1, "sheen"),
    "med": ((44, 112, 74), 4, (112, 172, 132), .8, "clean"),
    "glass": ((40, 74, 92), 5, (128, 180, 200), .9, "sheen"),
    "lens": ((22, 34, 48), 4, (96, 150, 190), .9, "sheen"),
    "glow": ((255, 176, 66), 8, (255, 236, 180), 1, "sheen"),
    "alarm": ((255, 58, 40), 8, (255, 190, 160), 1, "sheen"),
    "cyan": ((96, 224, 230), 8, (216, 255, 255), 1, "sheen"),
    "green": ((96, 214, 118), 8, (210, 255, 214), 1, "sheen"),
    "paper": ((206, 194, 164), 6, (150, 134, 104), .4, "speck"),
    "bone": ((222, 212, 190), 6, (160, 146, 120), .4, "speck"),
}
LIT = {"ember": 15, "glow": 15, "alarm": 15, "cyan": 15, "green": 15}


def paint(mat, w, h, r, decal=None, dirt=.16):
    base, grain, edge, wear, kind = MATS[mat]
    y, x = np.mgrid[0:h, 0:w].astype(float)
    long = x if w >= h else y
    across = y if w >= h else x
    n = r.normal(0, 1, (h, w))
    if kind == "brush":
        g = r.normal(0, 1, (h, 1) if w >= h else (1, w)) * .9 + n * .35
    elif kind == "wood":
        g = np.sin(across * 1.9 + np.sin(long * .16 + r.uniform(0, 6)) * 1.4) * 1.1 + n * .35
    elif kind == "stipple":
        g = ((x + y) % 2) * 1.2 - .6 + n * .4
    elif kind == "ribs":
        g = np.where(long % 3 < 1, 1.6, -.7) + n * .3
    elif kind == "wrap":
        g = np.where((long + across * .5) % 4 < 1, -1.8, .5) + n * .4
    elif kind == "weave":
        g = np.where((x % 2) == (y % 2), .7, -.7) + n * .4
    elif kind == "clean":                # smooth plate: light falls off down it, a few long scratches
        g = (.5 - y / max(1, h - 1)) * 5 + n * .5
        for _ in range((w * h) // 260):
            a, q = r.integers(0, w), r.integers(0, h)
            for k in range(r.integers(3, 9)):
                if a + k < w and q + k // 2 < h:
                    g[q + k // 2, a + k] += 5
    elif kind == "blotch":
        g = blur(r.normal(0, 1, (h, w)), 2) * 3 + n * .4
    elif kind == "sheen":
        g = np.where(np.abs((x + y) - (w + h) * .38) < max(1, (w + h) * .09), 4.0, 0) + n * .2
    else:
        g = n * .7
    c = np.array(base, float) + (g * grain)[..., None]
    if kind == "paint" and w * h > 12:      # chips down to the metal, streaks under them
        m = blur(r.normal(0, 1, (h, w)), 1)
        near = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
        chip = m > (.98 + near * .2) * (1.45 - wear)
        c[chip] = np.array(edge) + n[chip][:, None] * 6
        for cx in np.unique(np.where(chip)[1])[::3]:
            top = np.where(chip[:, cx])[0].min()
            c[top + 1:min(h, top + 5), cx] = c[top + 1:min(h, top + 5), cx] * .8 + np.array((92, 56, 34)) * .2
    # light catches the edges, more on the upper ones; the lower half holds dirt
    if w > 2 and h > 2:
        lit = r.random((h, w)) < .45 + wear * .56
        for m, k in ((y == 0, .62), (x == 0, .34), (x == w - 1, .34), (y == h - 1, -.25)):
            q = m & lit
            c[q] = c[q] * (1 - abs(k)) + (np.array(edge) if k > 0 else np.array((8, 8, 9))) * abs(k)
    if kind != "sheen":
        c *= (1 - dirt * (y / max(1, h - 1)) ** 1.5)[..., None]
    if decal:
        c = stamp(c, decal, w, h, r)
    return np.clip(c, 0, 255)


FONT = {"A": "25755", "B": "65656", "C": "34443", "D": "65556", "E": "74647", "F": "74644", "G": "34553", "H": "55755", "I": "72227", "K": "55655", "L": "44447", "M": "57755", "N": "65555",
        "O": "25552", "P": "65644", "R": "65655", "S": "34216", "T": "72222", "U": "55557", "V": "55552", "W": "55775", "X": "55255", "Y": "55222", "Z": "71247", "0": "75557", "1": "26227", "2": "61247", "3": "61216",
        "4": "55711", "5": "74616", "6": "34757", "7": "71122", "8": "75757", "9": "75716", "-": "00700", ".": "00002", "+": "02720"}


def blur(a, k):
    for ax in (0, 1):
        s = sum(np.roll(a, i, ax) for i in range(-k, k + 1)) / (2 * k + 1)
        a = s
    return a / (a.std() + 1e-6)


def stamp(c, d, w, h, r):
    kind, _, arg = d.partition(":")
    if kind == "screws":
        for px, py in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)):
            if 0 < px < w - 1 and 0 < py < h - 1:
                c[py, px] = c[py, px] * .4
                c[py - 1, px] = c[py - 1, px] * .5 + 90
    elif kind == "vents":
        for x in range(3, w - 3, 4):
            c[h // 4:h - h // 4, x:x + 2] = c[h // 4:h - h // 4, x:x + 2] * .25
            c[h - h // 4 - 1, x:x + 2] += 40
    elif kind == "serrate":
        for x in range(1, w - 1, 2):
            c[1:h - 1, x] *= .5
    elif kind == "stripes":
        y, x = np.mgrid[0:h, 0:w]
        m = (x + y) % 8 < 4
        c[m] = c[m] * .2 + np.array((24, 22, 20)) * .8
    elif kind == "panel":
        for y in (h // 3, 2 * h // 3):
            if h > 8:
                c[y] = c[y] * .55
        if w > 10:
            c[:, w // 2] = c[:, w // 2] * .6
    elif kind == "text":                 # stencilled, three texels by five a letter
        tw = len(arg) * 4 - 1
        x0, y0 = (w - tw) // 2, (h - 5) // 2
        ink = np.array((34, 32, 30) if c.mean() > 110 else (196, 190, 172), float)
        for i, ch in enumerate(arg):
            for row, bits in enumerate(FONT.get(ch, "00000")):
                for col in range(3):
                    px, py = x0 + i * 4 + col, y0 + row
                    if int(bits) >> (2 - col) & 1 and 0 <= px < w and 0 <= py < h and r.random() < .93:
                        c[py, px] = c[py, px] * .2 + ink * .8
    elif kind == "cross":
        k = max(1, min(w, h) // 5)
        cy, cx, s = h // 2, w // 2, int(min(w, h) * .36)
        c[cy - k:cy + k, cx - s:cx + s] = (240, 242, 236)
        c[cy - s:cy + s, cx - k:cx + k] = (240, 242, 236)
    return c


class Model:
    """Boxes in model units, 16 to a block."""

    def __init__(self, density=4):
        self.b, self.d, self.g = [], density, "body"

    def group(self, g):
        self.g = g
        return self

    def box(self, mat, x0, x1, y0, y1, z0, z1, turn=None, decal=None):
        """turn: (axis, degrees, (ox, oy, oz)). decal: {face or 'sides': stamp}."""
        self.b.append(dict(mat=mat, lo=(min(x0, x1), min(y0, y1), min(z0, z1)), hi=(max(x0, x1), max(y0, y1), max(z0, z1)), turn=turn, decal=decal or {}, g=self.g))
        return self

    def mid(self, mat, half, y0, y1, z0, z1, turn=None, decal=None, x=8):
        return self.box(mat, x - half, x + half, y0, y1, z0, z1, turn, decal)

    def pair(self, mat, x0, x1, y0, y1, z0, z1, turn=None, decal=None, at=8):
        """The same on both sides, x (a hinge's too) measured out from the middle."""
        for s in (-1, 1):
            t = turn
            if turn:
                ax, dg, o = turn
                t = (ax, dg if ax == "x" else dg * s, (at + s * (o[0] if ax != "x" else 0), o[1], o[2]))
            self.box(mat, at + s * x0, at + s * x1, y0, y1, z0, z1, t, decal)
        return self

    def tube(self, mat, r, y, z0, z1, x=8, sides=8, decal=None):
        """A round bar along z: thin slabs turned about it."""
        n = sides // 2
        k = r * math.tan(math.pi / sides)
        for i in range(n):
            self.box(mat, x - r, x + r, y - k, y + k, z0 + i * .004, z1 - i * .004, ("z", 180 / n * i, (x, y, z0)) if i else None, decal)
        return self

    def rod(self, mat, r, a0, a1, c1, c2, axis="y", sides=8):
        """A round bar along x or y; c1, c2 are the other two coordinates in order."""
        n = sides // 2
        k = r * math.tan(math.pi / sides)
        for i in range(n):
            e = i * .004
            if axis == "y":
                self.box(mat, c1 - r, c1 + r, a0 + e, a1 - e, c2 - k, c2 + k, ("y", 180 / n * i, (c1, a0, c2)) if i else None)
            else:
                self.box(mat, a0 + e, a1 - e, c1 - r, c1 + r, c2 - k, c2 + k, ("x", 180 / n * i, (a0, c1, c2)) if i else None)
        return self


def recentre(b):
    """The same turned box, turning about its own middle: the game limits where a
    box stands before it is turned, and this keeps that spot where it ends up."""
    if not b["turn"]:
        return
    ax, dg, o = b["turn"]
    lo, hi, o = np.array(b["lo"], float), np.array(b["hi"], float), np.array(o, float)
    c = rot(ax, dg) @ ((lo + hi) / 2 - o) + o
    half = (hi - lo) / 2
    b["lo"], b["hi"], b["turn"] = tuple(float(v) for v in c - half), tuple(float(v) for v in c + half), (ax, dg, tuple(float(v) for v in c))


def bake(name, m, folder="item"):
    """Paint the atlas and give every box its uv. Writes the texture."""
    for b in m.b:
        recentre(b)
        for k in range(3):                   # a hair over the edge of the room a model has: slide it in
            off = max(0, -16 - b["lo"][k]) - max(0, b["hi"][k] - 32)
            if 0 < abs(off) <= 2:
                move = lambda v: tuple(q + off if i == k else q for i, q in enumerate(v))
                b["lo"], b["hi"] = move(b["lo"]), move(b["hi"])
                if b["turn"]:
                    b["turn"] = (*b["turn"][:2], move(b["turn"][2]))
    r = np.random.default_rng(sum(map(ord, name)) * 31)
    todo = []
    for i, b in enumerate(m.b):
        w, h, l = (b["hi"][k] - b["lo"][k] for k in range(3))
        for f in FACES:
            fw, fh = {"north": (w, h), "south": (w, h), "east": (l, h), "west": (l, h), "up": (w, l), "down": (w, l)}[f]
            pw, ph = max(1, min(120, round(fw * m.d))), max(1, min(120, round(fh * m.d)))
            dec = b["decal"].get(f) or (b["decal"].get("sides") if f in ("east", "west") else None)
            todo.append((ph, pw, i, f, dec))
    todo.sort(key=lambda q: (-q[0], -q[1]))
    size = 64
    while True:
        x = y = shelf = 0
        spots, ok = [], True
        for ph, pw, i, f, dec in todo:
            if x + pw > size:
                x, y, shelf = 0, y + shelf, 0
            if y + ph > size or pw > size:
                ok = False
                break
            spots.append((x, y))
            x += pw
            shelf = max(shelf, ph)
        if ok:
            break
        size *= 2
    im = np.zeros((size, size, 4), np.uint8)
    for (ph, pw, i, f, dec), (x, y) in zip(todo, spots):
        c = paint(m.b[i]["mat"], pw, ph, r, dec)
        im[y:y + ph, x:x + pw, :3] = c
        im[y:y + ph, x:x + pw, 3] = 255
        e = .02
        k = 16 / size
        m.b[i].setdefault("uv", {})[f] = [round(v, 4) for v in ((x + e) * k, (y + e) * k, (x + pw - e) * k, (y + ph - e) * k)]
    p = LL / f"textures/{folder}/{name}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(im, "RGBA").save(p, optimize=True)
    m.tex, m.name, m.folder = im, name, folder
    return m


def elements(m, groups=None, shift=(0, 0, 0)):
    out = []
    for b in m.b:
        if groups and b["g"] not in groups:
            continue
        lo, hi = [round(a + s, 3) for a, s in zip(b["lo"], shift)], [round(a + s, 3) for a, s in zip(b["hi"], shift)]
        if not all(-16 <= v <= 32 for v in lo + hi):
            raise SystemExit(f"{m.name}: box out of range {b['mat']} {lo} {hi}")
        e = {"from": lo, "to": hi, "faces": {f: {"uv": uv, "texture": "#0"} for f, uv in b["uv"].items()}}
        if b["mat"] in LIT:
            e["light_emission"] = LIT[b["mat"]]
            e["shade"] = False
        if b["turn"]:
            ax, dg, o = b["turn"]
            e["rotation"] = {"axis": ax, "angle": round(dg, 3), "origin": [round(a + s, 3) for a, s in zip(o, shift)]}
        out.append(e)
    return out


def quads(m, els):
    out = []
    size = m.tex.shape[0]
    for e in els:
        for f, c in box_faces(e["from"], e["to"]).items():
            c = np.array(c, float)
            if "rotation" in e:
                o = np.array(e["rotation"]["origin"])
                c = (c - o) @ rot(e["rotation"]["axis"], e["rotation"]["angle"]).T + o
            out.append((c, m.tex, [v * size / 16 for v in e["faces"][f]["uv"]]))
    return out


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n")


def save_model(m, name, els, display=None):
    t = f"ll:{m.folder}/{m.name}"
    write(LL / f"models/{name}.json", {"gui_light": "front", "textures": {"0": t, "particle": t}, "elements": els, **({"display": display} if display else {})})
