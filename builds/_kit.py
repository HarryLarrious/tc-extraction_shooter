# Shared by every landmark: palettes and small props. Put in front of each script.
# Loot: barrel = common, gray_shulker_box = military, yellow_shulker_box = rare.
# lodestone = a vault door the plot can open.
random.seed(SEED)
CONC = {"light_gray_concrete": 5, "stone": 2, "andesite": 2, "smooth_stone": 2, "light_gray_concrete_powder": 1}
CONCD = {"gray_concrete": 4, "stone_bricks": 1, "cracked_stone_bricks": 1, "andesite": 1, "deepslate_tiles": 1}
HULL = {"white_concrete": 5, "calcite": 3, "smooth_quartz": 2, "light_gray_concrete": 1}
DARK = {"gray_concrete": 3, "polished_deepslate": 3, "deepslate_tiles": 2, "black_concrete": 1}
RUST = {"waxed_exposed_cut_copper": 3, "waxed_weathered_cut_copper": 1, "terracotta": 2, "brown_terracotta": 2, "granite": 1}
RUBBLE = {"cobblestone": 3, "gravel": 3, "andesite": 2, "stone_bricks": 1, "coarse_dirt": 2}


def rubble(x, z, r, h=1.6, mat=RUBBLE, y=0):
    b.fill(ellipsoid((x, y, z), (r, h, r * .85)).rough(.7, 3, seed=int(x * 7 + z)), mat, only="empty")


def crates(x, z, y=1, rare=False):
    b.set(x, y, z, "barrel|facing=up")
    b.set(x + 1, y, z, random.choice(["spruce_planks", "gray_shulker_box" if rare else "stripped_spruce_wood"]))
    if random.random() < .6:
        b.set(x, y + 1, z, "spruce_trapdoor|half=bottom")
    b.set(x + 1, y, z + 1, "stripped_spruce_wood")


def lamp(x, z, h=6, y=1):
    b.box(x, y, z, x, y + h - 1, z, "polished_deepslate_wall")
    b.set(x, y + h, z, "polished_deepslate")
    b.set(x, y + h + 1, z, "waxed_copper_bulb|lit=true")


def car(x, z, turn=0, colour="orange_terracotta"):
    p = Canvas()
    p.box(-1, 1, -3, 1, 1, 3, colour)
    p.box(-1, 2, -1, 1, 2, 1, "gray_stained_glass")
    p.box(-1, 3, -1, 1, 3, 1, "smooth_stone_slab|type=bottom")
    p.box(-1, 2, -3, 1, 2, -2, "smooth_stone_slab|type=bottom")
    p.box(-1, 2, 2, 1, 2, 3, "smooth_stone_slab|type=bottom")
    for dx in (-2, 2):
        for dz in (-2, 2):
            p.set(dx, 1, dz, "polished_blackstone_button|face=wall,facing=" + ("west" if dx < 0 else "east"))
    p.set(0, 1, -3, "iron_block")
    b.paste(p, x, 0, z, rotate=turn)


def pipe(pts, r=1, mat=RUST):
    for p1, p2 in zip(pts, pts[1:]):
        b.fill(capsule(p1, p2, r, r), mat)
