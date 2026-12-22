#!/usr/bin/env python3
"""The interface: the HUD's fonts, dark menu panels, hotbar, crosshair, and the
picture's grade (post effects).

    python3 tools/gen_ui.py    -> pack textures, fonts, post effects, src/generated/ui.tc, build/ui.png

The HUD is one action bar line and two boss bar titles in the font ll:hud. All
its glyphs have fixed widths, so the line never shifts as numbers change."""
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from modelkit import LL, ROOT, write

MC = ROOT / "pack/assets/minecraft"
INK, DIM, AMBER, RED, TEAL, PANEL = (232, 226, 208), (120, 120, 112), (240, 168, 64), (222, 66, 48), (96, 214, 222), (18, 20, 23)
rng = np.random.default_rng(3)

# five by seven, drawn for this: square shoulders, open counters
BIG = {"0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110", "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
       "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110", "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
       "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100", ":": "00000 00100 00100 00000 00100 00100 00000"}


def png(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, optimize=True)


def bar(n, colour, w=82, h=9):
    """One state of a meter: 20 cut cells, n of them lit."""
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 1, w - 1, h - 2), fill=(*PANEL, 170))
    for i in range(20):
        x = 1 + i * 4
        c = (*colour, 255) if i < n else (70, 72, 72, 120)
        d.rectangle((x, 2, x + 2, h - 3), fill=c)
        if i < n:
            d.line((x, 2, x + 2, 2), fill=(*[min(255, int(v * 1.25 + 16)) for v in colour], 255))
    d.line((0, 0, 3, 0), fill=(*colour, 255))
    d.line((w - 4, h - 1, w - 1, h - 1), fill=(*colour, 255))
    im.putpixel((w - 1, h - 1), (*colour, 255))
    return im


def glyph(ch, colour, scale=1, w=None):
    rows = BIG[ch].split()
    im = Image.new("RGBA", ((w or 5) + 1, 9))
    for y, r in enumerate(rows):
        for x, b in enumerate(r):
            if b == "1":
                im.putpixel((x + 1, y + 2), (12, 13, 14, 170))
                im.putpixel((x, y + 1), (*colour, 255))
    im = im.resize((im.width * scale, im.height * scale), 0)
    return im


def icon(rows, colour, size=9):
    im = Image.new("RGBA", (size, size))
    for y, r in enumerate(rows):
        for x, b in enumerate(r):
            if b == "#":
                im.putpixel((x, y), (*colour, 255))
            elif b == "o":
                im.putpixel((x, y), (*[v // 2 for v in colour], 255))
    im.putpixel((size - 1, size - 1), im.getpixel((size - 1, size - 1))[:3] + (max(1, im.getpixel((size - 1, size - 1))[3]),))
    return im


ICONS = {
    "heart": (["..##.##..", ".#######.", ".#######.", ".#######.", "..#####..", "...###...", "....#....", ".........", "........."], RED),
    "shield": ([".#######.", ".#ooooo#.", ".#ooooo#.", ".#ooooo#.", ".##ooo##.", "..##o##..", "...###...", "....#....", "........."], TEAL),
    "lift": (["....#....", "...###...", "..#####..", ".#######.", ".........", "....#....", "...###...", "..#####..", ".#######."], (120, 226, 140)),
    "danger": (["....#....", "...###...", "...#.#...", "..##.##..", "..#####..", ".###.###.", ".#######.", ".........", "........."], RED),
    "drop": (["..#####..", ".#######.", "#########", "#.#.#.#.#", ".#..#..#.", "..#.#.#..", "...###...", "...###...", "...###..."], AMBER),
    "bag": (["...###...", "..#...#..", ".#######.", ".#ooooo#.", ".#######.", ".#ooooo#.", ".#ooooo#.", ".#######.", "........."], AMBER),
    "tick": ([".........", ".........", "....#....", "....#....", "....#....", ".........", ".........", ".........", "........."], DIM),
    "tickbig": ([".........", "....#....", "....#....", "....#....", "....#....", "....#....", ".........", ".........", "........."], INK),
    "here": (["#########", ".#######.", "..#####..", "...###...", "....#....", ".........", ".........", ".........", "........."], INK),
    "north": (["..#...#..", "..##..#..", "..#.#.#..", "..#..##..", "..#...#..", "..#...#..", ".........", ".........", "........."], AMBER),
    "east": (["..#####..", "..#......", "..####...", "..#......", "..#......", "..#####..", ".........", ".........", "........."], INK),
    "south": (["..#####..", "..#......", "..#####..", "......#..", "......#..", "..#####..", ".........", ".........", "........."], INK),
    "west": (["..#...#..", "..#...#..", "..#.#.#..", "..#.#.#..", "..##.##..", "..#...#..", ".........", ".........", "........."], INK),
    "none": (["........."] * 9, INK),
}


def font():
    provs, chars, code = [], {}, 0xE000

    def sheet(name, ims, ascent, height=None):
        """Glyphs of one size side by side, one private character each."""
        nonlocal code
        w, h = max(i.width for i in ims), max(i.height for i in ims)
        cols = min(len(ims), max(1, 250 // w))
        rows = -(-len(ims) // cols)
        im = Image.new("RGBA", (cols * w, rows * h))
        text = []
        for r in range(rows):
            line = ""
            for c in range(cols):
                n = r * cols + c
                if n < len(ims):
                    g = ims[n].copy()
                    # a faint last column makes every glyph as wide as its cell
                    if g.getpixel((g.width - 1, 0))[3] == 0:
                        g.putpixel((g.width - 1, 0), (0, 0, 0, 3))
                    im.paste(g, (c * w, r * h))
                    line += chr(code)
                    chars[f"{name}{n}"] = chr(code)
                    code += 1
                else:
                    line += "\0"
            text.append(line)
        png(im, LL / f"textures/font/{name}.png")
        provs.append({"type": "bitmap", "file": f"ll:font/{name}.png", "ascent": ascent, "height": height or h, "chars": text})
    # the action bar sits 68 px above the bottom edge; these hang it down beside the hotbar
    sheet("hp", [bar(n, RED if n < 6 else INK) for n in range(21)], -22)
    sheet("sh", [bar(n, TEAL, h=7) for n in range(21)], -32)
    sheet("mag", [glyph(str(n), INK, 2) for n in range(10)], -16)
    sheet("low", [glyph(str(n), RED, 2) for n in range(10)], -16)
    sheet("res", [glyph(str(n), DIM) for n in range(10)] + [glyph(":", DIM)], -26)
    sheet("ico", [icon(*ICONS[k]) for k in ("heart", "shield")], -22)
    sheet("mark", [icon(*v) for k, v in ICONS.items() if k not in ("heart", "shield")], 9)
    sheet("clock", [glyph(k, AMBER) for k in BIG], 9)
    marks = {k: chars[f"mark{i}"] for i, k in enumerate(k for k in ICONS if k not in ("heart", "shield"))}
    adv, spaces = {}, {}
    for n in (1, 2, 4, 8, 16, 32, 64, 128):
        for s in (-1, 1):
            c = chr(0xF000 + n * 2 + (s > 0))
            adv[c] = n * s
            spaces[n * s] = c
    provs.append({"type": "space", "advances": adv})
    write(LL / "font/hud.json", {"providers": provs})
    return chars, spaces, marks


def panel(w, h, slots, label=0):
    im = Image.new("RGBA", (256, 256))
    d = ImageDraw.Draw(im)
    base = np.zeros((h, w, 4), np.uint8)
    base[..., :3] = np.array((30, 33, 36)) + rng.integers(-2, 3, (h, w, 1))
    base[..., 3] = 246
    im.paste(Image.fromarray(base, "RGBA"), (0, 0))
    d.rectangle((0, 0, w - 1, h - 1), outline=(10, 11, 12, 255))
    d.rectangle((1, 1, w - 2, h - 2), outline=(62, 66, 68, 255))
    d.rectangle((2, 2, w - 3, 14), fill=(20, 22, 24, 255))
    d.line((2, 15, w - 3, 15), fill=(*AMBER, 255))
    for x in range(w - 34, w - 6, 4):
        d.line((x, 12, x + 5, 5), fill=(*AMBER, 90))
    for x, y in ((3, h - 4), (w - 4, h - 4)):
        d.point((x, y), fill=(130, 134, 134, 255))
    if label:
        d.line((6, label - 3, w - 7, label - 3), fill=(62, 66, 68, 255))
    for x, y in slots:
        d.rectangle((x - 1, y - 1, x + 16, y + 16), fill=(17, 19, 21, 255))
        d.line((x - 1, y - 1, x + 16, y - 1), fill=(8, 9, 10, 255))
        d.line((x - 1, y + 16, x + 16, y + 16), fill=(66, 70, 72, 255))
        d.line((x + 16, y - 1, x + 16, y + 16), fill=(46, 50, 53, 255))
        d.point((x - 1, y - 1), fill=(*AMBER, 120))
    return im


def screens():
    grid = lambda x, y, c, r: [(x + i * 18, y + j * 18) for j in range(r) for i in range(c)]
    png(panel(176, 222, grid(8, 18, 9, 6) + grid(8, 140, 9, 3) + grid(8, 198, 9, 1), 130), MC / "textures/gui/container/generic_54.png")
    inv = panel(176, 166, grid(8, 84, 9, 3) + grid(8, 142, 9, 1) + grid(8, 8, 1, 4) + grid(98, 18, 2, 2) + [(154, 28), (77, 62)], 84)
    d = ImageDraw.Draw(inv)
    d.rectangle((26, 8, 74, 77), fill=(12, 13, 15, 255), outline=(62, 66, 68, 255))
    png(inv, MC / "textures/gui/container/inventory.png")
    # nothing of the vanilla status bars: the HUD has its own
    clear = Image.new("RGBA", (9, 9))
    hud = MC / "textures/gui/sprites/hud"
    for v in ("", "_blinking"):
        for k in ("absorbing", "frozen", "poisoned", "withered", ""):
            for hc in ("", "hardcore_"):
                for part in ("full", "half"):
                    png(clear, hud / f"heart/{k + '_' if k else ''}{hc}{part}{v}.png")
        png(clear, hud / f"heart/container{v}.png")
        png(clear, hud / f"heart/container_hardcore{v}.png")
    for k in ("armor_empty", "armor_full", "armor_half", "food_empty", "food_empty_hunger", "food_full", "food_full_hunger", "food_half", "food_half_hunger"):
        png(clear, hud / f"{k}.png")
    for k in ("experience_bar_background", "experience_bar_progress"):
        png(Image.new("RGBA", (182, 5)), hud / f"{k}.png")
    for c in ("blue", "green", "pink", "purple", "red", "white", "yellow", "notched_6", "notched_10", "notched_12", "notched_20"):
        for k in ("background", "progress"):
            png(Image.new("RGBA", (182, 5)), MC / f"textures/gui/sprites/boss_bar/{c}_{k}.png")
    cross = Image.new("RGBA", (15, 15))
    for x, y in ((7, 7),):
        cross.putpixel((x, y), (255, 255, 255, 255))
    for a in (2, 3, 4):
        for x, y in ((7, a), (7, 14 - a), (a, 7), (14 - a, 7)):
            cross.putpixel((x, y), (255, 255, 255, 210))
    png(cross, hud / "crosshair.png")
    bar_ = Image.new("RGBA", (182, 22))
    d = ImageDraw.Draw(bar_)
    for i in range(9):
        x = 1 + i * 20
        d.rectangle((x + 1, 2, x + 18, 19), fill=(*PANEL, 165), outline=(74, 78, 80, 200))
        d.point((x + 1, 2), fill=(*AMBER, 220))
    d.line((2, 21, 41, 21), fill=(*AMBER, 220))
    d.line((62, 21, 121, 21), fill=(*TEAL, 200))
    png(bar_, hud / "hotbar.png")
    sel = Image.new("RGBA", (24, 23))
    d = ImageDraw.Draw(sel)
    d.rectangle((2, 2, 21, 20), outline=(*AMBER, 255))
    d.rectangle((3, 3, 20, 19), outline=(*AMBER, 90))
    d.line((8, 21, 15, 21), fill=(*AMBER, 255))
    png(sel, hud / "hotbar_selection.png")


HEAD = """#version 330
#extension GL_ARB_separate_shader_objects : require

uniform sampler2D InSampler;

layout(std140) uniform SamplerInfo {
    vec2 OutSize;
    vec2 InSize;
};
"""
IO = """
layout(location = 0) in vec2 texCoord;
layout(location = 0) out vec4 fragColor;
"""


def effects():
    post = LL / "shaders/post"
    post.mkdir(parents=True, exist_ok=True)
    (post / "grade.fsh").write_text(HEAD + """
// The film stock everything is shot on. Mood picks the light: x pushes the
// highlights warm, y is how far colour is drained, z is the vignette, w is
// how much bright things bleed.
layout(std140) uniform GradeConfig {
    vec4 Mood;
};
""" + IO + """
float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

float grain(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453) - 0.5; }

vec3 bright(vec2 at) {
    vec3 c = texture(InSampler, at).rgb;
    return c * smoothstep(0.72, 1.0, luma(c));
}

void main() {
    vec2 px = 1.0 / InSize;
    vec2 mid = texCoord - 0.5;
    vec3 c = texture(InSampler, texCoord).rgb;

    // light bleeding off sky, muzzle and eyes: twelve taps on two rings
    vec3 halo = vec3(0.0);
    for (int i = 0; i < 6; i++) {
        float a = float(i) * 1.0472;
        vec2 d = vec2(cos(a), sin(a));
        halo += bright(texCoord + d * px * 5.0) * 0.6 + bright(texCoord + d.yx * px * 13.0) * 0.4;
    }
    c += halo / 6.0 * Mood.w;

    // cool shadows, warm highlights, then a gentle shoulder and toe
    float l = luma(c);
    c = mix(vec3(l), c, 1.0 - Mood.y);
    c += mix(vec3(-0.010, 0.002, 0.018), vec3(0.030, 0.012, -0.024) * Mood.x, smoothstep(0.08, 0.82, l));
    c = c * (2.51 * c + 0.03) / (c * (2.43 * c + 0.59) + 0.14) * 0.56 + c * 0.44;

    float v = dot(mid * vec2(1.0, 0.86), mid * vec2(1.0, 0.86));
    c *= 1.0 - Mood.z * smoothstep(0.08, 0.52, v);
    c += grain(gl_FragCoord.xy + floor(l * 97.0)) * 0.016;
    fragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}
""")
    (post / "zoom.fsh").write_text(HEAD + """
// Aiming: the middle of the picture, magnified, with a little of the lost edge
// won back. Past 2x it is a scope: a dark tube with a fine cross.
layout(std140) uniform ZoomConfig {
    float Zoom;
};
""" + IO + """
void main() {
    vec2 at = (texCoord - 0.5) / Zoom + 0.5;
    vec2 px = 0.75 / InSize;
    vec3 c = texture(InSampler, at).rgb;
    vec3 around = (texture(InSampler, at + vec2(px.x, 0.0)).rgb + texture(InSampler, at - vec2(px.x, 0.0)).rgb + texture(InSampler, at + vec2(0.0, px.y)).rgb + texture(InSampler, at - vec2(0.0, px.y)).rgb) * 0.25;
    c += (c - around) * min(1.2, Zoom - 1.0);
    vec2 p = (texCoord - 0.5) * vec2(InSize.x / InSize.y, 1.0);
    float r = length(p);
    if (Zoom > 2.0) {
        float line = 1.2 / InSize.y;
        float thick = r > 0.17 ? 2.6 : 0.8;
        if ((abs(p.x) < line * thick || abs(p.y) < line * thick) && r > 0.012 && r < 0.44) {
            c = mix(c, vec3(0.03), 0.85);
        }
        if (r < 0.0035) {
            c = vec3(1.0, 0.16, 0.08);
        }
        c *= 1.0 - smoothstep(0.36, 0.44, r) * 0.9;
        c = mix(c, vec3(0.012), smoothstep(0.437, 0.443, r));
    } else {
        c *= 1.0 - smoothstep(0.30, 0.95, r) * 0.55;
    }
    fragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}
""")
    (post / "hurt.fsh").write_text(HEAD + """
// Close to dying: the colour goes, the edges close in and double.
""" + IO + """
void main() {
    vec2 mid = texCoord - 0.5;
    float v = smoothstep(0.10, 0.62, length(mid));
    vec2 off = mid * v * 0.022;
    vec3 c = vec3(texture(InSampler, texCoord + off).r, texture(InSampler, texCoord).g, texture(InSampler, texCoord - off).b);
    float l = dot(c, vec3(0.3, 0.59, 0.11));
    c = mix(c, vec3(l), 0.68);
    c = mix(c, vec3(l * 0.5 + 0.10, 0.012, 0.008), v * 0.72);
    fragColor = vec4(c, 1.0);
}
""")
    blit = {"vertex_shader": "minecraft:core/screenquad", "fragment_shader": "minecraft:post/blit", "inputs": [{"sampler_name": "In", "target": "swap"}], "output": "minecraft:main", "uniforms": {"BlitConfig": [{"name": "ColorModulate", "type": "vec4", "value": [1.0, 1.0, 1.0, 1.0]}]}}

    def effect(name, frag, uniforms):
        p = {"vertex_shader": "minecraft:core/screenquad", "fragment_shader": f"ll:post/{frag}", "inputs": [{"sampler_name": "In", "target": "minecraft:main", "bilinear": True}], "output": "swap"}
        if uniforms:
            p["uniforms"] = uniforms
        write(LL / f"post_effect/{name}.json", {"targets": {"swap": {}}, "passes": [p, blit]})
    for name, mood in (("grade_day", (1.0, .10, .42, .55)), ("grade_dusk", (2.1, .06, .55, .8)), ("grade_night", (-.4, .34, .72, 1.0)), ("grade_storm", (-.2, .42, .66, .35)), ("grade_hub", (1.7, .12, .60, .9))):
        effect(name, "grade", {"GradeConfig": [{"name": "Mood", "type": "vec4", "value": list(map(float, mood))}]})
    for z in (1.1, 1.15, 1.25, 1.35, 1.5, 3.5):
        effect(f"zoom_{round(z * 100)}", "zoom", {"ZoomConfig": [{"name": "Zoom", "type": "float", "value": z}]})
    effect("hurt", "hurt", None)


def tables(chars, spaces, marks):
    q = lambda s: json.dumps(s, ensure_ascii=False)
    out = ["// Generated by tools/gen_ui.py; don't edit. Characters of the font ll:hud.\n"]
    for fn, name, n, doc in (("hudHealth", "hp", 21, "Health meter with n - 1 of 20 cells lit."), ("hudShield", "sh", 21, "Shield meter, the same way."), ("hudMag", "mag", 10, "Big digits, 0 first."), ("hudLow", "low", 10, "Big digits in red."), ("hudSpare", "res", 10, "Small grey digits."), ("hudClock", "clock", 11, "Amber digits, then the colon."), ("hudIcon", "ico", 2, "Heart, shield.")):
        out.append(f"/** {doc} */\nfunction {fn}(): list[str] {{\n    return [{', '.join(q(chars[f'{name}{i}']) for i in range(n))}];\n}}\n")
    for k, c in marks.items():
        out.append(f"/** Compass mark. */\nfunction mark{k.capitalize()}(): str {{ return {q(c)}; }}")
    out.append("\n/** A gap of n pixels, backwards when n is negative. */\nfunction gap(n: num): str {\n    line s: str = \"\";\n    line left = num.abs(n);\n    line back = 0;\n    if (n < 0) {\n        back = 1;\n    }\n    repeat (line i to 8) {\n        line size = ([128, 64, 32, 16, 8, 4, 2, 1])[i] as num;\n        while (left >= size) {\n            if (back == 1) {\n                s = s + (([" + ", ".join(q(spaces[-k]) for k in (128, 64, 32, 16, 8, 4, 2, 1)) + "])[i] as str);\n            } else {\n                s = s + (([" + ", ".join(q(spaces[k]) for k in (128, 64, 32, 16, 8, 4, 2, 1)) + "])[i] as str);\n            }\n            left -= size;\n        }\n    }\n    return s;\n}\n")
    (ROOT / "src/generated/ui.tc").write_text("\n".join(out))


def main():
    c, s, m = font()
    screens()
    effects()
    tables(c, s, m)
    prev = Image.new("RGB", (900, 700), (84, 96, 84))
    for p, at, k in (("textures/gui/container/generic_54.png", (10, 10), 2), ("textures/gui/container/inventory.png", (530, 10), 2), ("textures/gui/sprites/hud/hotbar.png", (380, 480), 2)):
        im = Image.open(MC / p)
        im = im.resize((im.width * k, im.height * k), 0)
        prev.paste(im, at, im)
    for i, f in enumerate(("hp", "sh", "mag", "mark", "clock")):
        im = Image.open(LL / f"textures/font/{f}.png")
        im = im.resize((im.width * 2, im.height * 2), 0)
        prev.paste(im, (380, 360 + 0) if False else (10, 470 + i * 45 if i < 1 else 560 + i * 26), im)
    prev.save(ROOT / "build/ui.png")
    print(len(c), "glyphs")


if __name__ == "__main__":
    main()
