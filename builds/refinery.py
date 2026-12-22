# Cinder Works: tanks, a cracking tower and too many pipes.
b.box(-26, 0, -26, 26, 0, 26, {"gray_concrete_powder": 3, "gravel": 2, "andesite": 2, "smooth_stone": 2, "coarse_dirt": 1})
def tank(x, z, r, h, band):
    b.fill(cylinder(x, z, 1, h, r), {"white_concrete": 4, "light_gray_concrete": 3, "calcite": 1, "waxed_exposed_cut_copper": 1})
    b.carve(cylinder(x, z, 1, h - 1, r - 1))
    b.fill(cylinder(x, z, h - 3, h - 2, r) - cylinder(x, z, h - 3, h - 2, r - 1), band)
    b.fill(cylinder(x, z, h + 1, h + 1, r - 1), "smooth_stone_slab|type=bottom")
    b.fill(cylinder(x, z, h, h, r + 1) - cylinder(x, z, h, h, r), "waxed_oxidized_cut_copper_slab|type=top")
    b.paint(cylinder(x, z, 1, 3, r + 1), RUST, faces="sides")
    for y in range(1, h + 1):
        b.set(x, y, z + int(r) + 1, "ladder|facing=south")
tank(-16, -15, 7, 13, "red_concrete")
tank(-17, 4, 6, 10, "orange_concrete")
tank(-2, -18, 5, 9, "red_concrete")
b.carve(box(-18, 1, 9, -15, 3, 11) | box(-10, 1, -17, -8, 3, -14))
# the tower
b.fill(cylinder(11, -12, 1, 34, 3.4, 2.6), {"light_gray_concrete": 4, "iron_block": 1, "waxed_exposed_cut_copper": 2, "smooth_stone": 2})
for y in (7, 14, 21, 28):
    b.fill(cylinder(11, -12, y, y, 5.4) - cylinder(11, -12, y, y, 3), "waxed_weathered_copper_grate")
    b.fill(cylinder(11, -12, y + 1, y + 1, 5.4) - cylinder(11, -12, y + 1, y + 1, 4.5), "iron_bars")
    b.carve(box(11, y, -8, 11, y + 1, -8))
for y in range(1, 30):
    b.set(11, y, -8, "ladder|facing=south")
b.box(11, 35, -12, 11, 41, -12, "polished_deepslate_wall")
b.set(11, 42, -12, "shroomlight")
b.fill(cylinder(20, -18, 1, 24, 1.8, 1.3), "bricks")
b.fill(cylinder(20, -18, 25, 26, 1.8), DARK)
# pipes
pipe([(-16, 14, -15), (-16, 18, -15), (0, 18, -13), (11, 18, -12)])
pipe([(-17, 11, 4), (-17, 13, 4), (6, 13, 4), (6, 13, -10), (10, 13, -12)])
pipe([(-2, 6, -13), (-2, 6, 14), (14, 6, 14)], .8, {"waxed_copper_block": 1, "waxed_exposed_copper": 2, "waxed_weathered_copper": 1})
for z in (-8, 0, 8, 14):
    b.box(-2, 1, z, -2, 4, z, "polished_deepslate_wall")
for x in (-9, -1):
    b.box(x, 1, 4, x, 11, 4, "polished_deepslate_wall")
b.box(6, 1, -4, 6, 11, -4, "polished_deepslate_wall")
# the pump house and its catwalk
b.walls(8, 1, 8, 23, 7, 22, {"bricks": 5, "granite": 1, "mud_bricks": 1})
for x in (8, 13, 18, 23):
    b.box(x, 1, 8, x, 8, 8, CONCD)
    b.box(x, 1, 22, x, 8, 22, CONCD)
b.gable_roof(8, 8, 23, 22, 8, "waxed_weathered_cut_copper", along="x", overhang=1, gable="bricks")
b.erase(sphere((19, 14, 13), 4).rough(1.2, 2.5, seed=4) & box(0, 8, 0, 30, 30, 30))
b.carve(box(8, 1, 13, 8, 4, 16) | box(14, 3, 22, 17, 5, 22) | box(14, 3, 8, 17, 5, 8))
b.box(9, 4, 9, 11, 4, 21, "waxed_copper_grate")
b.box(11, 5, 10, 11, 5, 20, "iron_bars")
for i in range(4):
    b.set(12 + i, 4 - i, 20, "stone_brick_stairs|facing=west")
    if i < 3:
        b.box(12 + i, 1, 20, 12 + i, 3 - i, 20, "stone_bricks")
for z in (11, 15, 19):
    b.fill(cylinder(18, z, 1, 3, 1.6), "waxed_copper_block")
    b.set(18, 4, z, "lever|face=floor")
b.set(9, 5, 9, "yellow_shulker_box")
b.set(22, 1, 21, "gray_shulker_box")
b.set(21, 1, 21, "barrel|facing=up")
b.set(-17, 1, 4, "barrel|facing=up")
b.set(-16, 1, -15, "gray_shulker_box")
crates(2, 20)
crates(20, 2)
car(-8, 18, 90, "orange_terracotta")
for x, z in ((3, 8), (-9, -6), (22, -5)):
    lamp(x, z, 7)
rubble(16, 4, 3, 2)
