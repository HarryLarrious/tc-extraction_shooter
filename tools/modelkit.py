"""Box models with textures baked for them, shaded the way Minecraft's own are.
Every face gets its own patch of an atlas, all at one texel density, painted from
a ramp of five tones: shadows lean cool, highlights lean warm. Light comes from
the top left, so a face has a light top and left edge and a dark bottom and right
one, and what texture there is comes in short strokes of a neighbouring tone,
never single noisy pixels."""
import colorsys
import json
import math
import pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from render import box_faces, rot

ROOT = pathlib.Path(__file__).resolve().parent.parent
LL = ROOT / "pack/assets/ll"
FACES = ("north", "south", "east", "west", "up", "down")

# base colour, how many strokes (0 none), which way they run: "along" the long side, "grain" (wood),
# "bands" (wraps and ribs), "lit" (lamps: bright in the middle, no shading)
MATS = {
    "blued": ((58, 62, 72), .5, "along"), "park": ((78, 80, 84), .5, "along"), "steel": ((142, 147, 154), .7, "along"), "bright": ((188, 192, 196), .6, "along"),
    "poly": ((52, 53, 58), .3, "along"), "olive": ((98, 104, 66), .5, "along"), "tan": ((176, 150, 106), .5, "along"), "white": ((214, 208, 194), .5, "along"),
    "ochre": ((214, 144, 44), .5, "along"), "red": ((170, 46, 38), .5, "along"), "blue": ((62, 98, 142), .5, "along"), "wood": ((126, 84, 50), 1.4, "grain"),
    "dark": ((34, 35, 40), .2, "along"), "rubber": ((42, 42, 46), 1, "bands"), "brass": ((206, 158, 66), .5, "along"), "copper": ((192, 108, 74), .6, "along"),
    "rust": ((140, 80, 50), 1.6, "along"), "tape": ((92, 86, 72), 1, "bands"), "glove": ((86, 70, 52), .5, "along"), "sleeve": ((92, 98, 78), .6, "along"),
    "armour": ((74, 79, 90), .4, "along"), "shell": ((204, 202, 196), .4, "along"), "carbon": ((36, 38, 45), .2, "along"), "med": ((46, 124, 78), .3, "along"),
    "paper": ((214, 200, 166), .5, "along"), "bone": ((226, 216, 192), .5, "along"),
    "glass": ((78, 142, 170), 0, "sheen"), "lens": ((44, 74, 110), 0, "sheen"),
    "ember": ((255, 110, 34), 0, "lit"), "glow": ((255, 180, 70), 0, "lit"), "alarm": ((255, 66, 48), 0, "lit"), "cyan": ((98, 226, 232), 0, "lit"), "green": ((98, 216, 120), 0, "lit"),
}
LIT = {"ember": 15, "glow": 15, "alarm": 15, "cyan": 15, "green": 15}


def ramp(rgb):
    """Five tones, dark to light. Shadows turn towards blue and gain colour,
    highlights turn towards yellow and lose some."""
    h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in rgb))

    def turn(goal, k):
        d = (goal - h + .5) % 1 - .5
        return (h + max(-.022, min(.022, d)) * k) % 1
    out = []
    for dv, ds, goal, k in ((.56, 1.18, .66, 1.0), (.77, 1.08, .66, .6), (1, 1, h, 0), (1.17, .90, .14, .6), (1.36, .74, .14, 1.0)):
        q = max(v, .16) if dv > 1 else v          # near-black still shows its lit edges
        grey = .10 if s < .12 and dv < 1 else 0
        out.append([255 * c for c in colorsys.hsv_to_rgb(turn(goal, k) if s >= .05 else (.62 if dv < 1 else .12), min(1, s * ds + grey * (s < .12)), min(1, q * dv + (.035 if dv > 1 else 0)))])
    return np.array(out)


def paint(mat, w, h, r, decal=None):
    base, much, kind = MATS[mat]
    tone = ramp(base)
    i = np.full((h, w), 2)
    wide = w >= h
    if kind == "lit":                           # a lamp: hot middle, its own colour round it
        i[:] = 3
        if w > 2 and h > 2:
            i[1:-1, 1:-1] = 4
            i[-1, :] = 2
        return stamp(tone[i], decal, w, h, tone)
    if kind == "sheen":                         # glass: one diagonal glint, dark at the far corner
        y, x = np.mgrid[0:h, 0:w]
        q = x + y
        i[np.abs(q - (w + h) * .30) < max(.8, (w + h) * .08)] = 4
        i[q > (w + h) * .72] = 1
    elif kind == "bands":
        k = np.arange(w if wide else h) % 3
        m = np.where(k == 0, 1, np.where(k == 1, 3, 2))
        i[:] = m[None, :] if wide else m[:, None]
    elif w * h >= 24 and much:                  # strokes, two to five long, in the next tone up or down
        long, across = (w, h) if wide else (h, w)
        for _ in range(int(w * h / 26 * much)):
            n = int(r.integers(2, 6 if kind != "grain" else max(7, long // 2)))
            at, row = int(r.integers(1, max(2, long - n))), int(r.integers(1, max(2, across - 1)))
            t = 1 if kind == "grain" or r.random() < .5 else 3
            if wide:
                i[row, at:at + n] = t
            else:
                i[at:at + n, row] = t
    if w > 1 and h > 1:                         # light from the top left
        i[-1, :] = 1
        i[:, -1] = 1
        i[0, :] = 3
        i[:, 0] = 3
        if w > 3 and h > 3:
            i[0, :max(2, int(w * .6))] = 4
            i[-1, -1] = 0
            i[-1, int(w * .5):] = 0 if h > 5 else 1
            i[0, -1] = i[-1, 0] = 2
    return stamp(tone[i], decal, w, h, tone)


FONT = {"A": "25755", "B": "65656", "C": "34443", "D": "65556", "E": "74647", "F": "74644", "G": "34553", "H": "55755", "I": "72227", "K": "55655", "L": "44447", "M": "57755", "N": "65555",
        "O": "25552", "P": "65644", "R": "65655", "S": "34216", "T": "72222", "U": "55557", "V": "55552", "W": "55775", "X": "55255", "Y": "55222", "Z": "71247", "0": "75557", "1": "26227", "2": "61247", "3": "61216",
        "4": "55711", "5": "74616", "6": "34757", "7": "71122", "8": "75757", "9": "75716", "-": "00700", ".": "00002", "+": "02720"}


def stamp(c, d, w, h, tone):
    """Details, in the material's own tones: a dark line always has a light one
    under or right of it, because the light comes from the top left."""
    if not d:
        return c
    kind, _, arg = d.partition(":")
    if kind == "screws" and w > 6 and h > 4:
        for x, y in ((2, 2), (w - 3, 2)) + (((2, h - 3), (w - 3, h - 3)) if h > 8 else ()):
            c[y, x] = tone[0]
    elif kind == "vents" and h > 2:
        for x in range(2, w - 2, 3):
            y0, y1 = max(1, h // 4), max(2, h - h // 4)
            c[y0:y1, x] = tone[0]
            c[y0:y1, x + 1] = tone[3]
    elif kind == "serrate":
        for x in range(1, w - 1, 2):
            c[1:h - 1, x] = tone[1]
    elif kind == "stripes":
        y, x = np.mgrid[0:h, 0:w]
        dark = ramp((48, 46, 46))
        m = (x + y) % 6 < 3
        c[m] = dark[2]
        c[0][m[0]] = dark[3]
        c[-1][m[-1]] = dark[1]
    elif kind == "panel":
        if h > 6:
            c[h // 2, 1:-1] = tone[1]
            c[h // 2 + 1, 1:-1] = tone[3]
        if w > 9:
            c[1:-1, w // 2] = tone[1]
            c[1:-1, w // 2 + 1] = tone[3]
    elif kind == "text":                        # stencilled, three texels by five a letter; too small a face stays plain
        tw = len(arg) * 4 - 1
        if h >= 7 and w >= tw + 2:
            x0, y0 = (w - tw) // 2, (h - 5) // 2
            ink = np.array((44, 42, 44) if c.mean() > 110 else (206, 200, 182), float)
            for i, ch in enumerate(arg):
                for row, bits in enumerate(FONT.get(ch, "00000")):
                    for col in range(3):
                        if int(bits) >> (2 - col) & 1:
                            c[y0 + row, x0 + i * 4 + col] = ink
    elif kind == "cross":
        k, s = max(1, min(w, h) // 7), int(min(w, h) * .34)
        cy, cx = h // 2, w // 2
        lit = ramp((236, 238, 232))
        c[cy - k:cy + k, cx - s:cx + s] = lit[2]
        c[cy - s:cy + s, cx - k:cx + k] = lit[2]
        c[cy + k - 1, cx + k:cx + s] = c[cy + k - 1, cx - s:cx - k] = lit[1]
        c[cy + s - 1, cx - k:cx + k] = lit[1]
    return c


class Model:
    """Boxes in model units, 16 to a block."""

    def __init__(self, density=2):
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
        c = np.clip(paint(m.b[i]["mat"], pw, ph, r, dec), 0, 255)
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
