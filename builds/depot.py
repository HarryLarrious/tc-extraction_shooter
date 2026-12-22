# Terminus: a train shed with half its roof, and the train that never left.
b.box(-27, 0, -14, 27, 0, 14, {"smooth_stone": 4, "andesite": 3, "gravel": 2, "cracked_stone_bricks": 1})
for z in (-3, 5):                                 # two tracks
    b.box(-27, 0, z - 2, 27, 0, z + 2, {"gravel": 4, "coarse_dirt": 1, "andesite": 1})
    for x in range(-27, 28, 2):
        b.box(x, 0, z - 1, x, 0, z + 1, "spruce_planks")
    b.box(-27, 1, z, 27, 1, z, "rail|shape=east_west")
b.box(-24, 1, -13, 24, 1, -7, {"stone_bricks": 4, "smooth_stone": 3, "cracked_stone_bricks": 1})
b.box(-24, 1, -7, 24, 1, -7, "yellow_concrete")
for x in range(-24, 25, 8):                       # the shed: iron arches and glass
    arch = (cylinder(0, 0, 0, 0, 15.5) - cylinder(0, 0, 0, 0, 14.2)).rotate("x", 90, (0, 0, 0)).rotate("y", 90, (0, 0, 0)).move(x, 3, 0) & box(x - 1, 1, -16, x + 1, 20, 16)
    b.fill(arch, "waxed_oxidized_cut_copper")
    b.box(x, 1, -15, x, 4, -15, DARK)
    b.box(x, 1, 15, x, 4, 15, DARK)
skin = where(lambda X, Y, Z: (np.abs(np.hypot(Y - 3, Z) - 15) < .55) & (Y > 5), (-24, 5, -16), (24, 19, 16))
b.fill(skin, {"light_gray_stained_glass": 3, "glass": 2, "waxed_weathered_copper_grate": 1}, only="empty")
b.erase(union(sphere((10, 17, 3), 7), sphere((-15, 15, -8), 5), sphere((20, 14, 10), 5)).rough(1.8, 3, seed=9) & skin.grow(.2))
b.box(-24, 18, 0, 24, 18, 0, "waxed_oxidized_cut_copper")
def coach(x, z, col, broken):
    b.box(x - 7, 2, z - 1, x + 7, 2, z + 1, DARK)
    b.walls(x - 7, 3, z - 2, x + 7, 5, z + 2, col)
    b.box(x - 7, 2, z - 2, x + 7, 2, z + 2, "polished_deepslate")
    b.carve(box(x - 6, 3, z - 1, x + 6, 5, z + 1))
    b.box(x - 7, 6, z - 2, x + 7, 6, z + 2, "smooth_stone_slab|type=bottom")
    for i in range(-5, 6, 3):
        for s in (-2, 2):
            b.box(x + i, 4, z + s, x + i + 1, 4, z + s, "gray_stained_glass_pane")
    b.carve(box(x - 1, 3, z - 2, x, 4, z - 2) | box(x - 1, 3, z + 2, x, 4, z + 2))
    for i in (-5, -4, 4, 5):
        b.set(x + i, 1, z - 1, "polished_blackstone_wall")
        b.set(x + i, 1, z + 1, "polished_blackstone_wall")
    b.set(x + 6, 3, z + 1, "barrel|facing=up")
    b.set(x + 3, 3, z - 1, "spruce_stairs|facing=north")
    b.set(x - 4, 3, z + 1, "spruce_stairs|facing=south")
    if broken:
        b.erase(sphere((x - 6, 6, z + 1), 2.6).rough(.9, 2, seed=x))
coach(-14, -3, {"red_terracotta": 4, "red_concrete": 2, "brown_terracotta": 1}, False)
coach(2, -3, {"red_terracotta": 4, "red_concrete": 2, "brown_terracotta": 1}, True)
# the engine
b.box(11, 2, -5, 24, 2, -1, "polished_deepslate")
b.fill(capsule((13, 4.4, -3), (22, 4.4, -3), 2, 2), {"black_concrete": 2, "polished_blackstone": 2, "deepslate_tiles": 1})
b.box(11, 3, -5, 13, 6, -1, "gray_concrete")
b.box(10, 7, -5, 14, 7, -1, "polished_deepslate_slab|type=bottom")
b.fill(cylinder(21, -3, 6, 8, 1), DARK)
b.set(24, 4, -3, "waxed_copper_bulb|lit=true")
for x in (13, 16, 19, 22):
    b.set(x, 1, -5, "polished_blackstone_wall")
    b.set(x, 1, -1, "polished_blackstone_wall")
# flat wagons and freight on the other line
for x, c in ((-16, "blue_terracotta"), (4, "green_terracotta")):
    b.box(x - 6, 2, 3, x + 6, 2, 7, "polished_deepslate_slab|type=top")
    b.walls(x - 5, 3, 3, x + 4, 6, 7, {c: 4, c.replace("terracotta", "concrete"): 2, "brown_terracotta": 1})
    b.box(x - 5, 7, 3, x + 4, 7, 7, c)
    b.carve(box(x + 4, 3, 4, x + 4, 5, 6))
    b.set(x - 4, 3, 4, "gray_shulker_box")
    b.set(x - 4, 3, 6, "barrel|facing=up")
# platform clutter, the ticket office, the clock
b.walls(-23, 2, -13, -15, 5, -9, "spruce_planks")
b.box(-23, 6, -13, -15, 6, -9, "dark_oak_slab|type=bottom")
b.carve(box(-20, 3, -9, -18, 4, -9) | box(-15, 2, -11, -15, 3, -11))
b.set(-22, 2, -12, "yellow_shulker_box")
b.box(0, 2, -11, 0, 6, -11, "polished_deepslate_wall")
b.box(0, 7, -12, 0, 8, -10, "white_concrete")
for x in (-9, 8, 17):
    b.box(x, 2, -12, x + 2, 2, -12, "spruce_stairs|facing=north")
    b.set(x + 4, 2, -12, "barrel|facing=up")
for x in (-12, 4, 20):
    b.box(x, 12, -9, x, 17, -9, "iron_chain")
    b.set(x, 11, -9, "lantern|hanging=true")
rubble(11, 10, 4, 2.4, {"glass": 1, "light_gray_stained_glass": 1, **RUBBLE})
crates(20, 11)
