#!/usr/bin/env python3
"""Loot, supplies and gear: small models, and the catalogue the plot reads.

    python3 tools/gen_items.py    -> pack models, src/generated/items.tc, build/items.png"""
import json
import math
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from modelkit import LL, ROOT, Model, bake, elements, quads, save_model, write
from render import draw


def M():
    return Model(4)


def ammo(mat, shell, r, text):
    m = M().box("olive" if mat == "olive" else mat, 3.5, 12.5, 2, 8.5, 4.5, 11.5, decal={"south": f"text:{text}", "north": f"text:{text}"}).box("dark", 3.3, 12.7, 1.6, 2.4, 4.3, 11.7)
    for i in range(4):
        for j in range(2):
            m.rod(shell, r, 7.6, 10.2, 4.9 + i * 2.05, 6.2 + j * 3).rod("copper" if shell == "brass" else "red", r * .72, 10.2, 11.4, 4.9 + i * 2.05, 6.2 + j * 3)
    return m


def pack(n):
    m = M().box("olive" if n > 1 else "tan", 3.4, 12.6, 1.5, 11 + n, 5.4, 10.6, decal={"south": "panel"}).box("rubber", 4.2, 11.8, 2.4, 7, 10.6, 12.2).box("tape", 3.2, 12.8, 9 + n, 11.4 + n, 5.2, 11.0)
    m.pair("dark", 1.6, 2.6, 2, 10 + n, 4.4, 5.4).box("steel", 7.4, 8.6, 8.2, 9.2, 10.6, 11)
    if n > 1:
        m.pair("olive", 4.6, 6.4, 2.4, 8, 6.2, 9.8)
    if n > 2:
        m.box("ochre", 4, 12, 13.8, 15.4, 6, 10, decal={"sides": "stripes"})
    return m


def plate(n):
    mat = ("park", "white", "ochre")[n - 1]
    m = M().box(mat, 3.4, 12.6, 3, 12.4, 6.8, 9.2, decal={"south": "panel"}).box(mat, 4.8, 11.2, 12.2, 14, 6.9, 9.1).box("dark", 4.2, 11.8, 4, 11.4, 9.2, 9.6)
    m.pair("tape", 3.4, 4.6, 12, 14.4, 6.6, 9.4)
    return m.box("cyan", 7.2, 8.8, 7, 8.6, 9.6, 9.8) if n > 1 else m


def cell(mat="cyan"):
    m = M().rod("park", 3, 1.5, 3.4, 8, 8).rod(mat, 2.3, 3.4, 11.6, 8, 8).rod("park", 3, 11.6, 13.4, 8, 8).rod("steel", 1.1, 13.4, 14.4, 8, 8)
    for a in range(4):
        m.box("dark", 7.6, 8.4, 3, 12, 10.2, 10.8, ("y", a * 90, (8, 3, 8)))
    return m


MODELS = {
    "ammo_light": ammo("tan", "brass", .55, "9MM"), "ammo_medium": ammo("olive", "brass", .72, "556"), "ammo_heavy": ammo("park", "brass", .95, "308"), "ammo_shell": ammo("red", "brass", .98, "12G"),
    "bandage": M().rod("bone", 3.2, 4, 10, 8, 8).rod("dark", 1, 3.98, 10.02, 8, 8).box("med", 7.4, 13.8, 3.8, 10.2, 10.6, 11.2, decal={"south": "cross"}),
    "medkit": M().box("med", 2.5, 13.5, 3, 11, 5, 11, decal={"south": "cross", "north": "cross", "up": "cross"}).pair("dark", 5.3, 5.8, 2.8, 11.2, 4.8, 11.2).box("steel", 6, 10, 11, 12.4, 7.6, 8.4),
    "stim": M().rod("glass", 1.3, 4, 10.4, 8, 8).rod("green", 1.0, 4.4, 8.6, 8, 8).rod("steel", .28, 10.4, 14.6, 8, 8).rod("park", 1.7, 2.8, 4, 8, 8).rod("steel", .6, 1.2, 2.8, 8, 8).rod("park", 1.6, .8, 1.3, 8, 8),
    "shield_cell": cell(),
    "frag": M().rod("olive", 2.9, 3.4, 9.6, 8, 8, sides=12).rod("olive", 2.2, 2.6, 10.6, 8, 8).rod("park", 1.1, 10.6, 12.2, 8, 8).box("steel", 7.4, 8.6, 11.8, 12.4, 6, 11.4).box("steel", 7.5, 8.5, 6, 12, 11, 11.5).box("ochre", 5.1, 10.9, 6.2, 6.8, 5.1, 10.9),
    "lure": M().rod("park", 2.4, 2.5, 8, 8, 8).rod("ochre", 2.5, 4.4, 5.4, 8, 8).rod("dark", 3.2, 8, 9.2, 8, 8).rod("steel", 2.6, 9.2, 10, 8, 8).rod("dark", .25, 10, 15, 9.6, 8).box("alarm", 9.2, 10, 14.6, 15.4, 7.6, 8.4),
    "flare": M().tube("red", 1.3, 9, 1, 11).tube("dark", .9, 9, .9, 1).box("dark", 7, 9, 3.5, 8.6, 9, 11.6, ("x", -16, (8, 8, 10))).box("steel", 7.3, 8.7, 9.6, 11, 10.6, 12.4),
    "keycard": M().box("blue", 4, 12, 2.5, 13.5, 7.7, 8.3, decal={"south": "panel"}).box("bone", 5, 8.6, 8, 12.4, 8.3, 8.4).box("cyan", 9.6, 11, 4, 12.4, 8.3, 8.42),
    "scrap": M().box("rust", 3, 11, 3, 5, 4, 12).box("steel", 5, 13, 5, 6.4, 6, 10, ("y", 28, (8, 5, 8))).box("rust", 6, 8.4, 6, 11, 6, 8, ("z", 24, (7, 6, 7))).rod("park", 1.4, 6, 9.4, 10.4, 9.6),
    "wiring": M().tube("copper", 3.6, 7, 6.4, 9.6).tube("dark", 1.6, 7, 6.3, 9.7).tube("red", 3.9, 7, 7.4, 8.0).box("copper", 10.6, 14, 4, 4.7, 7.6, 8.3).box("blue", 10.6, 13.2, 5.2, 5.9, 7.2, 7.9),
    "circuit": M().box("green" if False else "olive", 3, 13, 3, 13, 7.6, 8.3).box("dark", 6, 10, 6, 10, 8.3, 9.2).box("bright", 4, 5.4, 9.8, 12, 8.3, 9).box("copper", 10.6, 12, 4, 11, 8.3, 8.6).box("cyan", 4.2, 5, 4, 4.8, 8.3, 8.9).box("dark", 6.6, 9.4, 11, 12, 8.3, 8.8),
    "servo": M().tube("park", 3.4, 8, 4, 10.6).tube("steel", 1, 8, 10.6, 14).tube("ochre", 3.5, 8, 5, 6).box("dark", 6.6, 9.4, 11, 12.4, 5, 9.6).tube("copper", 2.4, 8, 3.4, 4),
    "optic": M().tube("park", 3, 8, 4, 12).tube("lens", 2.5, 8, 12, 12.2).tube("glow", 1.2, 8, 12.2, 12.3).tube("steel", 3.3, 8, 10.4, 11.6).tube("park", 2, 8, 2.6, 4),
    "alloy": M().box("bright", 2.5, 13.5, 3, 5.4, 5.4, 10.6, decal={"up": "text:AL"}).box("bright", 3.5, 12.5, 5.5, 7.9, 4, 9.2, ("y", 9, (8, 5, 7))).box("steel", 4.5, 12, 8, 10.4, 6, 11, ("y", -12, (8, 8, 8))),
    "fuel_cell": cell("glow"),
    "chem": M().rod("glass", 2.6, 2.5, 9, 8, 8).rod("green", 2.2, 2.8, 6.4, 8, 8).rod("glass", 1.1, 9, 12, 8, 8).rod("park", 1.4, 12, 13.6, 8, 8).box("bone", 6, 10, 4.4, 7.4, 10.4, 10.7),
    "cloth": M().box("sleeve", 3, 13, 3, 5, 4.5, 11.5).box("sleeve", 3.3, 12.7, 5, 7, 4.8, 11.2).box("tan", 3.2, 12.8, 7, 8.6, 5, 11).box("tape", 7, 9, 2.8, 8.8, 4.3, 11.7),
    "watch": M().tube("brass", 3.2, 7, 7.2, 8.8).tube("bone", 2.7, 7, 8.8, 8.95).box("dark", 7.8, 8.2, 7, 9, 8.95, 9.05).box("dark", 8, 9.4, 6.8, 7.2, 8.95, 9.05).box("brass", 7.5, 8.5, 10.2, 11.4, 7.6, 8.4).box("brass", 7.8, 8.2, 11.4, 14.6, 7.8, 8.2, ("z", 20, (8, 11, 8))),
    "cassette": M().box("park", 2.5, 13.5, 4, 11.4, 7, 9).box("bone", 3.6, 12.4, 7, 10.6, 9, 9.15).box("dark", 5, 11, 7.6, 9.4, 9.15, 9.25).tube("bright", .55, 8.5, 9.2, 9.35, 6.2).tube("bright", .55, 8.5, 9.2, 9.35, 9.8).box("ochre", 3.6, 12.4, 10, 10.6, 9.1, 9.25),
    "figurine": M().box("wood", 5, 11, 1.6, 3, 5, 11).box("brass", 6.6, 9.4, 3, 8, 6.8, 9.2).box("brass", 5.4, 10.6, 6.6, 9.4, 6.6, 9.4).box("brass", 6.8, 9.2, 9.6, 12.2, 6.8, 9.2).box("brass", 4.4, 5.6, 7.4, 13, 7.2, 8.6, ("z", 18, (5, 8, 8))),
    "music_box": M().box("wood", 3, 13, 3, 7.4, 4.5, 11.5, decal={"south": "panel"}).box("wood", 3, 13, 7.4, 8.2, 4.5, 11.5, ("x", -58, (8, 7.6, 4.5))).tube("brass", 1, 7.4, 6, 10, 7).box("brass", 13, 14.6, 4.8, 5.4, 7.6, 8.2).box("red", 3.6, 12.4, 7.3, 7.5, 5, 11),
    "harrow_core": M().tube("park", 3.4, 8, 5, 11).tube("glow", 2.5, 8, 4.4, 11.6).tube("copper", 3.7, 8, 7.4, 8.6).tube("dark", 1, 8, 4.2, 11.8),
    "warden_core": M().tube("white", 4.8, 8, 4, 12).tube("alarm", 3.5, 8, 3.4, 12.6).tube("ochre", 5.1, 8, 7, 9).tube("dark", 1.5, 8, 3.2, 12.8).box("steel", 7.4, 8.6, 12.4, 15, 7, 9),
    "bastion_core": M().tube("white", 6.2, 8, 3, 13).tube("cyan", 4.6, 8, 2.2, 13.8).tube("brass", 6.5, 8, 6.6, 9.4).tube("dark", 2, 8, 2, 14),
    "pack1": pack(1), "pack2": pack(2), "pack3": pack(3), "plate1": plate(1), "plate2": plate(2), "plate3": plate(3),
    "crate": Model(3).box("park", 0, 16, 0, 11, 2, 14, decal={"south": "panel", "sides": "panel"}).box("ochre", -.3, 16.3, 10.6, 13, 1.7, 14.3, decal={"south": "stripes", "up": "stripes"}).box("steel", 6.4, 9.6, 8, 11, 14, 14.8).pair("dark", 6.4, 8.3, -.2, 11, 1.8, 3.4).pair("dark", 6.4, 8.3, -.2, 11, 12.6, 14.2).box("glow", 7.4, 8.6, 11.4, 12.2, 14.3, 14.4),
    "tomb": Model(3).box("olive", 2, 14, 0, 8, 4, 12, decal={"south": "panel"}).box("tape", 1.8, 14.2, 6, 8.6, 3.8, 12.2).box("rubber", 4, 12, 1, 5, 12, 13.6).pair("dark", 2, 3, 0, 8, 3, 4),
    "blank": M().box("dark", 8, 8.01, 8, 8.01, 8, 8.01),
    "btn_next": M().box("ochre", 4, 12, 7.2, 8.8, 7.5, 8.5).box("ochre", 9, 13, 9.6, 11.2, 7.5, 8.5, ("z", -45, (11, 9, 8))).box("ochre", 9, 13, 4.8, 6.4, 7.5, 8.5, ("z", 45, (11, 7, 8))),
}
# id, name, kind, stack, worth, rarity 1-5, where it turns up (weight in crates), what it says
ITEMS = [
    ("ammo_light", "Light rounds", "ammo", 60, 2, 1, 60, "For the Rook and the Wasp."), ("ammo_medium", "Medium rounds", "ammo", 60, 3, 1, 50, "For the Latch and the Marrow."),
    ("ammo_heavy", "Heavy rounds", "ammo", 40, 6, 2, 26, "For the Longreach and the Gristle."), ("ammo_shell", "Shells", "ammo", 24, 8, 1, 32, "For the Breaker."),
    ("bandage", "Bandage", "med", 5, 45, 1, 46, "Hold: mends 35 health."), ("medkit", "Field kit", "med", 2, 240, 3, 12, "Hold: mends everything."),
    ("stim", "Runner's stim", "med", 3, 160, 2, 14, "Hold: 12 seconds of speed and steady breath."), ("shield_cell", "Shield cell", "med", 5, 90, 2, 34, "Hold: charges 50 shield."),
    ("frag", "Frag grenade", "throw", 4, 130, 2, 18, "Throw it. Machines in a bunch hate it."), ("lure", "Screamer", "throw", 3, 110, 2, 12, "Throw it: every machine in earshot goes to look."),
    ("flare", "Drop flare", "throw", 1, 700, 4, 3, "Fire it under open sky: a supply drop comes. So does everybody else."), ("keycard", "Vault card", "key", 1, 900, 4, 3, "Opens one bunker vault."),
    ("scrap", "Scrap metal", "part", 20, 18, 1, 90, "Hull plate, bent and rusted."), ("wiring", "Copper wiring", "part", 20, 26, 1, 64, "Stripped from something that used to talk."),
    ("cloth", "Salvaged cloth", "part", 20, 20, 1, 50, "Canvas and seat belts."), ("chem", "Reagent", "part", 10, 60, 2, 30, "Smells of pears. Don't."),
    ("circuit", "Control board", "part", 10, 85, 2, 34, "Still warm."), ("servo", "Servo motor", "part", 10, 110, 2, 18, "Out of a machine's hip."),
    ("optic", "Machine eye", "part", 5, 190, 3, 8, "It follows you round the room."), ("alloy", "Lift-grade alloy", "part", 10, 210, 3, 12, "Lighter than it has any right to be."),
    ("fuel_cell", "Fuel cell", "part", 5, 320, 3, 7, "Handle by the ends."), ("harrow_core", "Harrow core", "part", 5, 420, 3, 2, "What a machine has for a heart."),
    ("warden_core", "Warden core", "part", 2, 1500, 4, 0, "Only a Warden has one, and only once."), ("bastion_core", "Bastion core", "part", 1, 6500, 5, 0, "Nobody at the Cistern has ever seen two."),
    ("watch", "Pocket watch", "trinket", 3, 260, 3, 10, "Stopped at 4:12."), ("cassette", "Mixtape", "trinket", 3, 180, 2, 14, "Side B is just rain."),
    ("figurine", "Brass runner", "trinket", 2, 520, 4, 4, "First prize, some race, some year."), ("music_box", "Music box", "trinket", 1, 980, 5, 2, "Plays four bars, then thinks about it."),
    ("pack1", "Satchel", "pack", 1, 300, 1, 6, "Carries 9 more things."), ("pack2", "Field pack", "pack", 1, 1300, 3, 3, "Carries 18 more things."), ("pack3", "Hauler's frame", "pack", 1, 3800, 4, 1, "Carries 27 more things."),
    ("plate1", "Scrap plate", "plate", 1, 400, 1, 7, "Shield 40."), ("plate2", "Ceramic plate", "plate", 1, 1700, 3, 3, "Shield 70."), ("plate3", "Warden plate", "plate", 1, 4600, 5, 1, "Shield 100."),
]


def main():
    show = {"gui": {"rotation": [24, 206, 0], "scale": [.98] * 3}, "firstperson_righthand": {"rotation": [0, -28, 0], "translation": [-1, 2.6, -1], "scale": [.52] * 3}, "firstperson_lefthand": {"scale": [0, 0, 0]},
            "thirdperson_righthand": {"translation": [0, 3, 1], "scale": [.45] * 3}, "ground": {"translation": [0, 3, 0], "scale": [.55] * 3}, "fixed": {"scale": [1, 1, 1]}, "head": {"scale": [0, 0, 0]}}
    show["gui"]["rotation"] = [22, 28, 0]
    for k, m in MODELS.items():
        bake(k, m)
        save_model(m, f"item/{k}", elements(m), show if k != "blank" else {"gui": {"scale": [0, 0, 0]}, "firstperson_righthand": {"scale": [0, 0, 0]}, "thirdperson_righthand": {"scale": [0, 0, 0]}})
        write(LL / f"items/{k}.json", {"hand_animation_on_swap": k != "blank", "model": {"type": "minecraft:model", "model": f"ll:item/{k}"}})
    out = ["// Generated by tools/gen_items.py; don't edit. Item n is entry n of every list.\n"]
    for name, typ, k, doc in (("itemIds", "str", 0, "Ids, which are also model names."), ("itemNames", "str", 1, "Names."), ("itemKinds", "str", 2, "ammo, med, throw, key, part, trinket, pack or plate."), ("itemStacks", "num", 3, "How many go in a slot."),
                              ("itemWorth", "num", 4, "What the trader pays."), ("itemRarity", "num", 5, "1 common to 5 legendary."), ("itemWeights", "num", 6, "How often it turns up in a container."), ("itemNotes", "str", 7, "What the label says.")):
        out.append(f"/** {doc} */\nfunction {name}(): list[{typ}] {{\n    return [{', '.join(json.dumps(i[k]) for i in ITEMS)}];\n}}\n")
    (ROOT / "src/generated/items.tc").write_text("\n".join(out))
    n = 9
    rows = math.ceil(len(MODELS) / n)
    sheet = Image.new("RGB", (n * 160, rows * 170), (44, 48, 54))
    d = ImageDraw.Draw(sheet)
    for i, (k, m) in enumerate(MODELS.items()):
        im = draw(quads(m, elements(m)), (130, 130), yaw=208, pitch=22, scale=7.4)
        sheet.paste(im, (i % n * 160 + 15, i // n * 170 + 24), im)
        d.text((i % n * 160 + 8, i // n * 170 + 6), k, fill=(230, 226, 214))
    sheet.save(ROOT / "build/items.png")
    print(len(MODELS), "models,", len(ITEMS), "items")


if __name__ == "__main__":
    main()
